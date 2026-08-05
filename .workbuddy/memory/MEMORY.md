# MEMORY.md（长期记忆）

## 环境网络出口（加密货币数据相关，2026-07-28 实测）
- ❌ `api.binance.com`（主站）：`exchangeInfo` 等重接口超时，不稳定
- ❌ `api.coingecko.com`：连接超时（此环境被墙）
- ✅ `data-api.binance.vision`：Binance 官方公开行情镜像，地域不限，klines/exchangeInfo 均可用 → **拉加密历史 K 线首选**
- ✅ `www.okx.com`：OKX 公开接口可达，可作备选数据源
- 结论：在本环境拉加密货币历史数据，优先用 `data-api.binance.vision` 直连 `/api/v3/klines`，绕过 CCXT（其 `hostname` 配置未生效）。

## 用户：加密货币交易与 R 值分析
- 用户做加密货币/虚拟币交易，关注 ONDO、PEPE 等标的。
- 习惯基于交易交割单做 R 值分析（R = 月均亏损；结果 R = 盈亏 / R）。
- 处理表格坚持"保留原始数据、新增列而非清洗/覆盖源数据"。
- 偏好可直接下载/落地到 Excel 的数据（CSV），用于与交割单对齐。

## A股历史 K 线数据源（2026-07-28 实测）
- **东方财富 `push2his.eastmoney.com/api/qt/stock/kline/get`**：免 token，唯一能拿**指数日线全历史**（上证 1990-12-19 起，8691 根，用 `beg=0`）。必须带 `Referer: https://quote.eastmoney.com/` + 完整 UA，否则频繁请求 `RemoteDisconnected` 限流（重试可恢复）。**分钟线硬限制（指数/ETF 均如此）**：只返回最近固定根数（60min=128、15min=508、5min=1524），显式指定历史区间 `beg/end` 一律返回 0 根 → **指数/ETF 的历史分钟线无法往前拉**，只能拿最近一段。
- **新浪 `money.finance.sina.com.cn/.../CN_MarketData.getKLineData`**：当前**指数分钟线最长免费源**，`scale=5/15/60` + `datalen=8000`。实测：60min 封顶 ~3823 根（2022-08 起）、15min ~5014 根（2025-04 起）、5min 封顶 5038 根（2026-02 起）；4h 由 60min 每 4 根聚合。接口不支持指定起始日期，`datalen` 再大也只返回封顶条数 → **指数 1h/4h 免费源最长即新浪 2022-08**。
- **腾讯 `proxy.finance.qq.com` / `web.ifzq.gtimg.cn`**：本环境访问返回 `{"code":11,"msg":"No dispatch info found"}`（后端路由不可达），不可用。
- **免费源对指数分钟线的共同硬限制**：无 1990 起全量分钟线。要指数 1h/4h 更长历史（如到 2015/2005），必须走**付费/积分源**：Tushare Pro（`index_min`，需积分）、聚宽 JQData、RiceQuant、Wind，或读本地通达信/同花顺分钟线文件。
- **同花顺本地数据实测（v9.60，2026-07-28）**：装到 `F:\TT\同花顺`，本地数据在 `F:\TT\同花顺\history\shase\{day,extra}\1A0001.*`。**关键发现**：① 默认只缓存**日线**（`1A0001.day` 38.9KB），**没有 `min` 目录 → 分钟线根本没下载**，需软件内手动触发"盘后数据下载"才生成；② `1A0001.day` 是**新版加密格式**（头部非 32 字节明文，传统 OHLC 按 32B 解析为乱码），`extra\1A0001.ext` 头部为 `hd1.0` 私有格式 → **直接二进制解析成本高、易错**，不如让同花顺「数据导出」成 CSV 或走 Tushare。用户最终选择放弃同花顺，沿用现有新浪数据。
- **查看器方案**：自绘 Canvas K 线查看器（index.html + sh000001_data.js），零外部依赖离线可用，支持周期切换/滚轮缩放/拖拽/十字光标。需经 `python -m http.server` 提供（file:// 下外链 js 受限），data.js 由脚本 `fetch_sina.py` 生成。
- 已交付上证指数全周期 CSV：sh000001_{1d,1h,4h,15min,5min}.csv（utf-8-sig）。
- 关键经验：东方财富对指数/ETF 分钟线只返回最近固定根数（`beg/end` 历史区间返回 0），无法往前；腾讯接口本环境 `No dispatch info` 不可达；指数 1h/4h 免费最长即新浪 60min（2022-08 起）。日线用东财 `beg=0` 全历史。

## 推 GitHub（2026-08-03 实测，网络状态已变）
- 本环境到 github.com 的连通性**间歇性**：早期直连被墙（`git fetch/push` 报 `Empty reply from server`/`Could not connect to github.com port 443`），但 2026-08-03 实测直连 git 端点已返回 HTTP 200（墙已开/网络恢复），可直接 `git push`。
- 本地翻墙代理 `http://127.0.0.1:1082`（用户本机 Clash/V2Ray 类，同款用于 Binance）：**不总在线**；代理开着时 `curl -x http://127.0.0.1:1082 https://github.com` 返回 200。
- 操作建议：先直连 push；若报 `Failed to connect to github.com port 443` 且代理开着，再 `git config http.proxy http://127.0.0.1:1082` + `https.proxy` 走代理；代理关着就先开代理。`deploy/btc-single-web`（btc-timeslicer 站点）仓库的代理配置已因直连可用而 unset，目前直连推送。
- git 自带路径 `C:\Users\Administrator\AppData\Local\GitHubDesktop\app-3.6.3\resources\app\git\cmd\git.exe`。
