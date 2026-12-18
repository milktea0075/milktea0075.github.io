---
title: 04 推上映像倉庫，改用 compose 管理
date: 2026-12-17
tags:
  - docker
  - docker-compose
  - 學習筆記
draft: false
---

> 對應影片：容器課 4-1、4-2（動作 28～40）

映像檔做好了，但它只在我的機器上。這篇先把它放到大家都拿得到的地方，再把一長串 `docker run` 參數收進一份檔案。

## 一、映像倉庫：映像檔的 GitHub

流程是四步：登入 → 取一個帶帳號的名字 → 推上去 → 別台機器直接跑。

```
docker login
docker tag study-blog:v2 帳號/study-blog:v2
docker push 帳號/study-blog:v2
docker logout
```

- 名字決定放哪裡：`帳號/名稱:標籤` 放在 Docker Hub 那個帳號底下；前面加網址（像 `ghcr.io/帳號/...`）就放到別的倉庫。
- `tag` 不是複製。兩個名字的 IMAGE ID 一模一樣，是同一包多一個名字。
- 推送是一層一層上傳，倉庫已經有的層（例如 nginx 的底）不會重傳。
- 練習完記得 `logout`。如果是用存取權杖登入，權杖外流了就馬上到網站撤銷、重建一個。

講義用的是 Docker Hub。我這次還沒註冊 Docker Hub，先用 GitHub 自己的映像倉庫 `ghcr.io` 走同一套流程。差別是 ghcr 新建的倉庫預設是私人的，同事要先登入才拉得到；Docker Hub 推送時自動建立的倉庫預設公開，同事不用登入。

## 二、同事一行指令跑起來

我另外開了一台全新的雲端機器當「同事」，上面一開始完全沒有這包映像檔：

```
docker run -d -p 8080:80 ghcr.io/milktea0075/study-blog:v2
```

Docker 發現本機沒有，就自己從倉庫拉下來再跑。打開 8080，就是同一個部落格，同事不用裝 Node、不用 build。

![[container-4-1-colleague.png]]

## 三、compose.yaml：把長指令寫成檔案

寫作版要掛文章資料夾、開兩個連接埠，每次打 `docker run` 很長。改寫成 `compose.yaml`：

```yaml
services:
  writer:
    build: .
    ports:
      - "8080:8080"
      - "3001:3001"
    volumes:
      - ./content:/usr/src/app/content
```

| compose 寫法 | 等於 docker 指令的 |
|---|---|
| `writer:` | 這個容器的名字 |
| `build: .` | `docker build .` |
| `ports:` | 每一行一個 `-p` |
| `volumes:` | 每一行一個 `-v` |

3001 是預覽用來通知瀏覽器「該重新整理了」的連接埠。YAML 的縮排只能用空格，不能用 Tab。

## 四、一行開、一行收

```
docker compose up -d      # 第一次會先照 Dockerfile 建置
docker compose logs -f
docker compose ps         # 只列這份檔案管的容器
docker compose down       # 停掉並刪除容器，連自動建的網路一起收
```

開起來之後去改一篇文章、存檔，紀錄馬上出現 `Detected change, rebuilding...`、`Done rebuilding`，頁面上就看到新的那句話，完全不用重新建置映像檔。因為 `content` 是從主機掛進去的。

![[container-4-2-live-edit.png]]

紀錄裡有一行 `Warning: couldn't find git repository for content`，是因為 `.git` 被 `.dockerignore` 擋在外面，只影響文章的日期，預覽照常。

`down` 之後，映像檔和 `content` 裡的文章都還在，下次 `up` 就回來。

## 五、清掉用不到的映像檔

```
docker images
docker rmi nginx
```

`rm` 刪容器，`rmi` 刪映像檔。還有容器在用的映像檔刪不掉，Docker 會要你先刪容器。

## 這一篇的重點

- 交付映像檔：login → tag → push，別人 run 時會自動 pull
- compose 把 `-p`、`-v` 這些參數寫成一份好讀、可重複用的檔案
- `up -d` 開、`down` 收；文章掛進去就能邊寫邊預覽

上一篇：[[04-container/03-dockerfile-and-slim|03 寫 Dockerfile，再把映像檔瘦身]]　下一篇：[[04-container/05-web-service-and-checker|05 自己寫 Dockerfile，再讓兩個服務用名字找到對方]]
