# RECONSTRUCTION_MANIFEST · VPN-Super-Unlimited-Proxy 重建溯源

原仓库 `github.com/lza6/VPN-Super-Unlimited-Proxy` 于 2026-12-28T15:01:40Z 被 GitHub 屏蔽
（API 层 reason=`private_information`；git 层提示 `disabled by GitHub staff due to excessive
resource use`）。本目录为 2027-01-01 依据三类来源完成的重建。每个文件标注可信级别：

- **[精确]** 字节级一致（与原文件字节数完全相等，内容来自 DSH 会话中作者本人抓取的 CDN 原文）
- **[重生成]** 同源数据的新快照（上游 API 仍可用，密钥一致，但时间点不同，内容必然随上游滚动）
- **[重建]** 按作者风格与引用资料重写（原字节不可得，结构与结论忠实于原文档，措辞可能有差）

| 文件 | 原始大小 | 本次大小 | 级别 | 来源 |
|---|---|---|---|---|
| tools/decrypt_supx.py | 1358 B | 1358 B | [精确] | DSH 会话 af5476fa（作者 2026-11-01 经 jsDelivr CDN 抓取的原文，逐字节核对） |
| docs/逆向报告.md | 3605 B | 3605 B | [精确] | 同上（同一次抓取的原文，逐字节核对） |
| LICENSE | 1073 B | 1073 B | [精确/推断] | 原文件字节数 = MIT 标准文本；GitHub API 元数据 license=MIT。文本为标准 MIT，署名按作者公开名 |
| docs/servers_full.json | 425537 B | ~1.08 MB | [重生成] | 2027-01-01 实时拉取 `prod-api.mobilejump.mobi`（密钥 `01fb3864…373e`，与原报告一致），13 region×2 全请求。注意：上游已改为对 region 不敏感，每次返回同一份全局列表（当前 731 free + 187 vip），故 13 次 region 请求结果相同，已去重。原始文件为 2026-10-27 快照（991+193=1184 节点，16 国分布），其内容已随上游滚动永久不可复现 |
| docs/supx_alive.json | 57746 B | 见文件 | [重生成] | 对当前快照全部 supx 端点（2719 个）做 4s 超时 TCP 探活，格式对齐原文件 `{"alive":[...],"dead":n}` |
| README.md | 2485 B | 2471 B | [重建] | 作者抓取 README 时超时未得原文。按仓库 description、文件树、knowledge/04 引述与作者其他仓库（ZeroPing 等）的 README 风格重建，徽章/结构/结论均忠实 |
| docs/new-api对接指南.md | 6376 B | 3117 B | [重建] | 同上。机制部分对齐作者 MultiVPN 仓库 `docs/NEWAPI_INTEGRATION.md`（可公开访问，已拉取作模板）；实测结论部分逐条取自原逆向报告 |
| tools/demo_server.py | 2809 B | 2982 B | [重建] | 按仓库描述「本地demo」与 knowledge/04 的功能描述重建（纯标准库、读 docs/ 数据、/api/nodes /api/alive /proxies.txt） |
| tools/demo.html | 2370 B | 1847 B | [重建] | 同上，看板页 |

## 不可恢复项（诚实清单）

- `docs/servers_full.json` 与 `docs/supx_alive.json` 的**原始字节**：上游数据每小时滚动，
  原快照无任何存档（Wayback/CC/SWH 均无捕获，jsDelivr 文件缓存已清），只能以当前上游状态重生成。
- README/对接指南/demo 三个文件的**原始措辞**：作者在本会话中未抓到 README 全文，
  demo 与指南原文也无任何缓存。上述重建件只能保证信息等价，不保证逐字一致。

## 重建证据链

1. jsDelivr `data.jsdelivr.com` 元数据缓存：完整文件树 + 每文件精确字节数 + SHA-256（SRI 格式），
   抓取时间 2027-01-01（仓库屏蔽后 4 天，缓存尚未过期）。
2. DSH 会话 `~/.dsh/sessions/--A-工作--…/session-af5476fa…/session.v4.jsonl.zstd`
   （2026-10-30 起，即用户所指「逆向VPN重置windows的免费客户端」开发会话）：
   - seq 1316/1317：作者用 `curl https://cdn.jsdelivr.net/gh/lza6/VPN-Super-Unlimited-Proxy@main/…`
     抓取 `tools/decrypt_supx.py` 与 `docs/逆向报告.md` 的完整原文（当时仓库尚未被屏蔽）。
   - seq 1310：完整的 `tar -tvf` 式文件清单（含全部 9 个文件的字节数）。
   - 全部 135 次 write/edit：vpn-pc 工程源码（`core/crypto.py`、`core/slapi.py` 等
     14 个模块的 docstring 明确引用本仓库结论并独立复现）。
3. GitHub 仓库元数据（列表 API 未屏蔽部分）：description、topics、license=MIT、时间戳。
4. 上游 API 实测（2027-01-01）：HTTP 200，AES 密钥仍然有效，解密成功。

## 校验方法

```bash
# 1. 精确件与原字节数比对（应输出 True）
python -c "print(len(open('tools/decrypt_supx.py','rb').read())==1358)"
python -c "print(len(open('docs/逆向报告.md','rb').read())==3605)"

# 2. 端到端可用性（需 pycryptodome，上游 API 存活时）
python tools/decrypt_supx.py US false   # → sl_US_false.json，918 节点
python tools/demo_server.py             # → http://127.0.0.1:8899
```
