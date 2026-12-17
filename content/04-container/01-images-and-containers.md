---
title: 01 映像檔與容器：拉下來、跑起來、收乾淨
date: 2026-12-17
tags:
  - docker
  - 容器
  - 學習筆記
draft: false
---

> 對應影片：容器課 1-1、1-2（動作 01～11）

想跑一個 Node 寫的網站，不一定要先在電腦裝 Node。只要有 Docker，就能把「已經裝好 Node 的環境」整包拉下來用。

## 一、先分清楚：映像檔和容器

- **映像檔（image）**：一包裝好軟體的環境，唯讀，可以重複使用。像一張安裝好的光碟。
- **容器（container）**：用映像檔開起來的「一次執行」。同一張光碟可以開很多個容器。

映像檔的名字寫成 `名稱:標籤`。`node:22-slim` 的意思是「Node 22 的精簡版」。沒寫網址時，Docker 預設去 Docker Hub 找。

## 二、拉下來、看清單、跑一次

```
docker version
docker pull node:22-slim
docker images
docker run node:22-slim node -v
```

- `docker version` 要看到 Client 和 Server 兩段都有版本號，Server 有回應才代表 Docker 引擎真的在跑。
- `docker run node:22-slim node -v` 分兩半讀：前半是「用這包開一個容器」，後半是「開起來之後做什麼」。我這次印出 `v22.24.0`，印完事情就做完了，容器跟著結束。

> 小提醒：Docker 29 的 `docker images` 欄位改成 `IMAGE / ID / DISK USAGE / CONTENT SIZE`，跟舊教學上的 `REPOSITORY / TAG / SIZE` 不一樣，但意思相同，`IMAGE` 欄就是「名稱:標籤」。

## 三、結束的容器還在，要自己收

```
docker ps        # 只列正在跑的 → 空的
docker ps -a     # 全部都列 → 剛剛那個是 Exited
docker rm 6be4   # 編號打前幾碼就夠
```

`Exited` 的容器不吃 CPU，但會一直留在清單裡。用完就 `rm`。刪掉的是容器，映像檔還在，隨時可以再開一個新的。

## 四、讓網站在背景一直跑，別人連得進來

```
docker run -d --name web -p 8080:80 nginx
docker ps
```

| 參數 | 意思 |
|---|---|
| `-d` | 在背景跑，終端機馬上還給你 |
| `--name web` | 取名字，之後指令直接用名字 |
| `-p 8080:80` | 主機的 8080 接到容器的 80。**冒號左邊是主機，右邊是容器** |

機器上沒有 nginx 也沒關係，Docker 會自己去拉。打開 8080 就看到 nginx 的歡迎頁：

![[container-1-2-nginx.png]]

## 五、stop 是關機，rm 才是丟掉

```
docker stop web     # 網頁連不上，狀態變 Exited
docker start web    # 原樣開回來
```

`stop` 之後容器和它的設定（名字、連接埠）都還在，隔天 `start` 就回來，不用重打那串參數。我用 `curl` 確認過：stop 之後連線回 `000`（連不上），start 之後又看到歡迎頁。

## 這一篇的重點

- 映像檔是材料，容器是一次執行；`rm` 刪容器，映像檔不受影響
- `-p 主機:容器`，左主機右容器
- 每天收工用 `stop`，隔天 `start`；真的不要了才 `rm`

下一篇：[[04-container/02-logs-exec-volumes|02 看紀錄、進容器、把資料掛出來]]
