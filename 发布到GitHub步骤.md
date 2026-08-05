# 发布到 GitHub 步骤（K 线时光机）

已为你准备好两个**可直接发布**的仓库文件夹（含 README / .gitignore / LICENSE）：

- 代码仓库：`deploy/k线时光机/`（约 17MB，含可双击即用的精简版）
- 数据仓库：`deploy/k线时光机-data/`（约 200MB，行情原始数据）

下面用 **GitHub Desktop**（Mac / Windows 通用，自带 git，不用装命令行）发布。

## 一、准备工作
1. 下载安装 GitHub Desktop：https://desktop.github.com/
2. 用你的 GitHub 账号登录。
3. 把这两个文件夹弄到你要发布的电脑上：
   - 如果就在本机发布：直接用 `deploy/k线时光机` 和 `deploy/k线时光机-data` 路径。
   - 如果在 Mac 上发布：把两个文件夹（或对应的 zip）拷到 Mac（U 盘 / 网盘 / 局域网都行）。
     - 已为你打好包：`k线时光机.zip`（代码，约 17MB）、`k线时光机-data.zip`（数据，约 186MB），都在工作目录根下。

## 二、发布「k线时光机」（代码仓库）
1. 打开 GitHub Desktop → 菜单 `File` → `Add Local Repository…`
2. 选择 `k线时光机` 文件夹 → 若提示“这不是 git 仓库”，点 `Create a Repository` 确认。
3. 左上角 `Publish repository`：
   - Name 填 `k线时光机`
   - **取消** `Keep this code private` 的勾选（即公开 Public）
   - **取消** `Initialize this repository with a README`（我们已有）
   - 点 `Publish`
4. 稍等片刻即发布成功，网页上就能看到。

## 三、发布「k线时光机-data」（数据仓库）
同上，选择 `k线时光机-data` 文件夹，Name 填 `k线时光机-data`，同样设为 Public 发布。

## 四、把两个仓库关联起来（可选但推荐）
在 `k线时光机` 的 README 里，把 `k线时光机-data` 链接改成你的真实地址：
`https://github.com/<你的用户名>/k线时光机-data`
（直接编辑本仓库里的 README.md 后重新 commit 即可）

## ⚠️ 重要注意事项
1. **完整版 data.js（约 203MB）不要提交**：已写进 .gitignore，GitHub 单文件上限 100MB，超限会发布失败。
2. **公开仓库别放隐私**：你的个人交割单（`contract_data/`，约 161MB）**没有**放进任何仓库；若以后要放交易记录，请建私有仓库。
3. **日常使用**：双击 `k线时光机_精简.html` 即可，Mac/Win 通用，无需服务器。
4. **要完整 5m/15m 历史**：把 `k线时光机-data` 的 `fut_data/` 和三个 `*_data.js` 复制到 `k线时光机` 根目录，运行 `python build_portable.py` 生成 `data.js` + `k线时光机.html`。

## 五、本地运行（发布后别人怎么用）
- 最简：进 `k线时光机` 仓库，下载 `k线时光机_精简.html` + `data_slim.js` 两个文件放同目录，双击 html。
- 完整：按上面第四步生成 data.js 后用 `k线时光机.html`；或 `python -m http.server` 跑 `index.html`。
