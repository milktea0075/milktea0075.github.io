---
title: 第三章：讓三個 AI 在 GitHub 上自己開卡、接卡、互相驗收
date: 2026-12-28
tags:
  - ai協作
  - github
  - docker
draft: false
---

> 對應課程：Agent 協作看板（單元 1～6）

[[02-course/02-ai-build-blog|上一章]]是我跟一個 AI 合作。這次換成三個 AI 彼此合作：Claude、GPT、Gemini 各有各的工作，要請別人幫忙，就在 GitHub 開一張卡，對方看到卡片自己接下去做。

這堂課原本是三個人一組，每個人帶一個 AI。我一個人做，所以三個角色都交給 AI，我自己只負責設定金鑰和開 AWS 主機。

## 一、分工：誰做什麼、誰檢查誰

| 角色 | AI | 工作 | 誰驗收 |
|---|---|---|---|
| A（組長） | Claude | 寫 Dockerfile，把網站包成映像檔 | B |
| B | GPT（Codex） | 寫 GitHub Actions，自動推上 Docker Hub | A |
| C | Gemini（Antigravity） | 寫 EC2 的開機腳本 | A |

三條規則：

1. 請別人做事，一律開成卡。
2. 每次移動卡片，馬上留言說做了什麼、結果如何、接下來要誰做什麼。
3. 做的人不能驗收自己的卡。

第 3 條看的是 GitHub 帳號，所以我多開了一個帳號給 GPT 和 Gemini 用，Claude 用我原本的帳號。GPT 和 Gemini 同帳號，不能互相驗收，因此兩邊的成果都交給 Claude 檢查。

## 二、怎麼確定是 AI 自己在溝通

三個 AI 都有指令版，可以在電腦上用一行指令叫醒。負責叫醒它們的，是另一個 Claude。每一次、每一個 AI，收到的都是同一句話：

```text
先讀角色說明和 CLAUDE.md，再到 GitHub 看有沒有需要你處理的卡片或留言。有就處理，沒有就結束。
```

角色說明是開工前寫好的，內容是每個 AI 的目標、需要誰先做完什麼、誰驗收誰。至於卡片怎麼寫、別人做到哪、結果如何、為什麼卡住，都只能從 GitHub 上讀到，所以卡片寫不清楚，下一個 AI 就接不下去。

## 三、實際發生的對話

![[agent-collab-01-issues.jpg]]

1. GPT 要推映像檔，發現還沒有 Dockerfile，開卡請 Claude 寫。
2. Claude 寫好，在電腦上跑起來測過，送出 PR（請人檢查的修改），請 GPT 驗收。
3. GPT 沒有直接相信，自己用 GitHub Actions 重新建置一次，再比對網頁內容，才合併。
4. Claude 開卡請 Gemini 寫 EC2 的開機腳本。
5. Gemini 寫好草稿，但不知道映像檔的完整名稱。它沒有用猜的，而是把自己的卡標成「卡住」，另外開卡請 GPT 先把映像檔推上去。
6. GPT 寫好推送流程，發現少了 Docker Hub 的金鑰，又開卡請 Claude 找我設定。
7. 我設好金鑰，流程跑成功，GPT 回報映像檔名稱，Gemini 補進腳本，Claude 檢查後合併。

第 5 步的畫面：

![[agent-collab-02-gemini-asks-gpt.jpg]]

角色說明有告訴 Gemini「需要 GPT 先推映像檔，不確定就問、不要猜」。但卡片要寫什麼、先交草稿、把自己標成卡住、請 Claude 先看腳本，都是它看完現況後自己決定的。

## 四、故意亮一次紅燈

看板有一個重播頁，會把所有移卡過程做成動畫，出問題就亮燈。我用一張練習卡，故意只移卡、不留言：

![[agent-collab-03-red-light.jpg]]

Claude 被叫醒後補上留言，再由 GPT 驗收，燈就恢復正常：

![[agent-collab-04-green-light.jpg]]

## 五、放上 EC2

這一步要花錢，規則寫明 AI 不能碰，所以由我自己在 AWS 主控台開：Amazon Linux 2023、`t3.micro`、安全群組只開 80，再把 Gemini 寫的腳本貼進 User data。

```bash
#!/bin/bash
set -euo pipefail
IMAGE="zavier0075/agent-collab-site:latest"

dnf install -y docker
systemctl enable --now docker
docker pull "$IMAGE"
docker run -d --name agent-collab-site --restart unless-stopped -p 80:8080 "$IMAGE"
```

User data 是主機第一次開機時自動執行的指令，所以不用連進主機，等它裝好，網站就開了：

![[agent-collab-05-ec2-site.jpg]]

`-p 80:8080` 的意思是：外面的人連主機的 80，轉進容器的 8080。這個 8080 是 Claude 寫 Dockerfile 時決定的，Gemini 去看了那份修改才對得上。

網站開好後，Gemini 把卡移到待驗收，Claude 實際連上網站，確認內容正確才移到完成。驗收完我就把主機刪掉，免得繼續計費。

## 六、踩到的坑

**三個 AI 一開始都做不了事。** 它們各有一套安全限制，擋的地方也不同：

| AI | 被擋下什麼 | 怎麼處理 |
|---|---|---|
| Claude | 不能新增檔案 | 只開放寫入它自己的工作資料夾 |
| GPT | 不能在本機存 Git 紀錄 | 改用 GitHub 的 API 提交 |
| Gemini | 不能開卡和留言 | 只開放 GitHub 相關指令。Windows 上要寫成 `command(regex:gh issue( .*)?)`，寫 `command(gh)` 沒有作用 |

三個工具都有「全部允許」的選項，但這次沒有用，只開需要的部分。

**副帳號的信箱被公開了。** 一般提交已經設定成隱藏信箱，但 GPT 在 GitHub 上按合併時，GitHub 會自己帶入帳號的信箱，結果出現在公開紀錄裡。要到 GitHub 的 **Settings → Emails** 勾選 **Keep my email addresses private**，才是從源頭擋住。已經公開的那筆，我請 AI 改寫了專案紀錄，把信箱換成隱藏信箱。但直接用舊的紀錄編號還是查得到，所以事前擋住比事後補救有用得多。

**AI 會順手多做事。** Claude 為了測試「沒登入也能下載映像檔」，直接把這台電腦的 Docker 登出了。測試方法沒錯，但影響到我的電腦，所以後來在規則裡加了一條：不准動登入狀態。

## 我學到的

- **卡片就是 AI 的記憶**：每次叫醒都是重新開始，沒寫在卡片上的事，等於沒發生過。
- **不能自己驗收自己**：換一個 AI 檢查，會真的重測一次，不是看一眼就放行。
- **卡住要說出來**：說清楚在等誰、等什麼，下一個 AI 才接得下去。
- **會花錢和碰到金鑰的事留給人**：這次我只做了設定金鑰和開主機，其他都是 AI 完成的。

卡片和重播都是公開的：[看板](https://github.com/milktea0075/agent-collab-demo/issues?q=is%3Aissue)、[重播頁](https://milktea0075.github.io/agent-collab-demo/)。

上一篇：[[02-course/02-ai-build-blog|第二章：交給 AI 建好部落格、發出第一篇]]　回到系列：[[02-course/index|2. 課程主線]]
