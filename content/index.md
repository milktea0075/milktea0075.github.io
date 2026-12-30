---
title: ZAVIER 的學習筆記
---

我是網工班的學員，這裡記錄我學 DevOps、Git 和雲端的過程。每學一段就寫一篇，寫給未來的自己，也當作作品集。

## 建議閱讀順序

左邊目錄的編號就是閱讀順序：先讀 1，再讀 2、3、4、5、6、7、8；每個系列裡從 01 開始。

| 系列 | 文章 |
|---|---|
| [[01-start/index\|1. 從這裡開始]] | [[01-start/01-why-learning-blog\|01 為什麼要寫學習部落格]] |
| [[02-course/index\|2. 課程主線：網工班 DevOps]] | [[02-course/01-devops-course-reflection\|01 課程心得（第一章）]]<br>[[02-course/02-ai-build-blog\|02 交給 AI 建好部落格（第二章）]]<br>[[02-course/03-ai-agent-collab\|03 三個 AI 在 GitHub 上協作（第三章）]] |
| [[03-handson/index\|3. 手打課：Git 與 CI/CD]] | [[03-handson/01-git-three-areas-and-revert\|01 Git 三個區域與 revert]]（1-1、1-2）<br>[[03-handson/02-git-remote-push-pull\|02 推上 GitHub]]（2-1）<br>[[03-handson/03-github-actions-deploy\|03 Actions 自動部署]]（3-1）<br>[[03-handson/04-read-actions-logs\|04 看懂 Actions 紅叉]]（3-2）<br>[[03-handson/05-add-test-stage\|05 加上 test 站]]（4-1）<br>[[03-handson/06-branch-and-pr\|06 用 branch 和 PR 改文章]]（5-1）<br>[[03-handson/07-leaked-file-recovery\|07 推錯敏感檔的補救]]（5-2）<br>[[03-handson/08-team-repo-pr\|08 小組共用倉庫：各開 branch 發 PR]]（6-1）<br>[[03-handson/09-review-and-merge-conflict\|09 互相審查 PR 與合併衝突]]（6-2） |
| [[04-container/index\|4. 容器課：從拉取到交付]] | [[04-container/01-images-and-containers\|01 映像檔與容器]]（1-1、1-2）<br>[[04-container/02-logs-exec-volumes\|02 看紀錄、進容器、掛載]]（2-1、2-2）<br>[[04-container/03-dockerfile-and-slim\|03 Dockerfile 與瘦身]]（3-1、3-2）<br>[[04-container/04-registry-and-compose\|04 映像倉庫與 compose]]（4-1、4-2）<br>[[04-container/05-web-service-and-checker\|05 自己寫 Dockerfile 與多服務 compose]]（5-1～5-3）<br>[[04-container/06-trivy-security-scan\|06 上線前資安檢查：用 Trivy 把 66 個漏洞修到 0]] |
| [[05-monitoring/index\|5. 監控課：用 Prometheus 盯住網站]] | [[05-monitoring/01-nginx-status-and-exporter\|01 狀態頁和 exporter]]（1-1、1-2）<br>[[05-monitoring/02-prometheus-scrape-and-rate\|02 定時抓數字與 rate]]（2-1、2-2）<br>[[05-monitoring/03-alert-rules\|03 告警規則]]（3-1、3-2） |
| [[06-aws/index\|6. AWS 上雲：把課程網站搬上雲]] | [[06-aws/01-project-and-budget\|01 建立專案與預算]]（單元 1）<br>[[06-aws/11-cloudformation\|11 CloudFormation：把整套環境寫成一份檔案]]<br>[[06-aws/12-cicd-pipeline\|12 CI/CD：文章推上去，網站自己更新]] |
| [[07-luanti-warmup/index\|7. 考前暖身賽：Luanti 遊戲伺服器維運]] | [[07-luanti-warmup/01-r2-host-setup\|01 R2 主機工程師：開一台會自己上線的遊戲伺服器]]<br>[[07-luanti-warmup/02-attack-defense\|02 攻防紀錄：伺服器被打了 47 次，從手動救到自動恢復]] |
| [[08-database/index\|8. 資料庫課：PostgreSQL 與 Amazon RDS]] | [[08-database/01-setup-transaction-permission\|01 開一座資料庫：交易與權限]]（1-1～3-2）<br>[[08-database/02-index-and-benchmark\|02 用索引加快查詢]]（4-1、4-2）<br>[[08-database/03-backup-and-restore\|03 用備份救回資料表]]（5-1、5-2）<br>[[08-database/04-locks-slow-queries-alerts\|04 找出誰卡住資料庫，自動告警]]（6-1～7-1）<br>[[08-database/05-rds-private-database\|05 把資料庫搬上 AWS]]（RDS 1-1～3-2）<br>[[08-database/06-rds-insights-index-lock\|06 找出慢查詢和鎖]]（RDS 4-1、4-2）<br>[[08-database/07-rds-restore-switch\|07 回到刪除前一刻]]（RDS 5-1、5-2）<br>[[08-database/08-rds-metrics-replica-cleanup\|08 監控指標、唯讀複本、清理]]（RDS 6-1～8-1） |

## 里程碑

| 日期 | 完成了什麼 |
|---|---|
| 2026-12-14 | 寫完課程心得（第一章），請 AI 把部落格架起來、發出第一篇（第二章） |
| 2026-12-14 | 加上流水線 test 站：文章少了標題或日期就不會上架 |
| 2026-12-16 | 手打課 1-1、1-2：在自己電腦用 Git 存檔、比對、撤回 |
| 2026-12-16 | 手打課 2-1：練習部落格推上 GitHub |
| 2026-12-16 | 手打課 3-1：練習部落格接上 GitHub Actions，自動上線 |
| 2026-12-16 | 手打課 3-2、4-1：看懂 Actions 紅叉，加上 test 站擋下不合格的文章 |
| 2026-12-16 | 手打課 5-1、5-2：第一次用 branch 和 PR 改文章，演練推錯敏感檔的補救 |
| 2026-12-16 | 手打課 6-1：當組長開小組名錄倉庫，加組員當協作者，用自己的 branch 發 PR |
| 2026-12-16 | 手打課 6-2：三個人的 PR 互相審查、解掉合併衝突，全部合回 main，手打課完成 |
| 2026-12-17 | 容器課 1-1～4-2：把部落格做成自己的映像檔，從 958MB 瘦身到 105MB，推上映像倉庫，再用 compose 邊寫邊預覽 |
| 2026-12-18 | 容器課單元五：從零寫出網站服務的 Dockerfile，加上自動健康檢查，學會容器之間用服務名字互找 |
| 2026-12-18 | 監控課 1-1～3-2：替網站接上 exporter 和 Prometheus，用 rate 看出每秒請求數，寫出網站掛掉、流量暴增兩條告警 |
| 2026-12-21 | AWS 上雲單元 1：替新事業部開 course-site 專案，設好每月 5 美元的預算提醒 |
| 2026-12-21 | 考前暖身賽：當第四組 R2 主機工程師，把 Luanti 遊戲伺服器架上 EC2，演練停機重開自動恢復 |
| 2026-12-24 | 暖身賽比賽日：兩波共 47 次授權攻擊，中途把主機改成自動恢復，停機恢復時間從 3 分 22 秒縮短到平均 38 秒 |
| 2026-12-24 | CloudFormation：用一份範本建出 S3、VPC、角色和主機共 13 個資源，練習變更集和漂移偵測，最後 49 秒整套刪掉 |
| 2026-12-28 | 上線前資安檢查：用 Trivy 掃映像檔、專案和 Dockerfile，把 66 個系統漏洞修到 0，留下三份報告 |
| 2026-12-28 | 資料庫課：自己管一座 PostgreSQL，用索引把查詢從 381 毫秒降到 0.16 毫秒，刪掉百萬筆資料表再用備份救回來，停機約 35 秒內告警 |
| 2026-12-30 | 資料庫課 RDS：把 100 萬筆評論搬上 AWS，加索引讓每秒處理量從 0.87 次變 6,549 次，還原誤刪的資料表再換回原位址只中斷 61 秒，最後全部關掉 |
| 2026-12-30 | AWS CI/CD：用 CodeCommit、CodeBuild、CodePipeline 和 Amplify 重做一次自動上線，推送後不到 2 分鐘更新，沒寫日期的文章會被擋下 |

## 接下來

- 回到課程主線，繼續寫第三章之後的心得
