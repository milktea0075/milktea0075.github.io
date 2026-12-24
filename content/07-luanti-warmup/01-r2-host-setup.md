---
title: 01 R2 主機工程師：開一台會自己上線的遊戲伺服器
date: 2026-12-21
tags:
  - aws
  - ec2
  - 維運
draft: false
---

> 暖身賽任務 T02～T05（另外順手完成 T01 開服）

我的角色是主機工程師：把遊戲伺服器開起來，並保證它**被關機後不用人登入就能自己回來、IP 不變、存檔在加密硬碟上**。比賽時如果有人把主機關掉（事故 E1）或灌爆記憶體（事故 E2），也是我負責救。

這篇記錄我從零開始做的每一步，以及為什麼這樣做。

## 先搞懂：AWS 和 GitHub 各管什麼

| | 負責什麼 | 比喻 |
| --- | --- | --- |
| AWS 專案 `luanti-g4` | 真正的伺服器、硬碟、IP、防火牆、備份、監控 | 機房 |
| GitHub repo | 開機腳本、設定、事故應變手冊 | 公司的文件櫃 |
| GitHub Project | T01～T25 每張任務卡誰負責、做到哪 | 白板 |

機房壞了，可以照文件櫃裡的腳本重建；白板讓 6 個人不會互相踩到。

## 1. 開組用的 AWS 專案、邀請組員

在 AWS 設定 → 專案 → 建立專案 `luanti-g4`（雪梨區）。專案就是一本獨立帳本，組員的資源和費用都算在這裡，不會混到我自己的練習專案。

![[luanti-01-aws-project.jpg]]

接著團隊 → 邀請新的團隊成員，一次填 5 個信箱、專案選 `luanti-g4`。邀請 14 天內有效，對方點信中連結才會變成成員。

![[luanti-01-aws-invites.jpg]]

GitHub 這邊開私人 repo，到 Settings → Collaborators 用信箱邀請組員；任務看板用 GitHub Project，建立時選「從 repo 匯入 issue」，我先把任務表的 T01～T25 各開成一張 issue（貼上角色標籤 R1～R7），看板就自動有 25 張卡。

![[luanti-11-github-project.jpg]]

## 2. 主機用的 IAM 角色（為了不開 SSH）

任務表要求「不開 SSH，改用 Session Manager」。Session Manager 是透過 AWS 自己的通道連進主機，不需要金鑰、也不用開 22 埠，但前提是主機要有權限跟 Systems Manager 說話。

IAM → 角色 → 建立角色，信任對象選 EC2，掛兩個 AWS 受管政策：

- `AmazonSSMManagedInstanceCore`：讓 Session Manager、Run Command 能用
- `CloudWatchAgentServerPolicy`：之後監控工程師裝 CloudWatch agent 會用到

角色名稱 `luanti-ec2-role`。備份工程師之後會在同一個角色加上「只能寫備份桶」的權限，這樣主機上永遠不用放金鑰。

![[luanti-02-iam-role.jpg]]

## 3. 開 EC2

EC2 → 啟動執行個體，一個畫面一個畫面填：

**名稱和標籤（T05）**：`Name=luanti-g4-server`，再加 `Project=luanti-warmup`，資源類型同時勾「執行個體」「磁碟區」「網路介面」，這樣硬碟也會帶標籤。之後主控台用這個標籤一篩，全組的東西都出來。

![[luanti-03-tags.jpg]]

**AMI 與機型**：Amazon Linux 2023（內建 SSM agent），t3.small（2 vCPU、2 GiB 記憶體，全班一起進來比較不會卡）。

**金鑰對**：選「在沒有金鑰對的情況下繼續」。因為管理一律走 Session Manager，主機上不需要也不應該有 SSH 金鑰。

**網路與防火牆**：用預設 VPC、自動指派公有 IP；建立新的安全群組 `luanti-g4-sg`，把預設的 SSH 規則改成「自訂 UDP、30000、來源 0.0.0.0/0」。Luanti 用 UDP 30000，全班從哪裡連都要能進來，所以來源是任何地方；除此之外什麼都不開。

![[luanti-04-sg-udp30000.jpg]]

**儲存（T03）**：切到進階，根磁碟改成 20 GiB、**gp3**、**已加密**（用 AWS 預設的 aws/ebs 金鑰）。世界存檔就放在這顆硬碟上，加密是為了「公司資產」就算硬碟被拿走也讀不出來。

![[luanti-05-ebs-gp3-encrypted.jpg]]

**進階詳細資訊**：IAM 執行個體設定檔選剛剛的 `luanti-ec2-role`；最下面的「使用者資料」貼上開機腳本（下一節）。

![[luanti-06-user-data.jpg]]

## 4. 開機自動上線（T04）

使用者資料（user data）是 EC2 **第一次開機**時會自動執行的腳本。我讓它做這幾件事：

```bash
dnf install -y docker git
systemctl enable --now docker          # 每次開機 Docker 自己起來
git clone --depth 1 https://github.com/luanti-org/minetest_game.git /opt/luanti/games/minetest_game
# 寫 minetest.conf：port 30000、最多 40 人、創造模式
chown -R 30000:30000 /opt/luanti/data  # 容器用 UID 30000 跑，存檔目錄要給它
docker run -d --name luanti --restart unless-stopped \
  -p 30000:30000/udp \
  -v /opt/luanti/config:/etc/minetest:ro \
  -v /opt/luanti/data:/var/lib/minetest \
  -v /opt/luanti/games:/var/lib/minetest/.minetest/games:ro \
  ghcr.io/luanti-org/luanti:latest \
  --config /etc/minetest/minetest.conf --gameid minetest_game --worldname world
```

重點是兩層保險：

1. user data 只跑一次，但 `systemctl enable docker` 讓 Docker 每次開機都會啟動。
2. 容器設 `--restart unless-stopped`，Docker 一起來就把遊戲拉起來。

所以之後不管誰把主機關掉，重新開機就會自己恢復，不用任何人登入。存檔掛在 `/opt/luanti/data`，在 EBS 上，停機不會不見（停機和終止不一樣，終止才會把硬碟刪掉）。

遊戲本體用 Luanti 官方發佈在 GitHub Container Registry 的映像，遊戲內容是同一個組織的 minetest_game，完全沒改程式（紅線之一）。

## 5. 固定 IP（T02）

一般 EC2 的公有 IP 停機再開機就會換一個，玩家收藏的位址就失效了。EC2 → 彈性 IP 位址 → 配置（也掛上 `Project` 標籤）→ 與執行個體建立關聯，選 `luanti-g4-server`。

![[luanti-07-eip-associated.jpg]]

小提醒：彈性 IP **有綁在執行中的機器上**才不另外收費，沒綁或機器關著會按時計費，下課記得處理。

## 6. 驗收：用 Session Manager 進去看

Systems Manager → Session Manager → 選主機 → 開始工作階段，瀏覽器裡就出現終端機，全程沒有 SSH、沒有金鑰。

```bash
sudo docker ps
sudo docker logs --tail 15 luanti
```

看到容器 `Up`，log 寫著 Luanti 5.18.1、`listening on [::]:30000`，伺服器就開好了。

![[luanti-08-docker-running.jpg]]

## 7. 演練事故 E1：主機被關機

比賽時攻擊手會用事故角色把我們的主機停掉，所以我先自己演練一次：

1. 執行個體狀態 → 停止執行個體，等到「已停止」。

   ![[luanti-09-e1-stopped.jpg]]

2. 執行個體狀態 → 啟動執行個體。
3. 約 2 分鐘後用 Session Manager 進去：`uptime` 顯示剛開機 2 分鐘，容器已經 `Up 2 minutes`，從 metadata 查到的公有 IP 還是同一個彈性 IP。

![[luanti-10-e1-recovered.jpg]]

**結論**：從按下開機到玩家能連，大約 2 分鐘，而且不用登入、不用改任何設定、IP 不變。T02、T04 的驗收方式就是這個演練。

## 這次學到的

- **不開 SSH 也能管主機**：IAM 角色＋Session Manager，比開 22 埠加金鑰安全，也不用煩惱金鑰外流。
- **自動恢復靠兩層**：開機啟動服務（systemd）＋容器重啟政策（Docker），缺一層都會失敗。
- **固定 IP 要另外申請**：預設的公有 IP 每次開機都會變。
- **標籤一開始就貼**：之後查成本、查資源、限制事故角色只能動帶標籤的東西，全靠它。
- **多人協作先分清楚「機房」和「白板」**：AWS 放資源，GitHub 放腳本和任務，事故應變手冊寫在 repo 裡，老師驗收時直接翻給他看。

比賽當天實際被攻擊的經過：[[07-luanti-warmup/02-attack-defense|02 攻防紀錄：伺服器被打了 47 次，從手動救到自動恢復]]
