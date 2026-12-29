# US_Stocks_Research_Workbench（本地目录：US_Equity_Lens）

本目录为个人美股深度研究工作区与本地研究工作台，由 ChatGPT 桌面版（Codex）与 Antigravity 协同维护。GitHub 远程仓库名为 `US_Stocks_Research_Workbench`，本机目录名保留 `US_Equity_Lens`。全项目面向读者只交付最新可编辑中文 Word 研究报告（狂狮怒罡版式，全篇统一宋体），正文源文件、数据切片、计算脚本与验收证据保留在对应底稿目录。

## 核心入口

- [研究总目录](研究总目录.md)（全项目已交付 Word 报告总索引）
- [接手入口 START_HERE.md](START_HERE.md)
- [项目交接](项目交接.md) · [共享工作日志](共享工作日志.md)
- [运行说明](运行说明.md) · [目录与归档规范](docs/主题目录与归档规范.md) · [项目约定](AGENTS.md)

## 板块结构

顶层目录按固定公共板块与独立多册专题系列并列组织（按需建目录，不预建空目录）：

- `00_宏观与市场`：跨标的宏观经济、货币政策、利率、流动性、波动率与市场周期单篇研究
- `02_行业与产业链`：跨公司的行业与产业链单篇研究
- `03_个股与ETF专题`：单只个股、单只 ETF 或 ETF 工具机制单篇研究
- `04_研究方法与交易策略`：通用交易系统、仓位管理、回测方法与财报质量辨析单篇研究
- `01_SOXX与QQQ`（及未来 `05_<专题名>`）：大型多册专题系列

当前已交付系列 `01_SOXX与QQQ` 入口：[00号导读与核心结论](研究报告/01_SOXX与QQQ/00_从这里开始_研究导读与核心结论.docx) · [研究目录](研究计划/01_SOXX与QQQ/研究目录.md) · [选题进度](研究计划/01_SOXX与QQQ/选题进度.md)（行情截至纽约 2026-12-11 收盘，P01 至 P37 已验收停止）。

## 跨设备复现与仓库说明

1. 克隆仓库时建议保持原字节换行（`git -c core.autocrlf=false -c core.longpaths=true clone https://github.com/wanggh010722/US_Stocks_Research_Workbench.git US_Equity_Lens`），避免换行符自动转换影响既有文件 SHA-256 校验值，并避免 Windows 下专题输入长路径报错。
2. 安装 Python 3.13 依赖：`pip install -r requirements.txt -r 工作台/requirements.txt`。
3. 仓库已包含构建后的前端产物 `工作台/frontend/dist/`，日常使用可直接双击根目录 `启动工作台.bat` 打开 `http://127.0.0.1:18761/`；如需修改前端源码，再在 `工作台/frontend/` 下执行 `npm ci` 与 `npm run build`。
4. Word 模板渲染及逐页检查依赖本机宋体（`SimSun`）与 LibreOffice。
5. `.gitignore` 仅排除 `工作台/frontend/node_modules/`、`__pycache__/`、`*.pyc`、虚拟环境、`.env`、临时锁文件与 `工作台/本机维护/`；`研究报告/`、`研究底稿/`、`共享数据/`、`分析方法库/`、`工作台/frontend/dist/` 及 `工作台/database/` 均已完整入库。
