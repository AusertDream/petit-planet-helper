<div align="center">

<h1>🪐 Petit Planet Advisor · 星布谷地全能 Agent 助手</h1>

<p>
  <strong>零登录 · 零 API Key · 一站式《星布谷地》AI Agent Skill</strong><br/>
  实时市场菜价 / 寄售监控 · 中文游戏百科核验 · 无头星球规划引擎与官网自动导入
</p>

<p>
  <a href="https://github.com/YOUR_USERNAME/petit-planet-advisor/blob/main/README.md"><strong>简体中文</strong></a>
  &nbsp;|&nbsp;
  <a href="https://github.com/YOUR_USERNAME/petit-planet-advisor/blob/main/README_EN.md">English</a>
</p>

<p>
  <img src="https://img.shields.io/badge/Agent_Skill-SKILL.md_Standard-6366f1?style=flat-square" alt="Agent Skill" />
  <img src="https://img.shields.io/badge/Python-3.10%2B_(Zero_Deps)-3776ab?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/Node.js-18%2B_(Zero_Deps)-339933?style=flat-square&logo=node.js&logoColor=white" alt="Node.js 18+" />
  <img src="https://img.shields.io/badge/Login-Zero_Miyoushe_Cookie-10b981?style=flat-square" alt="Zero Login" />
  <img src="https://img.shields.io/badge/License-Apache_2.0_%2F_FSL--1.1--ALv2-f59e0b?style=flat-square" alt="License" />
</p>

</div>

---

## ✨ 为什么做这个项目？

玩《星布谷地》（Petit Planet）时，玩家经常需要在多个网站之间反复切换：查食谱/鱼虫图鉴、盯今日菜价和寄售板找高价星空码、或者在谷地工坊规划整座星球。但直接让通用 AI Agent 帮手往往会遇到三个痛点：

1. **官网规划要额外填 API Key**：很多玩家已有 Claude / Gemini / ChatGPT / Cursor 等订阅，不想再单独申请和充值 API Key。
2. **米游社登录态门槛高、风险大**：要求提供 Cookie 既不安全，也容易失效。
3. **AI 查资料容易幻觉或给坏链**：经常编造不存在的食谱参数，或者拼接出 HTTP 500 / 无法打开的假链接。

**Petit Planet Advisor** 把三大公开数据源和无头规划引擎封装成了一个**开箱即用、零第三方依赖的标准 Agent Skill**：

| 模块 | 数据 / 引擎来源 | 核心能力 | 依赖 |
| :--- | :--- | :--- | :--- |
| 📈 **实时市场监控** | [星光小站](https://xbgd.sanha2333.cn/) 公开接口 | 今日菜价（最高价/中位数/星空码/点赞防噪）、格连商店、寄售、求购、特色花卉、星谷互助 | Python 3 标准库 |
| 📖 **结构化百科核验** | [Gameta.gg 中文百科](https://gameta.gg/petit-planet/zh-hans/) | 18 大分类（食谱、鱼、虫、赶海、作物、花、家具、服饰、友邻、兑换码等），内置 `--verify-links` 连通性探测，自动过滤 500 坏链 | Python 3 标准库 |
| 🏝️ **无头星球规划器** | [PetitMaker](https://github.com/Stry233/PetitMaker) 核心引擎 | 36 个官方级造景工具、禾夏/塔法模板、16×16 区块 10,000 负载校验、7 维地图评分，导出原生 `.json` 并可配合浏览器自动化自动导入 [谷地工坊](https://petitmaker.com.cn/) | Node.js 18+ |

---

## 🏗️ 架构一览

```mermaid
flowchart LR
    U["玩家自然语言提问 / 规划需求"] --> A["AI Agent\n(Claude Code / Gemini / Cursor / OpenClaw)"]
    A --> S["SKILL.md 路由与核验规范"]

    S -->|"菜价 / 寄售 / 商店 / 百科"| P["scripts/petit_helper.py\n(零依赖 Python 3)"]
    S -->|"星球地形 / 造景 / 负载审计"| N["scripts/petitmaker_cli.js\n(零依赖 Node.js 18+)"]

    P --> XBG["星光小站 API\nxbgd.sanha2333.cn"]
    P --> WIKI["Gameta.gg 中文百科\n自动探测 HTTP 200"]
    N --> JSON["合法 PetitMaker v3 .json"]
    JSON -->|"本地浏览器自动化自动导入 / 拖拽"| PM["谷地工坊官网\npetitmaker.com.cn (2D/3D 贴图编辑)"]
```

---

## 🚀 快速开始

### 前置要求

- **Python 3.10+**（仅使用标准库，无需 `pip install`）
- **Node.js 18+**（单文件打包，无需 `npm install`）

### 1. 克隆仓库

```bash
git clone https://github.com/YOUR_USERNAME/petit-planet-advisor.git
cd petit-planet-advisor
```

### 2. 安装到你的 AI Agent

本项目遵循通用的 `SKILL.md` 规范，可直接接入主流 Agent 客户端：

- **Claude Code / OpenClaw / 兼容 Agent Skills 的客户端**：
  ```bash
  # 复制到全局或项目 skills 目录
  cp -r petit-planet-advisor ~/.claude/skills/petit-planet-advisor
  ```
- **Cursor / Windsurf / Cline**：
  将本仓库放入工作区，或在规则中引用 `SKILL.md` 即可。
- **Gemini / 自定义 Agent**：
  将 `SKILL.md` 与 `scripts/` 目录导入 Skills 管理器。

---

## 💬 真实使用示例

装好 Skill 后，直接用自然语言向你的 Agent 提问即可：

> **“鱼蔬大拉面怎么做？它要的高品质小麦现在星光小站有没有人卖？”**
>
> Agent 会自动：
> 1. 检索 Gameta.gg 食谱表，确认「鱼蔬大拉面」需要 **鱼类 + 蔬菜类 + 小麦 (特优)**，并实测详情页 HTTP 200 后附带可访问核验链接；
> 2. 联动查询星光小站的 `catalog`、`consignment`、`shop`、`wanted` 四个接口，汇总实时在售/求购的星空码（`star_code`）与发布时间。

> **“帮我在禾夏岛西北角规划一个两层台地竹屋花园，带水池、坡道和银杏林，检查连通性和负载后导出。”**
>
> Agent 会自动：
> 1. 调用 `petitmaker_cli.js` 初始化禾夏模板、检索官方物品 `catalogId`、分批塑形与摆件；
> 2. 遇到规则报错（如 `[V-PLACE-BLOCK]`、负载超限）自动修正并跑 `evaluate_map` 7 维评分；
> 3. 导出合法的 `.json` 存档，并在支持本地浏览器自动化时直接打开 [谷地工坊](https://petitmaker.com.cn/) 自动导入，供你查看官方原版贴图与 3D 视图。

---

## 🛠️ 命令行速查（CLI Reference）

你也可以不通过 Agent，直接在终端测试脚本：

### 实时市场 & 百科 (`scripts/petit_helper.py`)

```bash
# 查今日菜价（按作物筛选，附带星光小站核验链接）
python3 scripts/petit_helper.py veg --crop 番茄 --limit 60

# 查格连商店 / 寄售 / 求购 / 特色花卉
python3 scripts/petit_helper.py shop --query 小麦
python3 scripts/petit_helper.py consignment --query 小麦
python3 scripts/petit_helper.py wanted --query 紫色小麦
python3 scripts/petit_helper.py flowers --query 玫瑰

# 查 Gameta.gg 中文百科并自动校验详情页是否 HTTP 200
python3 scripts/petit_helper.py wiki --section recipes --query 鱼蔬大拉面 --verify-links
python3 scripts/petit_helper.py wiki --section fish --query 龙虾 --verify-links
```

### 无头星球规划器 (`scripts/petitmaker_cli.js`)

```bash
# 查看可用官方模板（hexia 禾夏 / tafa 塔法）
node scripts/petitmaker_cli.js templates

# 初始化新星球存档
node scripts/petitmaker_cli.js init --template hexia --out my_planet.json

# 查看地形边界与 16x16 区块负载
node scripts/petitmaker_cli.js summary --map my_planet.json

# 搜索物品目录（获取准确 catalogId、占地尺寸与负载值）
node scripts/petitmaker_cli.js catalog --query 银杏 --limit 20

# 查看 36 个内置工具清单或单个工具的 JSON Schema
node scripts/petitmaker_cli.js tools
node scripts/petitmaker_cli.js tools --name sculpt_terrace

# 批量执行规划步骤并评估 7 维质量得分
node scripts/petitmaker_cli.js batch --map my_planet.json --calls-file plan_steps.json
node scripts/petitmaker_cli.js call --map my_planet.json --tool evaluate_map
```

---

## 📂 目录结构

```text
petit-planet-advisor/
├── SKILL.md                   # 标准 Agent Skill 指令与核验规范
├── README.md                  # 中文文档（默认）
├── README_EN.md               # English Documentation
├── LICENSE                    # Apache-2.0（原创脚本与文档）
├── NOTICE                     # 第三方开源协议与数据来源声明
└── scripts/
    ├── petit_helper.py        # 零依赖 Python 3 市场监控 & 百科核验脚本
    └── petitmaker_cli.js      # 零依赖 Node.js 18+ 无头星球规划核心
```

---

## ⚖️ 开源协议与合规说明

- **原创部分**（`SKILL.md`、`scripts/petit_helper.py`、文档等）：采用 [Apache-2.0 License](./LICENSE) 开源。
- **星球规划核心**（`scripts/petitmaker_cli.js`）：打包自开源项目 [Stry233/PetitMaker](https://github.com/Stry233/PetitMaker) 的无头规则与地形引擎，遵循上游 **FSL-1.1-ALv2** 协议（详见 [NOTICE](./NOTICE)）。
  - 本项目**不托管、不重构、不替代**谷地工坊前端界面，所有 2D/3D 可视化贴图预览与交互编辑均引导并直接交由官方网站 [petitmaker.com.cn](https://petitmaker.com.cn/) 完成。
- **礼貌抓取原则**：严格遵守目标站点 `robots.txt`（不请求 `gameta.gg/api/`），不采集、不存储任何米游社登录态或用户隐私凭据。

---

## 🙏 致谢

- [Stry233/PetitMaker](https://github.com/Stry233/PetitMaker) — 优秀的《星布谷地》谷地工坊开源项目与规则引擎
- [星光小站 (xbgd.sanha2333.cn)](https://xbgd.sanha2333.cn/) — 活跃的《星布谷地》玩家实时菜价与交易社区
- [Gameta.gg](https://gameta.gg/petit-planet/zh-hans/) — 结构化《星布谷地》多语言百科资料库
