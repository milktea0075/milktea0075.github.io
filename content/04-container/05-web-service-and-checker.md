---
title: 05 自己寫 Dockerfile，再讓兩個服務用名字找到對方
date: 2026-12-18
tags:
  - docker
  - docker-compose
  - 學習筆記
draft: false
---

> 對應影片：容器課 5-1、5-2、5-3（動作 41～50）

前幾篇都是用 Quartz 附的 Dockerfile。這篇從一個空檔案開始，自己寫出網站服務 `cxcxc-web`，再加一個每 10 秒檢查網站還活著的 `cxcxc-checker`，用一份編排檔讓它們一起跑。

## 一、先準備：nginx 設定和健康檢查網址

網站服務要多做兩件事，寫在 `web/default.conf`：

- 網址找不到檔案時，自動補上 `.html` 再找一次。Quartz 的網址不帶 `.html`，不補的話點文章會 404。
- `/healthz` 不讀任何檔案，直接回 `200` 和 `ok`。監控程式只要打這個網址，就知道網站活著。

## 二、只有一個 FROM：五行的 Dockerfile

```dockerfile
FROM nginx:alpine
COPY web/default.conf /etc/nginx/conf.d/default.conf
COPY content/cloud-ai-big-picture.md /usr/share/nginx/html/
RUN nginx -t
EXPOSE 80
```

| 這一行 | 為什麼要寫 |
|---|---|
| `FROM nginx:alpine` | 從現成的網站伺服器開始，不用自己裝 |
| `COPY web/default.conf ...` | 路徑從**材料**（build 最後那個點，專案最外層）算起，所以寫 `web/`，不能只寫 `default.conf` |
| `RUN nginx -t` | 建置時就檢查設定，寫錯當場失敗，不會等到上線才發現 |
| `EXPOSE 80` | 註明在哪個連接埠服務，拿到映像檔的人不用猜 |

```
docker build -t cxcxc-web:v1 -f web/Dockerfile .
docker run -d --name cxcxc-web -p 8080:80 cxcxc-web:v1
curl localhost:8080/healthz          # ok
curl localhost:8080/cloud-ai-big-picture.md
```

`/healthz` 回 `ok` 沒問題，但文章印出來是原封不動的 `---`、`##`、`-`。**nginx 只會照原樣送檔案，不會把 Markdown 變成網頁。**

## 三、兩個 FROM：先建好網站，只帶成品上線

在前面加一段用 Node 把網站建好，後面那段改用 `COPY --from` 只搬建好的 `public`：

```dockerfile
FROM node:22-slim AS build
# ……裝套件、COPY . .、npx quartz build……

FROM nginx:alpine
COPY web/default.conf /etc/nginx/conf.d/default.conf
COPY --from=build /usr/src/app/public /usr/share/nginx/html
RUN nginx -t
EXPOSE 80
```

`AS build` 幫第一段取名，第二段才能指名「從 build 那段搬東西」。最後的映像檔只有第二段，Node 和套件都不在裡面。

這次第一段我又踩到 [[04-container/03-dockerfile-and-slim|03 篇]]那個坑：`npm ci` 因為練習範本的 lock 檔過期而失敗。照一樣的方法，改成先裝 git、`npm install`、`npx quartz plugin install` 就過了。建好後同一篇文章變成排版好的網頁：

![[container-5-1-article.png]]

最後回頭看 Quartz 附的 Dockerfile，結構一樣是兩個 FROM。差別是它最後有 `CMD`（開預覽），而 nginx 映像檔本來就有啟動指令，所以我們不用寫；它也沒寫 `EXPOSE`，能跑，但別人要自己猜連接埠。

## 四、多個服務的地圖：localhost 不是你以為的那台

加監控之前，先想清楚每個東西在哪：

- **主機的門**：瀏覽器和終端機從主機的 8080 進來，轉到網站容器的 80。
- **網路**：同一份編排檔的服務會接上同一個網路，這組叫 `cxcxc`，網路就叫 `cxcxc_default`。
- **localhost 的陷阱**：在容器裡打 `localhost`，指的是**那個容器自己**。8080 是主機的門，容器跟容器之間不走這扇門。
- **用名字找**：同一個網路上直接寫服務名字 `cxcxc-web`，Docker 會幫你找到網站容器，連的是它自己的 80。

## 五、一份編排檔放兩個服務

```yaml
name: cxcxc
services:
  cxcxc-web:
    container_name: cxcxc-web
    build:
      context: .
      dockerfile: web/Dockerfile
    ports:
      - "8080:80"
  cxcxc-checker:
    container_name: cxcxc-checker
    image: curlimages/curl
    command: sh -c 'while true; do curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8080/healthz; sleep 10; done'
```

- `name` 決定網路叫什麼；`container_name` 讓容器直接叫 `cxcxc-web`，不會變成 `cxcxc-cxcxc-web-1`。
- `build` 的 `context` 等於 build 的點，`dockerfile` 等於 `-f`。
- 檢查服務不用自己建，`image` 直接用現成的 curl，`command` 每 10 秒印一次狀態碼。
- 檔名叫 `compose.cxcxc.yaml`，指令都要加 `-f compose.cxcxc.yaml`。不加的話會用到寫作版的 `compose.yaml`。

## 六、先犯錯，再改對

```
docker compose -f compose.cxcxc.yaml up -d
docker compose -f compose.cxcxc.yaml logs cxcxc-checker
```

紀錄全是 `000`，連不上。網站明明好好的，是 checker 在連它自己。這種「網站沒事、監控一直喊有事」的假警報最誤事。

把網址改成 `http://cxcxc-web/healthz`（80 可以省略），存檔後再 `up -d`。這次只有 checker 被重開，網站照跑，十幾秒後紀錄就變成 `200`。`docker network ls` 也看得到 `cxcxc_default`。

我實際跑出來的紀錄：

| 時機 | checker 紀錄 |
|---|---|
| 網址寫 `localhost:8080` | `000`、`000`、`000` |
| 改成 `cxcxc-web` 之後 | `200`、`200`、`200` |
| `stop cxcxc-web` 之後 | `200`、`200`、`000`、`000` |
| `start cxcxc-web` 之後 | `000`、`000`、`200`、`200` |

網站一停，十幾秒內監控就看得出來，不用等同事手動發現。

## 七、一行收工

```
docker compose -f compose.cxcxc.yaml down
```

兩個容器和 `cxcxc_default` 網路一起刪掉。checker 要等大約 10 秒才停（它在 sleep），是正常的。寫作版的 `compose.yaml` 完全沒動到。

## 這一篇的重點

- 自己寫 Dockerfile：FROM 選底、COPY 路徑從材料算起、RUN 在建置時就驗設定、EXPOSE 註明連接埠
- 需要先建置的網站，用兩個 FROM 只把成品帶上線
- 容器裡的 `localhost` 是容器自己；同一份編排檔的服務用**服務名字**互相找

這裡自己寫的 checker 算是土法煉鋼的監控，正式的做法在 [[05-monitoring/index|5. 監控課]]。

上一篇：[[04-container/04-registry-and-compose|04 推上映像倉庫，改用 compose 管理]]　下一篇：[[04-container/06-trivy-security-scan|06 上線前資安檢查]]　回到系列：[[04-container/index|4. 容器課]]
