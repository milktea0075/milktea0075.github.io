---
title: 05 VPC：替網站圍出自己的網路
date: 2026-12-21
tags:
  - aws
  - 網路
draft: false
---

> 對應影片：AWS 上雲實作 單元 5

機器要先有地方放。VPC 就是在雲端圍出一塊自己的網路，我用「VPC 及其他」精靈一次把子網路、路由表、網際網路閘道建好。

## 實作步驟

1. 搜尋 VPC → 「建立 VPC」，選「VPC 及其他」，名稱自動產生填 course-site，IPv4 CIDR `10.0.0.0/16`。

![[aws-5-01-vpcs.jpg]]

2. 可用區域、公有／私有子網路用預設數量即可。**NAT 閘道選「無」**，VPC 端點也選「無」，加上標籤 `Project = course-site` 後建立。

![[aws-5-04-nat-endpoint.jpg]]

3. 建完到「子網路」，選 public1 那個子網路 →「動作」→「編輯子網路設定」，勾選「啟用自動指派公有 IPv4 位址」並儲存。
4. 左邊「安全群組」→「建立安全群組」，名稱 course-site-web，VPC 選剛建的 course-site-vpc。
5. 入站規則加兩條：
   - HTTP（80），來源「任何位置 IPv4」0.0.0.0/0
   - SSH（22），來源選前綴清單 `com.amazonaws.ap-southeast-2.ec2-instance-connect`

![[aws-5-11-sg-ssh.jpg]]

6. 出站規則保持預設（全部允許），按建立。

## 我學到的

- **公有子網路和私有子網路差在哪**：差在路由表有沒有一條路通到網際網路閘道。網站要被外面連到，就放公有子網路，並打開「自動指派公有 IPv4」。
- **NAT 閘道先不要**：它是按小時收費的，這個練習用不到。
- **安全群組是機器的防火牆**：預設全部擋住，只開需要的。這次開了 HTTP 80 給所有人；SSH 22 只開給 AWS 的 EC2 Instance Connect，不對全世界開。
