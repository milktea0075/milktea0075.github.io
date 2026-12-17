---
title: 02 看紀錄、進容器、把資料掛出來
date: 2026-12-17
tags:
  - docker
  - 容器
  - 學習筆記
draft: false
---

> 對應影片：容器課 2-1、2-2（動作 12～18）

網站出狀況時要查得到原因；容器換掉時，資料不能跟著不見。這篇處理這兩件事。

## 一、先看紀錄：請求有沒有進來

```
docker logs web
```

每一行像 `"GET / HTTP/1.1" 200` 就是一次網頁請求，`200` 代表成功。看得到這行，代表網路是通的，問題要往網站本身找。

## 二、進到正在跑的容器裡

```
docker exec -it web sh
ls /usr/share/nginx/html
cat /usr/share/nginx/html/index.html
exit
```

- `run` 是用映像檔**開新容器**；`exec` 是在**已經在跑**的容器裡多執行一個程式。
- `-i` 讓你能輸入、`-t` 給你一個終端機畫面，合起來才能互動。
- `exit` 只是離開你開的 shell，nginx 照樣在跑。

在裡面把首頁改成一頁施工中：

```
echo "<h1>Blog under construction</h1>" > /usr/share/nginx/html/index.html
```

![[container-2-1-construction.png]]

> 我是用腳本跑的，沒有互動終端機，所以改成 `docker exec web sh -c '指令'` 一次送一行進去，結果一樣。

## 三、刪掉重開，改過的東西就不見了

```
docker rm -f web
docker run -d --name web -p 8080:80 nginx
```

網頁又變回歡迎頁。新容器是從映像檔重新開始的，舊容器裡改的檔案跟著舊容器一起丟掉了。**重要的資料不能只放在容器裡。**

## 四、把主機的資料夾「接」進容器

```
mkdir site
echo "<h1>Hello from site folder</h1>" > site/index.html
docker rm -f web
docker run -d --name web -p 8080:80 -v "$PWD/site":/usr/share/nginx/html nginx
```

`-v 主機路徑:容器路徑` 跟 `-p` 一樣，左邊主機、右邊容器。`$PWD` 會換成目前所在的資料夾，因為這裡要寫完整路徑。

![[container-2-2-site.png]]

接著在主機上把字改成 `Hello again`，不用重開容器，網頁就變了。再把容器刪掉重開，內容還在，因為檔案本來就放在主機上。

## 這一篇的重點

- 查問題先 `docker logs`，再 `docker exec` 進去看檔案
- 直接改容器裡的檔案，容器一換就沒了
- 要留下來的資料放主機，用 `-v` 掛進去

上一篇：[[04-container/01-images-and-containers|01 映像檔與容器]]　下一篇：[[04-container/03-dockerfile-and-slim|03 寫 Dockerfile，再把映像檔瘦身]]
