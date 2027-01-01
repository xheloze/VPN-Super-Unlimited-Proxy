# new-api 对接指南

把 VPN-Super-Unlimited-Proxy 解出的节点接进 [new-api](https://github.com/Calcium-Ion/new-api) 的手册。

> 本文结构对齐 `lza6/MultiVPN-APK-ProxyPool` 的 `docs/NEWAPI_INTEGRATION.md`，  
> 机制部分经 new-api 源码核对。标注「已验证」为实际跑通，「待验证」需自测。

---

## 0. 一句话结论

new-api 只认 `socks5://` / `socks5h://` / `http://` / `https://` 四种代理 URL。  
本仓库的节点是 vmess/ss/vless 原始凭证，**必须先在本地转成 socks5 监听**再喂给 new-api。

与 MultiVPN 仓库不同，本项目实测（2026-10-28）的结论是：

- TCP 层：1250 个 supx 端点 1195 存活（95.6%）
- 协议层：VMess / SS / VLess 全矩阵实测 **全部 REF**，裸 TLS ClientHello 被 RST
- 结论：**协议面被防护（疑 uTLS/方向过滤），纯客户端复现当前打不通，不要指望直接出代理**

因此本指南分两节：A) 理论上怎么接；B) 实测为什么不通、差哪一步。

---

## 1. 节点 → 本地 socks5（理论路线）

### 1.1 从全量数据取节点  


























python tools/decrypt_supx.py US false  
\# → sl_US_false.json（servers + vip_servers）

节点字段：`host` / `password` / `services[]`，每个 service 有独立 `inbound_ip` 和 `ports`。

### 1.2 supx 模板 → sing-box/xray 出站

`templates` 里直接带 xray 出站模板（`{{host}}`/`{{port}}` 占位符）：

| service        | 端口          | 协议             | 关键参数                                               |
| -------------- | ----------- | -------------- | -------------------------------------------------- |
| supx_v1/v3/v21 | 1270        | vmess+TLS      | uuid `5c040f1d-...-e4950e433735`，SNI `xmfhlpy.com` |
| supx_v10/v20   | 19999       | ss aes-256-gcm | pw `ZRpgaBeG...iwN4=`                              |
| supx_v5/v7     | —           | vless+vision   | uuid `652c1a22-...-5ca99da3`                       |
| supx_v22/v23   | 11371/52014 | 模板未下发          | 待动态抓包                                              |

渲染模板 → 生成 sing-box outbound（`lza6/MultiVPN-APK-ProxyPool` 的 `tools/vless_to_singbox.py`  
可直接复用其转换骨架），本地入站按 `socks5://127.0.0.1:<port>` 逐节点开。

### 1.3 喂给 new-api

```bash
TRYINGOPEN_PROXY_FILE=/data/proxies_supx.txt
```

`proxies_supx.txt` 每行一个 `socks5://127.0.0.1:<port>`（不支持行尾注释，  
协议白名单只有 http/https/socks5/socks5h，一个文件一张来源卡片）。

---

## 2. 实测结论（为什么当前不通）

1. xray 26.10.21 渲染 supx_v1/v20/v5 全矩阵 → 全部 REF（连接被拒/复位）
2. 裸 TLS ClientHello（无 uTLS 指纹）→ 直接 RST
3. 82.110.60.x 段之外多数主机 TCP 全超时（测活并发一次完成，需二轮复测）

**差的一步**：真机/模拟器 Frida hook `libgojni` 的 clash 出站构造  
（`NewV2rayObfs` / `ShadowSocksOption`），拿到 v22/v23 的真实参数  
（若 v22 = vmess+uTLS，用 xray `fingerprint:chrome` 复测）。

拿到之后再走 §1.2 的转换链，接入方式与 MultiVPN 仓库完全一致。

---

## 3. 数据刷新

上游 API 每小时滚动 `generation_ts`，重跑 `tools/decrypt_supx.py` 即可；  
备份源 `raw.githubusercontent.com/SuperUnlimited/data-backup/v1/sl/{md5}` 共 4500 个  
文件全公开，可作为离线兜底。
