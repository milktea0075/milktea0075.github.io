---
title: 03 Actions 自動部署
date: 2026-12-16
tags:
  - github-actions
  - devops
  - 學習筆記
draft: false
---

> 對應影片：手打課 3-1（動作 36～43）

上一篇 [[03-handson/02-git-remote-push-pull|2-1　推上 GitHub]] 只是把紀錄放上雲端，網站還沒有。這一節讓 GitHub 在每次 push 之後，自動把網站做好、放上線。這就是 CI/CD 裡的 CD（持續部署）。

## 一、流程檔：寫給 GitHub 的工作說明書

GitHub Actions 只會去一個固定位置找說明書：`.github/workflows/` 底下的 `.yml` 檔。Quartz 官方文件已經寫好一份，複製過來改兩處（共三行）：

1. 觸發的分支 `v5` 改成 `main`：我的主線叫 main，寫錯就永遠不會觸發。
2. 兩行 `npx quartz ...` 改成 `node quartz/bootstrap-cli.mjs ...`：在 Windows 存檔時，quartz 這個啟動檔會失去「可以執行」的標記，第二次推送起就會 Permission denied。直接用 node 跑同一個檔就沒這問題。

![[handson-3-1-yml.png]]

看懂結構：

| 區塊 | 意思 |
|---|---|
| `on: push: branches: [main]` | 什麼時候開工：main 收到推送 |
| `permissions` | 給這份流程的權限，例如可以寫 Pages |
| `jobs: build` | 第一站：裝套件、做出網站、打包上傳 |
| `jobs: deploy` + `needs: build` | 第二站：等 build 成功才上架 |

`needs` 是重點：前一站沒過，後一站就不跑，網站會停在上一個好的版本，不會被做壞的版本蓋掉。

## 二、開啟 GitHub Pages

倉庫 Settings → Pages → Source 選 **GitHub Actions**，意思是「網站由流程檔負責發布」。設好之後可以用指令確認：

![[handson-3-1-pages.png]]

## 三、推送，看它自己跑

```powershell
git add .github/workflows/deploy.yml
git commit -m "加上自動部署"
git push
```

推上去後到 Actions 分頁，多了一筆 run，名稱就是 commit 說明。點進去可以看到 build → deploy 兩站，全綠就是成功：

![[handson-3-1-actions.png]]

![[handson-3-1-run.png]]

我第一次推的時候被 GitHub 擋下來：`refusing to allow an OAuth App to create or update workflow ... without workflow scope`。意思是登入用的權限裡少了「可以改流程檔」這一項。流程檔能在 GitHub 的機器上跑任何指令，所以 GitHub 特別把它分出來要另外授權。到 github.com/login/device 補授權 workflow 之後就推得上去了。

## 四、驗收

打開 https://milktea0075.github.io/study-blog/ ，左邊看得到兩篇文章：

![[handson-3-1-site.png]]

## 五、我的心得

這一節讓我真正看到 [[02-course/01-devops-course-reflection|課程心得]] 裡說的「印刷和上架」是怎麼發生的。以前要手動做的 build、上傳，現在只要 push，剩下都是流程檔照表操課。出問題時也知道去哪找：Actions 分頁 → 那一筆 run → 紅叉的那一站。

## 自我檢查

1. 流程檔放在 `.github/workflow/deploy.yml`（少一個 s）會怎樣？（GitHub 找不到，永遠不會跑）
2. build 失敗時，deploy 會跑嗎？網站會怎樣？（不會；網站停在上一個成功的版本）
3. 為什麼推流程檔需要額外的 workflow 權限？（流程檔能在 GitHub 上執行指令，權限比一般檔案大）

下一篇：[[03-handson/04-read-actions-logs|04 看懂 Actions 紅叉]]
