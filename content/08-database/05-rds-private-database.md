---
title: 05 把資料庫搬上 AWS：外面連不進來，帳號只給需要的權限
date: 2026-12-30
tags:
  - rds
  - aws
  - 資料庫
draft: false
---

> 對應單元：Amazon RDS 1-1～3-2

前四篇自己用 docker compose 管一座 PostgreSQL。這次把同樣的評論資料搬到 Amazon RDS：備份、更新和硬體交給 AWS，但誰連得進來、誰能改什麼，還是要自己決定。

![[rds-5-00-architecture.png]]

## 一、網路和主機用範本建

網路、兩個私有子網路和一台應用主機都寫在 [[06-aws/11-cloudformation|CloudFormation]] 範本裡，上傳後一次建好。範本會建立 IAM 角色，所以送出前要勾選同意。

主機不開 22 埠，也沒有金鑰檔，從 SSM Session Manager 連進去。

## 二、資料庫放在外面找不到的地方

| 設定 | 選什麼 | 為什麼 |
|---|---|---|
| 子網路群組 | 兩個私有子網路 | 沒有路由通到網際網路 |
| 公開存取 | 否 | 端點只會解析到內部 IP |
| 安全群組 | 5432 的來源是「應用主機的安全群組」 | 主機換 IP 也不用改規則 |
| 儲存自動擴展 | 關閉 | 練習用，避免空間自己變大；RDS 磁碟加大後不能縮回來 |

![[rds-5-01-sg-source.jpg]]

建立花了約 9 分鐘。從主機查端點，得到的是內部 IP，`pg_isready` 也有回應：

![[rds-5-02-host-ready.jpg]]

我原本還想用 CloudShell 從外面連一次，證明真的連不到，但帳戶還在驗證中，CloudShell 開不起來，所以這項沒有實測。

## 三、密碼不寫在檔案裡

建立資料庫時選「在 AWS Secrets Manager 中管理」，主密碼由 AWS 產生，每 7 天換一次。連線設定檔裡只有機密的位置，載入時才用主機的角色去拿：

```bash
export PGPASSWORD=$(aws secretsmanager get-secret-value \
  --secret-id "$SECRET" --query SecretString --output text \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["password"])')
```

接著用 `pg_restore` 把 100 萬筆評論搬進來，花 7.6 秒。搬完一定要核對筆數和最大 id，兩個都是 1,000,000 才算數。

## 四、網站帳號只能查、寫、改

替網站開一個帳號 `cxcxc_app`，只給三種權限：

```sql
GRANT SELECT, INSERT, UPDATE ON reviews TO cxcxc_app;
```

| 動作 | 給權限前 | 給權限後 |
|---|---|---|
| 新增評論 | permission denied | 成功 |
| 刪掉整張表 | 沒有測 | must be owner of table reviews |

![[rds-5-03-grant.jpg]]

## 五、連密碼都不用：用 IAM 登入

打開 IAM 資料庫驗證後，主機可以用自己的角色換一張 15 分鐘的短效憑證，拿它當密碼。沒有固定密碼，就沒有密碼可以外流。

```bash
TOKEN=$(aws rds generate-db-auth-token --hostname "$PGHOST" \
  --port 5432 --username cxcxc_app_iam)
PGPASSWORD="$TOKEN" psql -U cxcxc_app_iam -c "SELECT count(*) FROM reviews;"
```

兩邊都要同意才會通：資料庫裡的帳號要有 `rds_iam`，IAM 政策也要允許 `rds-db:connect`。政策裡寫的是資料庫的**資源 ID**，不是名稱，[[08-database/07-rds-restore-switch|之後還原資料庫]]時會踩到這件事。

![[rds-5-04-iam-login.jpg]]

代價是記憶體。1 GB 的小規格，打開後可用記憶體從 150 MB 以上降到約 98 MB，交換空間從不到 1 MB 升到約 109 MB：

![[rds-5-05-memory.jpg]]

## 我學到的

- 安全群組的來源可以寫另一個安全群組，比寫 IP 好維護。
- 「主機可以拿到密碼」和「密碼寫在主機上」是兩件事。
- 權限給得少，出事時損失就小。網站只會隱藏評論，就不用給刪除的權限。

上一篇：[[08-database/04-locks-slow-queries-alerts|04 找出誰卡住資料庫]]　下一篇：[[08-database/06-rds-insights-index-lock|06 用 Database Insights 找出慢查詢和鎖]]
