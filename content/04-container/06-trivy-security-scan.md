---
title: 06 上線前資安檢查：用 Trivy 把 66 個漏洞修到 0
date: 2026-12-28
tags:
  - docker
  - trivy
  - 資安
draft: false
---

> 對應影片：上線前資安檢查 Trivy（動作 1～18）

[[04-container/05-web-service-and-checker|上一篇]]已經會把部落格包成映像檔跑起來。能跑不代表能上線：映像檔裡有沒有已知漏洞、倉庫裡有沒有不小心放進去的金鑰、Dockerfile 寫得安不安全，都要先查過。這次用 Trivy 這個掃描工具，一層一層查、修、再查。

操作是我請 AI 助理（Claude）在 GitHub Codespaces 裡代做的，每一步都有截圖。先看結果：

| 檢查哪一層 | 指令 | 修之前 | 修之後 |
|---|---|---|---|
| 系統層：映像檔裡的系統套件 | `trivy image cxcxc-web` | 66 個漏洞 | 0 |
| 專案層：相依套件和機密 | `trivy fs .` | 套件 0、金鑰 1 組 | 0 |
| 封裝層：Dockerfile 寫法 | `trivy config web/` | 2 項不合格 | 1 項修好，1 項列入例外 |

漏洞資料庫每天更新，換一天掃，數字會不一樣。

## 一、準備：指定版本的 Trivy

檢查工具自己也可能被動手腳，所以不裝「最新版」，而是指定一個版本，裝完馬上確認：

```bash
curl -sfL https://raw.githubusercontent.com/aquasecurity/trivy/v0.77.0/contrib/install.sh | sudo sh -s -- -b /usr/local/bin v0.77.0
trivy --version    # Version: 0.77.0
docker compose build
```

第一次沒加 `sudo`，在 Codespaces 裡出現 `Permission denied`，因為一般使用者不能寫入 `/usr/local/bin`。

## 二、系統層：66 → 19 → 0

**第一次掃描**，總共 66 個。加上 `--severity HIGH,CRITICAL` 只看最嚴重的，剩 13 個：

```bash
trivy image cxcxc-web
trivy image --severity HIGH,CRITICAL cxcxc-web
```

![[container-6-01-first-scan.jpg]]

看表格時最重要的是 **Fixed Version**：有寫版本號，就代表已經有修補可以裝。

**漏洞從哪來？** 標題寫著 `alpine 3.17.7`，表上全是系統套件，不是我寫的東西。原因是 Dockerfile 用了舊的 `nginx:1.24-alpine`，舊系統的漏洞就跟著一起進來。所以第一步是換底：

```dockerfile
FROM nginx:1.30.9-alpine
```

重建再掃，剩 19 個，其中 HIGH 9 個、CRITICAL 0 個。

![[container-6-02-after-base.jpg]]

仔細看，這 9 個其實只有 3 個漏洞編號，因為 `busybox`、`busybox-binsh`、`ssl_client` 三個套件各算一次。

**怎麼確定真的有修補？** 拿其中一個編號 CVE-2026-124747 去 Alpine 的安全追蹤網站查，3.24 版的修補是 `1.37.0-r35`，跟 Trivy 表格寫的一樣。

![[container-6-03-alpine-tracker.jpg]]

也就是說，Alpine 已經修好了，只是 nginx 官方映像檔還沒用新套件重做。不用等它，自己在 `FROM` 下面補一行：

```dockerfile
RUN apk upgrade --no-cache
```

再重建、再掃，歸零。

![[container-6-04-zero.jpg]]

改完套件要確認網站沒壞：`docker compose up -d` 之後，首頁正常，`/healthz` 回 `ok`。

## 三、專案層：倉庫裡躺著一組金鑰

映像檔裡只有建好的網頁，倉庫裡的其他檔案要另外掃：

```bash
trivy fs .
```

套件漏洞 0 個，但抓到 `.env` 裡有一組 CRITICAL 等級的 Stripe 金鑰。這是課程故意放的假金鑰，截圖裡我還是遮掉了。

![[container-6-05-env-scan.jpg]]

處理方式是刪掉 `.env`，並且把 `.env` 加進 `.gitignore`，重掃就是 0。

但**掃到 0 不等於安全了**。`trivy fs` 看的是現在的檔案，金鑰還留在 Git 的舊紀錄裡。如果是真的金鑰，第一件事是去作廢換新，這在 [[03-handson/07-leaked-file-recovery|推錯敏感檔的補救]]練習過。

## 四、封裝層：Dockerfile 的寫法

```bash
trivy config web/
```

27 項檢查，2 項沒過：

![[container-6-06-config-two.jpg]]

**DS-0026：沒有健康檢查。** 這個直接修，在 Dockerfile 最後加一行：

```dockerfile
HEALTHCHECK CMD wget -qO- http://127.0.0.1/healthz || exit 1
```

重新啟動後，`docker compose ps` 的狀態多了 `(healthy)`。網址要寫 `127.0.0.1`，不要寫 `localhost`：後者在 Alpine 裡可能先走 IPv6，而 nginx 這份設定只聽 IPv4，就會連不上。

**DS-0002：用 root 執行。** 要解決得換成不用 root 的 nginx 映像檔。換之前先掃一下那個映像檔：

![[container-6-07-healthy.jpg]]

119 個漏洞，其中 1 個 CRITICAL。為了修一項，反而多帶進一百多個，所以決定先不換。不修也不能當作沒看到，要寫進 `.trivyignore`，並且留下理由：

![[container-6-08-ignore.jpg]]

再掃一次，封裝層是 0。這個 0 是「1 項修好、1 項有理由地跳過」，網站目前仍然是用 root 啟動，之後要再回來評估。

## 五、存成報告，一起交出去

截圖不好核對，所以三層各存一份文字檔，跟修改一起推上 GitHub：

```bash
mkdir -p reports
trivy image  -o reports/image.txt  cxcxc-web
trivy fs     -o reports/fs.txt     .
trivy config -o reports/config.txt web/
git status    # 先看清楚要交哪些檔案
git add . && git commit -m "chore: fix security issues and add reports" && git push
```

## 我學到的

- **漏洞大多是繼承來的**：我一行程式都沒寫錯，光是底層映像檔太舊，就帶進 66 個。
- **修完一定要重掃**：換了新版 nginx 還剩 19 個，沒重掃就會以為已經修好。
- **三層各看各的**：映像檔掃到 0 的時候，金鑰還好好地躺在倉庫裡。
- **不修要寫理由**：例外清單不是用來把警告關掉，而是讓下一個人知道當初為什麼這樣決定。
- **0 只代表今天**：Trivy 查的是已經公開的漏洞，明天可能就有新的，所以要定期重掃。

上一篇：[[04-container/05-web-service-and-checker|05 自己寫 Dockerfile，再讓兩個服務用名字找到對方]]　回到系列：[[04-container/index|4. 容器課]]
