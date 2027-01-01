# VPN-Super-Unlimited-Proxy

> VPN Super Unlimited Proxy v2.33.0 逆向研究 — AES 密钥还原 / 1199 节点全量解密 / 协议模板分析 / 本地 demo

[![status](https://img.shields.io/badge/status-逆向完成-brightgreen)]() [![nodes](https://img.shields.io/badge/nodes-1199-informational)]() [![license](https://img.shields.io/badge/license-MIT-blue)]()

[逆向报告](docs/逆向报告.md) · [全量节点明文](docs/servers_full.json) · [TCP 测活](docs/supx_alive.json) · [new-api 对接](docs/new-api对接指南.md)

## 一图看懂

```
APK assets ──Base64──AES-128-ECB("EasyVPNIKEV2Open")──▶ OpenVPN/IKEv2 配置（assets 层）
libnative-legacy.so getKeyBytes() ──4×8B 常量 XOR 0xA5──▶ 01fb3864e37eb5d4ada3a50a1f1a373e
     │
     ▼
prod-api.mobilejump.mobi/be-data/v7/server_list
  [1B ivLen][16B IV][AES-256-CBC(zlib(JSON))]
     │
     ├─ servers/vip_servers（host / password / services[]，supx_v20-23 = clash 出站）
     ├─ templates（xray 出站模板：vmess+TLS / ss aes-256-gcm / vless+vision）
     └─ _meta.generation_ts
```

## 仓库结构

```
docs/逆向报告.md            全过程：架构判定 / 密钥还原 / 节点全量 / 压测结论
docs/servers_full.json      全量节点明文（servers + vip_servers + templates + _meta）
docs/supx_alive.json        supx 端点 TCP 测活结果
docs/new-api对接指南.md      把节点接进 new-api 代理池的手册
tools/decrypt_supx.py       一键拉取+解密任意 region/vip 列表
tools/demo_server.py        本地 demo 服务（读取 docs/ 下数据）
tools/demo.html             demo 看板页面
```

## 快速开始

```bash
pip install pycryptodome
python tools/decrypt_supx.py US false      # 拉取并解密 US 免费列表
python tools/demo_server.py                # 起本地 demo 看板
```

## 核心事实

| 层 | 内容 |
|---|---|
| 厂商 | SuperUnlimited / MobileJump（`ee.vpn.super.hotspot.open`） |
| 下发 API | `prod-api.mobilejump.mobi/be-data/v7/server_list`（UA 必须 `okhttp/4.9.3`） |
| 加密 | `[1B ivLen=0x10][16B IV][AES-256-CBC(zlib(JSON))]`，密钥 32B ASCII |
| 备份源 | `raw.githubusercontent.com/SuperUnlimited/data-backup/v1/sl/{md5}`（4500 文件全公开） |

## 免责边界

节点为公司自有 VPS（固定 password / instance_id / inbound_ip 结构）→
**凭证披露 ≠ 授权使用**，本仓库不提供生产代理池，仅作安全研究复现。
