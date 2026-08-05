# K线时光机 / BTC 时光机 — 项目交接文档（给 opencode）

> 这是给接手继续开发的 AI 编码工具（opencode）看的。所有路径基于：
> `c:\Users\Administrator\WorkBuddy\20260728022756\`
> 命令行里的 git / node / python 用下方「运行时」给的绝对路径。

---

## 1. 项目是什么

一个**离线的加密货币 K 线复盘 / 交易规划工具**，纯前端单页（Canvas 自绘，无框架、无构建步骤）。

核心能力（已上线）：
- BTC 永续合约 K 线，4 个周期：1d / 4h / 1h / 15m（15m 全量约 24.1 万根）。
- **对数（log）Y 轴** 切换；**EMA20（橙 #ffb454）/ EMA120（绿 #34d399）** 叠加。
- 键盘方向键逐根步进、鼠标滚轮缩放、拖拽平移。
- 画线：延长趋势线、测量线。
- **交易规划**（多/空单）：入场/止盈/止损三条线 + R 值 / 盈亏比 / 平衡胜率 / USDT 盈亏计算。
  - 入场价**铆钉入场 K 线收盘价**（拖动矩形整体移动时只移动入场 K 线，垂直拖动平移 TP/SL）。
- 交割单（Excel）导入，标注开平仓。
- 浏览器 localStorage 记忆：偏好、画线、浏览位置（按 `标的|周期` 分开记）、交割单。

线上地址（GitHub Pages，自动部署）：
`https://sdlyingyong.github.io/btc-timeslicer/`

---

## 2. 文件地图（重点：哪个改、哪个生成）

| 文件 | 角色 | 你该动吗 |
|---|---|---|
| `多品种时光机/index.html` | **唯一源码**：全部 viewer 逻辑（样式/交互/对数/EMA/画线/键盘/滚轮/交易规划）。78 KB，1624 行。多标的模板，数据走 `<script src="data/...">`。 | ✅ **改这里** |
| `多品种时光机/xlsx.full.min.js` | SheetJS，离线导入 Excel 用（被 gen 脚本内联进单文件）。 | 否 |
| `gen_btc_single.py` | 读模板 → 内联 BTC 数据 + SheetJS → 砍成 BTC-only → 输出 `BTC_时光机_单文件.html`。 | 若要加标的/改聚合再看 |
| `BTC_时光机_单文件.html` | **构建产物**（31.3 MB），双击可离线用。**不要手改**，由 gen 生成。 | 否（重新生成） |
| `deploy/btc-single-web/index.html` | **发布源** = `BTC_时光机_单文件.html` 的副本，是 GitHub Pages 仓库的工作树。 | 否（复制进去） |
| `deploy/btc-single-web/.git/` | 独立的 git 仓库（分支 `main`），remote = `github.com/sdlyingyong/btc-timeslicer.git`。⚠️ `.git/config` 里 remote origin 带一个 GitHub PAT token，**勿外泄、勿提交到别处**。 | 提交/推送在此目录 |
| `push_update.py` | 一键 commit+push 脚本：从 Windows 凭据管理器读 token，重试推送。 | 推送时用 |
| `data/fut_data/btc_15m_XXXX.json` | BTC 永续 15m 原始分块（13 个文件），9 字段。其余周期由 gen 脚本从这聚合。 | 数据更新时 |
| `data/btc_data.js` / `data/btc_trades.js` | **私人数据**（交割单/私有行情），**绝不可进公开仓库**。单文件只内联 OHLC，不含这些。 | ❌ 勿发布 |
| `数据/fut_data/eth_15m_*.json` 等 | ETH 等多标的历史数据（模板多标的版用）。 | 扩标的时 |

**工作区根目录不是 git 仓库**，只有 `deploy/btc-single-web/` 是。改完源码后要手动 copy + 用 push 脚本推。

---

## 3. 改动 → 发布 的标准流程（每次都这样）

```bash
# 1) 改源码
#    编辑 多品种时光机/index.html

# 2) 语法自检（node 绝对路径）
C:/Users/Administrator/.workbuddy/binaries/node/versions/22.22.2/node.exe -e '
const fs=require("fs");
const html=fs.readFileSync("多品种时光机/index.html","utf8");
const js=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]).join("\n;\n");
try{ new Function(js); console.log("SYNTAX_OK"); }catch(e){ console.error("ERR:",e.message); process.exit(1);} '

# 3) 重新生成单文件（python 绝对路径）
C:/Users/Administrator/.workbuddy/binaries/python/versions/3.13.12/python.exe gen_btc_single.py

# 4) 复制进发布目录
cp "BTC_时光机_单文件.html" deploy/btc-single-web/index.html

# 5) 提交并推送（若直连 GitHub 被墙，见第 4 节开代理）
C:/Users/Administrator/.workbuddy/binaries/python/versions/3.13.12/python.exe push_update.py
```

注意：`push_update.py` 里 commit message 是写死的旧文案，改之前先 `Edit` 它的第 38 行换成本次改动描述（否则 GitHub 历史会误导）。

---

## 4. 发布 / Git 注意事项（网络坑）

- **git 二进制**：`C:\Users\Administrator\AppData\Local\GitHubDesktop\app-3.6.3\resources\app\git\cmd\git.exe`
- **GitHub 直连间歇性被墙**（报 `Failed to connect to github.com port 443` / `Empty reply`）。
  - 先直连 push；失败且本机翻墙代理开着时，走代理：
    ```bash
    GIT="C:/Users/Administrator/AppData/Local/GitHubDesktop/app-3.6.3/resources/app/git/cmd/git.exe"
    "$GIT" -C deploy/btc-single-web config http.proxy http://127.0.0.1:1082
    "$GIT" -C deploy/btc-single-web config https.proxy http://127.0.0.1:1082
    ```
  - 代理 `127.0.0.1:1082` 是用户本机 Clash/V2Ray，**不总在线**，没开就先开。
  - `push_update.py` 本身**不会**自动设代理；它靠 `git` 已配置的 proxy 或直连。代理可用时先手动 `git config` 设好再跑脚本。
- 推送即触发 GitHub Pages 重建，线上约 1–2 分钟生效。
- `push_update.py` 从 **Windows 凭据管理器** 读 token（target 名 `GitHub - https://api.github.com/sdlyingyong`）。换机器/无此凭据时需自备 PAT，并改脚本里 remote 拼接。

---

## 5. 源码架构速查（`多品种时光机/index.html`）

> 行号基于当前 1624 行版本，后续改动会漂移，按需 grep。

- **数据模型**：一根 K 线 = 9 字段数组
  `[ "YYYY-MM-DD HH:MM:SS", O, H, L, C, volume, quoteVolume, 0.0, "" ]`
  时间字符串直接用于显示与对齐。
- **标的定义**：`const SYMBOLS`（~L247），每个标的 `{ data, map:{1d,4h,1h,15m} }`。
- **视口状态**：`viewStart`（浮点，起始索引）、`viewCount`（可见根数）；`PAD_L/R/T/B`（L247 附近）；`logScale`（L303）；`keepCursorTime`（L289，切周期保留光标时间）。
- **坐标转换**：`dataXToScreenX(dx)`（L1064）等；缩放/平移用 `SCALE.xW`。
- **EMA**：`computeEMA(period, upto)`（L701）全局连续序列；`drawEMA(period,color,checked)`（L973）。EMA20 橙 `#ffb454`，EMA120 绿 `#34d399`（刻意区别于阴线跌绿 `#2fbf71`）。
- **视图调度**：`setView(sym, period)`（L757）——切周期逻辑在 L769+（右侧边缘按切换前日期对齐，不跳最新）。`findIdxByTime(ts)`（L734）边界对齐。
- **主绘制**：`draw()`（L890），高频走 `redrawSoon()`（rAF 合并）。`resolveMarks()`（L455）标注。
- **画线**：`// ---------- 画线逻辑 ----------`（L1061），`drawTrade(ln,isSel)`（L1180），`hitTest(mx,my)`（L1296）。
- **交易规划**：`// ---------- 交易规划 ----------`（L1154）。`initTradePlan()`、`updateTradePanel()`（L1253）、分段多/空 `#tradeDirSeg`（L173/1564）。入场 `entry` = `closeAt(idx)`（入场 K 线收盘）；`idx` 为矩形锚定的 K 线索引（缩放/平移贴着该 K 线）。
- **鼠标事件**：`// ---------- 鼠标事件 ----------`（L1333）；拖拽平移/手柄在 L1280+。
- **事件绑定**：L1550–1590（reset、EMA 开关、log 开关、keepTime、方向分段）。

### localStorage 键（清缓存/调试用）
- `kline_view_prefs_v1`（PREFS_KEY，L305）：log/EMA/keepTime 等偏好。
- `kline_session_v1`（SESSION_KEY，L327）：`linesStore` + `viewStore`，按 `SYM|period` 分开记忆画线与浏览位置。
- `kline_trades_v1`（TRADES_KEY，L375）：导入的交割单。

> 坑：旧的「15m 记忆位置」坏数据可能让线上感觉乱跳。调试时清掉 `kline_session_v1` 或点界面「重置刷新」即可。

---

## 6. 数据源 / 网络（拉历史 K 线时用）

- 加密货币历史 K 线首选 `https://data-api.binance.vision/api/v3/klines`（Binance 公开镜像，本环境可达）；`api.binance.com` 主站超时；`api.coingecko.com` 被墙。
- 走 Binance 时本机代理 `127.0.0.1:1082` 可用（CCXT 的 hostname 配置在本环境不生效，别依赖）。
- A 股数据：东方财富（日线全历史）/ 新浪（分钟线最长免费源）。当前项目 BTC 单文件的数据已内联，**无需联网**即可看。
- OKX 公开接口可达，可作备选。

---

## 7. 视觉约定（别改反）

- **涨 = 红、跌 = 绿**（A 股/国内惯例，crypto 这里也沿用）。
- 阴线跌绿 `#2fbf71`；EMA120 用更亮的祖母绿 `#34d399` 以区分于 K 线实体。
- EMA20 橙 `#ffb454`。

---

## 8. 已上线功能史（commit，最新在顶）

```
b983df9 交易入场铆钉所在K线收盘 + EMA120 改绿色
5c1fb8d 切周期按右侧边缘日期对齐（不跳最新）
5cd1504 切周期锚定右边缘到最新
62d63c0 工具栏 UI 重做（图标按钮/分段多空/可关提示/精修交易面板）
98839b1 交易规划锚定K线索引（缩放贴着K线）
786c3f9 交易矩形可整体拖动
5363528 延长趋势线 + 交易规划（多/空 + R值）
75d798c 去掉顶部状态行
...（更早的性能优化等）
```
本地 = 远程 = `b983df9`，工作树干净。

---

## 9. 待办 / 可选优化（用户曾提过，未要求必做）

- P1：十字光标拆成 overlay 层（减少重绘）。
- P2：极密视图（15m 全量 24 万根）抽稀，进一步提速。
- 切周期时**连同缩放档位也保留**（目前只对齐日期）。
- 把更多标的（ETH/PEPE/…）也做成单文件发布（需改 `gen_btc_single.py` 的 SYMBOLS 聚合逻辑）。

---

## 10. 安全红线（务必遵守）

- **`data/btc_data.js`、`data/btc_trades.js`（私人交割单/私有行情）绝不能进 `deploy/btc-single-web` 公开仓库。**
- 单文件只内联聚合后的 OHLC，本身不含私人数据，可放心发布。
- `deploy/.../.git/config` 含 GitHub PAT，勿复制到别处或截图外发。
