<div align="center">

<h1>🪐 Petit Planet Advisor</h1>

<p>
  <strong>Zero-Login · Zero-API-Key · All-in-One AI Agent Skill for <em>Petit Planet</em> (星布谷地)</strong><br/>
  Live Community Market Monitor · Verified Game Encyclopedia · Headless Planet Planner with Official-Site Auto-Import
</p>

<p>
  <a href="https://github.com/YOUR_USERNAME/petit-planet-advisor/blob/main/README.md">简体中文</a>
  &nbsp;|&nbsp;
  <a href="https://github.com/YOUR_USERNAME/petit-planet-advisor/blob/main/README_EN.md"><strong>English</strong></a>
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

## ✨ Why This Project?

Playing *Petit Planet* (《星布谷地》) often means juggling multiple websites—checking recipes and critter guides, watching daily vegetable prices and consignment boards for high-price Star Codes, or designing island layouts on PetitMaker. Standard AI Agents usually hit three walls:

1. **Extra API Keys Required**: Web-based AI planners require paid API keys, even when players already have subscriptions to Claude, Gemini, ChatGPT, or Cursor.
2. **Account Login Friction**: Requiring Miyoushe cookies is fragile and poses unnecessary account risk.
3. **Hallucinated Stats & Broken Links**: Generic web searches often invent recipe stats or return HTTP 500 / non-existent deep links.

**Petit Planet Advisor** bundles three public data/engine pillars into a **zero-dependency, drop-in Agent Skill**:

| Pillar | Source / Engine | Capabilities | Runtime |
| :--- | :--- | :--- | :--- |
| 📈 **Live Market Monitor** | [XingGuang Station](https://xbgd.sanha2333.cn/) public APIs | Daily vegetable prices (max, median, Star Codes, like filtering), Glenn shop, consignment, wanted listings, featured flower seeds, community Q&A | Python 3 stdlib |
| 📖 **Verified Encyclopedia** | [Gameta.gg Wiki](https://gameta.gg/petit-planet/zh-hans/) | 18 sections (recipes, fish, bugs, shore creatures, crops, flowers, furniture, outfits, neighbors, redeem codes, etc.) with `--verify-links` HTTP 200 reachability checks | Python 3 stdlib |
| 🏝️ **Headless Planet Planner** | [PetitMaker](https://github.com/Stry233/PetitMaker) core engine | 36 official terraforming & building tools, `hexia`/`tafa` templates, 16×16 regional 10,000 load validator, 7-dimension map audit, native `.json` export + auto-import on [petitmaker.com.cn](https://petitmaker.com.cn/) | Node.js 18+ |

---

## 🏗️ Architecture

```mermaid
flowchart LR
    U["Player Query / Island Plan Request"] --> A["AI Agent\n(Claude Code / Gemini / Cursor / OpenClaw)"]
    A --> S["SKILL.md Routing & Verification Rules"]

    S -->|"Market / Recipes / Wiki"| P["scripts/petit_helper.py\n(Zero-Dep Python 3)"]
    S -->|"Terraforming / Layout / Load Audit"| N["scripts/petitmaker_cli.js\n(Zero-Dep Node.js 18+)"]

    P --> XBG["XingGuang Station API\nxbgd.sanha2333.cn"]
    P --> WIKI["Gameta.gg Wiki\nHTTP 200 Link Guard"]
    N --> JSON["Valid PetitMaker v3 .json"]
    JSON -->|"Local Browser Auto-Import / Drag-Drop"| PM["Official PetitMaker\npetitmaker.com.cn (2D/3D Editor)"]
```

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.10+** (standard library only — no `pip install`)
- **Node.js 18+** (single self-contained bundle — no `npm install`)

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/petit-planet-advisor.git
cd petit-planet-advisor
```

### 2. Install into Your AI Agent

Follows the standard `SKILL.md` convention and works across major Agent platforms:

- **Claude Code / OpenClaw / SKILL.md-compatible Agents**:
  ```bash
  cp -r petit-planet-advisor ~/.claude/skills/petit-planet-advisor
  ```
- **Cursor / Windsurf / Cline**:
  Place this folder in your workspace or reference `SKILL.md` in your rules.
- **Gemini / Custom Agents**:
  Import `SKILL.md` together with the `scripts/` folder via your Skills Manager.

---

## 💬 Example Prompts

> **"How do I cook Hearty Fish and Veggie Ramen (鱼蔬大拉面), and is anyone currently selling the high-quality wheat it needs?"**
>
> The Agent automatically queries Gameta.gg (verifying HTTP 200 links), identifies **Wheat (Superior / 特优)**, and cross-checks XingGuang Station's `catalog`, `consignment`, `shop`, and `wanted` boards with live Star Codes and timestamps.

> **"Design a two-tier bamboo cabin garden in the northwest of Hexia island with a pond, ramp, and ginkgo grove. Verify connectivity and chunk load, then open it on PetitMaker."**
>
> The Agent runs `petitmaker_cli.js` to sculpt terrain, self-correct rule rejections, audit the 7-dimension quality scorecard, export a valid `.json` save, and—when local browser automation is available—open [petitmaker.com.cn](https://petitmaker.com.cn/) and import the `.json` automatically.

---

## 🛠️ CLI Reference

### Market & Wiki Helper (`scripts/petit_helper.py`)

```bash
# Daily vegetable prices with verified board URL
python3 scripts/petit_helper.py veg --crop 番茄 --limit 60

# Glenn shop / consignment / wanted / featured flowers
python3 scripts/petit_helper.py shop --query 小麦
python3 scripts/petit_helper.py consignment --query 小麦
python3 scripts/petit_helper.py wanted --query 紫色小麦
python3 scripts/petit_helper.py flowers --query 玫瑰

# Encyclopedia lookup with HTTP 200 link verification
python3 scripts/petit_helper.py wiki --section recipes --query 鱼蔬大拉面 --verify-links
```

### Headless Planet Planner (`scripts/petitmaker_cli.js`)

```bash
# List island templates (hexia / tafa)
node scripts/petitmaker_cli.js templates

# Initialize a new map save
node scripts/petitmaker_cli.js init --template hexia --out my_planet.json

# Inspect buildable bounds and 16x16 regional load
node scripts/petitmaker_cli.js summary --map my_planet.json

# Search exact catalogId, footprint size, and load value
node scripts/petitmaker_cli.js catalog --query 银杏 --limit 20

# Inspect all 36 tools or a single tool's JSON Schema
node scripts/petitmaker_cli.js tools
node scripts/petitmaker_cli.js tools --name sculpt_terrace

# Run batch build steps and evaluate 7-dimension map quality
node scripts/petitmaker_cli.js batch --map my_planet.json --calls-file plan_steps.json
node scripts/petitmaker_cli.js call --map my_planet.json --tool evaluate_map
```

---

## 📂 Repository Structure

```text
petit-planet-advisor/
├── SKILL.md                   # Standard Agent Skill specification
├── README.md                  # Chinese README (Default)
├── README_EN.md               # English README
├── LICENSE                    # Apache-2.0 (original scripts & docs)
├── NOTICE                     # Third-party license & data attribution
└── scripts/
    ├── petit_helper.py        # Zero-dep Python 3 market & wiki helper
    └── petitmaker_cli.js      # Zero-dep Node.js 18+ headless planet planner
```

---

## ⚖️ Licensing & Compliance

- **Original code & documentation** (`SKILL.md`, `scripts/petit_helper.py`, READMEs): licensed under [Apache-2.0](./LICENSE).
- **Headless planner bundle** (`scripts/petitmaker_cli.js`): built from the headless core engine of [Stry233/PetitMaker](https://github.com/Stry233/PetitMaker) under the **FSL-1.1-ALv2** license (see [NOTICE](./NOTICE)).
  - This repository does **not** self-host, fork, or replace the PetitMaker web UI; all 2D/3D textured viewing and editing happen directly on the official site [petitmaker.com.cn](https://petitmaker.com.cn/).
- **Polite access**: strictly respects `robots.txt` (never calls `gameta.gg/api/`) and never collects or requests Miyoushe login credentials.

---

## 🙏 Acknowledgments

- [Stry233/PetitMaker](https://github.com/Stry233/PetitMaker) — Open-source *Petit Planet* island planner & rule engine
- [XingGuang Station (xbgd.sanha2333.cn)](https://xbgd.sanha2333.cn/) — Community live vegetable price & trading hub
- [Gameta.gg](https://gameta.gg/petit-planet/zh-hans/) — Structured *Petit Planet* wiki database
