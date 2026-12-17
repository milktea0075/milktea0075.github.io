---
title: 03 寫 Dockerfile，再把映像檔瘦身
date: 2026-12-17
tags:
  - docker
  - dockerfile
  - 學習筆記
draft: false
---

> 對應影片：容器課 3-1、3-2（動作 19～27）

前兩篇都是用別人做好的映像檔。這篇要把部落格做成**自己的**映像檔，再把它從 958MB 減到 105MB。

## 一、Dockerfile 是做映像檔的食譜

Quartz 本身就附了一份 Dockerfile，大致長這樣：

| 指令 | 做什麼 |
|---|---|
| `FROM node:22-slim` | 從哪一包環境開始 |
| `COPY ...` | 把材料（套件清單、程式）放進去 |
| `RUN npm install ...` | 在裡面執行安裝 |
| `CMD [...]` | 容器開起來之後要跑的程式（這裡是部落格預覽） |

照食譜建置，再用它跑起來：

```
docker build -t study-blog:v1 .
docker run -d --name blog -p 8080:8080 study-blog:v1
docker logs -f blog
```

`build` 最後那個 `.` 是「材料就在目前這個資料夾」，漏掉就不能建。`logs -f` 會一直追蹤紀錄，看到 `Started a Quartz server listening at http://localhost:8080` 就好了；按 Ctrl+C 只是停止看，容器不會停。

![[container-3-1-blog.png]]

## 二、建置快取：只改一篇文章，為什麼重建這麼快

改一個字再 `build` 一次，裝套件那幾步都顯示 `CACHED`，只有最後的 `COPY . .` 重做。我第一次建置花了約 31 秒，改字後重建只要 0.5 秒左右。

Dockerfile 的每一行是一層，前面的層材料沒變就直接沿用上次的結果。所以官方的寫法是**先複製套件清單、裝套件，最後才複製常常改的文章**：越少變動的放越前面。

## 三、.dockerignore：不該送進去的別送

```
node_modules
public
.git
.quartz-cache
```

寫法跟 `.gitignore` 一樣。這些東西要嘛會在建置時重新產生，要嘛根本用不到，送給 Docker 只會讓材料變大、建置變慢。

## 四、多階段建置：成品只留網頁

v1 有 958MB，因為裡面有整套 Node 和所有套件。但看網站的人只需要建好的 HTML。做法是分兩段：

1. 第一段用 Node 把網站建好（產出 `public`）
2. 第二段換成 `nginx:alpine`，**只**把 `public` 複製過去

最後的映像檔只剩第二段，Node 和套件都不在裡面。nginx 本來就會在 80 送網頁，所以不用寫 `CMD`。

```
docker build -f Dockerfile.site -t study-blog:v2 .
docker images study-blog
docker run -d --name site -p 8081:80 study-blog:v2
```

| 版本 | 大小 |
|---|---|
| study-blog:v1（寫作版，含 Node） | 958MB |
| study-blog:v2（正式版，只有 nginx＋網頁） | 105MB |

![[container-3-2-v2.png]]

## 五、我卡住的地方：npm ci 失敗

第一次建 v2 就失敗了，錯誤是：

```
npm error code EUSAGE
npm error `npm ci` can only install packages when your package.json and package-lock.json ... are in sync.
npm error Missing: shiki@4.6.1 from lock file
```

`npm ci` 只肯照 `package-lock.json` **一模一樣**地安裝，lock 檔和 `package.json` 對不上就直接停。練習範本的 lock 檔比較舊，所以踩到了。

我的修法是讓第一段跟 Quartz 官方 Dockerfile 一致：先裝 git，改用 `npm install`，再跑 `npx quartz plugin install` 裝好外掛，最後才 `COPY . .` 和 `npx quartz build`。第二段不變。重建後 v2 就成功了。

> 如果之後 lock 檔更新到跟 `package.json` 一致，`npm ci` 反而是比較好的選擇：裝出來的版本每次都一樣。

## 這一篇的重點

- Dockerfile：FROM 選底、COPY 放材料、RUN 安裝、CMD 開機要跑什麼
- 少變的放前面，建置快取才保得住
- 多階段建置把「做網站的工具」和「網站成品」分開，成品小很多

上一篇：[[04-container/02-logs-exec-volumes|02 看紀錄、進容器、把資料掛出來]]　下一篇：[[04-container/04-registry-and-compose|04 推上映像倉庫，改用 compose 管理]]
