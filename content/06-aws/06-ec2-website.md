---
title: 06 EC2：把課程網站開起來
date: 2026-12-21
tags:
  - aws
  - ec2
draft: false
---

> 對應影片：AWS 上雲實作 單元 6

這章真的把網站跑起來。先做一個 IAM 角色讓 EC2 能唯讀 S3，再開一台 t3.micro，放進上一章的公有子網路和安全群組，開機腳本（user data）負責裝 Docker、拉網站、同步照片。幾分鐘後用瀏覽器打開機器的公有 IP，網頁和兩張 S3 照片都出來了。

## 實作步驟

**先做角色**

1. IAM →「角色」→「建立角色」，受信任實體選「AWS 服務」，使用案例選 EC2。

![[aws-6-01-trust-ec2.jpg]]

2. 權限搜尋並勾選 `AmazonS3ReadOnlyAccess`，角色名稱 course-site-role，加標籤後建立。

**再開機器**

3. EC2 →「啟動執行個體」，名稱 course-site-web，AMI 選 Amazon Linux 2023，類型 t3.micro。
4. 金鑰對選「不使用金鑰對繼續」（之後用 EC2 Instance Connect 連）。
5. 網路設定按「編輯」：VPC 選 course-site-vpc、子網路選 public1、自動指派公有 IP 啟用、安全群組選「現有」的 course-site-web。

![[aws-6-06-ec2-network.jpg]]

6. 展開「進階詳細資訊」：IAM 執行個體設定檔選 course-site-role；最下面的「使用者資料」貼上課程倉庫 `aws/user-data.sh` 的內容。

![[aws-6-07-userdata.jpg]]

7. 按「啟動執行個體」，等狀態變「執行中」、狀態檢查 3/3 通過。
8. 複製公有 IPv4，用 `http://` 開頭在瀏覽器打開 `/aws-saa.html`，課程頁和 S3 的兩張照片都出現。

![[aws-6-10-site-live.jpg]]

9. 想看開機過程：選執行個體 →「連線」→ EC2 Instance Connect，執行 `sudo tail /var/log/cloud-init-output.log`。

## 我學到的

- **用角色，不放金鑰**：EC2 掛上角色後會自動拿到臨時憑證，主機上不用存任何存取金鑰，被入侵也比較不會外洩長期憑證。
- **user data 只在第一次開機跑**：腳本寫錯就得重建機器或自己連上去補跑，所以開機日誌（cloud-init）要會看。
- **不用金鑰對也能連進去**：EC2 Instance Connect 直接在瀏覽器開終端機，搭配上一章只開給它的 SSH 規則。
- 跟 [[04-container/index|容器課]]一樣，網站其實是 Docker 容器，只是這次跑在雲端的機器上。
