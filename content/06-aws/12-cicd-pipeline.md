---
title: 12 CI/CD：文章推上去，網站自己更新
date: 2026-12-30
tags:
  - aws
  - cicd
draft: false
---

> 對應影片：AWS CI/CD 實戰 單元 2～9

這個部落格一直是靠 GitHub Actions 上線的，做法寫在 [[03-handson/03-github-actions-deploy|自動上線]] 那篇。這次在 AWS 上把同一件事重做一遍：文章推上去，自動檢查、做成網站、放上網路。用的是另一個示範部落格，練習完就整套刪掉。

兩邊的零件可以一個一個對起來：

| 要做的事 | GitHub 這邊 | AWS 這邊 |
| --- | --- | --- |
| 放文章和程式 | GitHub 倉庫 | CodeCommit |
| 有人推送就開始跑 | Actions 的 `on: push` | CodePipeline（靠 EventBridge 規則通知） |
| 檢查文章、做出網站 | Actions 的 build 和 test | CodeBuild，步驟寫在 `buildspec.yml` |
| 網站上線 | GitHub Pages | Amplify Hosting |
| 查紀錄 | Actions 頁面 | CloudWatch Logs |

實際花的時間：

| 動作 | 結果 | 時間 |
| --- | --- | --- |
| 第一次手動建置 | 測試頁變成完整的部落格 | 約 1 分鐘 |
| 改首頁標題後推送 | 自動上線 | 不到 2 分鐘 |
| 推一篇沒有日期的文章 | 被擋下，網站沒有受影響 | 修好後推送，約 1 分鐘回到綠燈 |

## 實作步驟

**先有一個網址**

1. 開一個新專案，先設好零支出預算，只要開始花錢就會寄信。
2. 做一個只有一行字的 `test.zip`，在 Amplify 選「不使用 Git 進行部署」上傳。網址打得開，代表放網站的地方沒問題，後面出錯就不用懷疑這一段。

![[aws-12-01-test-page.jpg]]

**把程式放進 CodeCommit**

3. 建立儲存庫，在 CloudShell 把示範部落格抓下來，再推到 CodeCommit。CloudShell 已經是登入狀態，設定 `git config --global credential.helper '!aws codecommit credential-helper $@'` 之後，推送不用另外輸入帳號密碼。

**讓 CodeBuild 做網站**

4. 先建立給 CodeBuild 用的角色，政策只開放它需要的四種服務：日誌、CodeCommit、Amplify、S3。

![[aws-12-02-four-services.jpg]]

5. 建立建置專案。要部署到哪個 Amplify 應用程式，用環境變數告訴它，不寫死在檔案裡。
6. `buildspec.yml` 分成四段：安裝套件、檢查文章有沒有寫日期、做出網站、上傳到 Amplify 並等它回報成功。第一次建置每一段都通過。

![[aws-12-03-build-phases.jpg]]

**用 CodePipeline 串起來**

7. 建立管道：來源是 CodeCommit 的 main，建置是剛才的 CodeBuild 專案。測試和部署兩關都略過，因為 `buildspec.yml` 裡已經做了。
8. 改首頁的一個小標題再推送，不用按任何按鈕，管道自己開始跑，兩關都綠燈。

![[aws-12-04-auto-green.jpg]]

![[aws-12-05-heading-live.jpg]]

**故意推一篇壞掉的文章**

9. 推一篇沒有日期的 `bad-note.md`，Build 亮紅燈。

![[aws-12-06-build-red.jpg]]

10. 打開日誌，直接寫出是哪個檔案、缺了什麼。停在檢查這一關，後面的部署沒有執行，所以網站還是上一個好的版本。

![[aws-12-07-missing-date.jpg]]

**開分支和提取請求**

11. 開一個分支改文章，在 CodeCommit 建立提取請求，看過差異再合併。合併到 main 之後，管道一樣自動跑。流程和 [[03-handson/06-branch-and-pr|GitHub 的分支與 PR]] 幾乎相同。

![[aws-12-08-pr-diff.jpg]]

**請 AWS assistant 找原因**

12. 再推一次壞掉的文章，這次不看日誌，直接在主控台用中文問它為什麼失敗。它自己查了管道和建置日誌，指出 `bad-note.md` 沒有 `date`，並給了兩種修法：補上日期，或刪掉這個檔案。

![[aws-12-09-assistant-cause.jpg]]

**收尾**

13. 照順序刪除：Amplify、管道、CodeBuild 專案、S3 桶、CodeCommit 儲存庫、三個角色、五個政策、日誌群組。桶裡有 12 個檔案，要先清空才能刪。

![[aws-12-10-s3-emptied.jpg]]

14. 最後用指令把每一類資源再列一次，全部是空的才算收乾淨。預算提醒留著。

![[aws-12-11-final-check.jpg]]

## 遇到的狀況

- **來源欄位一直轉圈**：建立管道時，來源選了 CodeCommit，儲存庫欄位卻一直載入不出來。先改選 Amazon S3，再選回 CodeCommit，欄位就出現了。
- **成功訊息寫成「已成功刪除」**：建立 CodeBuild 專案後，中文畫面這樣顯示，但專案其實有建好。這是翻譯錯誤，看清單比看訊息可靠。
- **預算的收件人要驗證**：填了信箱還不夠，要到信箱裡點確認，才會真的收到通知。

## 我學到的

- **換平台，流程不變**：推送、檢查、建置、上線這四件事，在 GitHub 和 AWS 都一樣，差別只在由哪個服務負責。
- **檢查要放在部署前面**：文章有問題就停在檢查，網站不會跟著壞。這和我在 [[03-handson/05-add-test-stage|加上 test 站]] 時做的是同一個道理。
- **AWS 的零件多，權限也切得比較細**：GitHub Actions 一份檔案就能跑，AWS 要自己接起五個服務，但每個服務能做什麼，都清楚寫在角色裡。
- **自動建立的東西也要記得刪**：我只動手建了 CodeBuild 那一個角色，刪的時候卻有三個角色和五個政策，其餘都是主控台在設定過程中產生的。先列清單再刪，才不會漏掉或誤刪。
