<h1 align="center"><img src="docs/images/yunguo-banner.png" width="100%" alt="云果小助手 · 查菜价、发寄售信息、规划小岛"></h1>

<p align="center"><strong>云果小助手｜《星布谷地》非官方 AI Agent skill</strong><br>
谁在卖你想要的东西？谁在求购你手里的物品？云果帮你一起查。<br>
查今日菜价、看别人的格连商店卖什么，问云果就好，不用到处翻帖。<br>
发一句话或一张游戏截图，云果能帮你规划小岛，也能在你确认后代发寄售帖。</p>

<p align="center">
  <a href="SKILL.md"><img src="https://img.shields.io/badge/Agent_Skill-Yunguo-197467?style=flat-square" alt="Agent Skill · Yunguo"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/Own_code_%26_prose-Apache_2.0-4065a5?style=flat-square" alt="Original code and prose · Apache 2.0"></a>
  <a href="licenses/PetitMaker-LICENSE.txt"><img src="https://img.shields.io/badge/Planner-FSL--1.1--ALv2-a45420?style=flat-square" alt="Planner · FSL-1.1-ALv2"></a>
</p>

<p align="center"><strong>简体中文</strong> · <a href="README_EN.md">English</a> · <a href="#安装云果">安装</a> · <a href="#对话演示">演示</a> · <a href="#许可证">许可证</a></p>

## 简介
由于主包太懒了，懒得去星光小站上自己去查各种货物信息以及格连商店，因此萌生了开发对应agent的想法。云果小助手本质是一个agent skill，添加skill之后，想要查什么信息，直接问ai就行。

叠甲：没操作注入米哈游游戏进程等作弊和违规行为，数据获取来源为第三方社区网站，使用请遵守对应网站的agent交互协议。

## 安装云果

打开常用的agent harness，比如 Codex 或 DSH，**复制下面整段发给它**。让ai自己安装skill。

> 请从 https://github.com/AusertDream/petit-planet-helper 上给你自己安装「云果小助手」skill。同时检查本地技能、看图、联网查询、网页操作和独立复核等功能能否使用。

## 功能演示

下面是三段示例对话，用于演示功能。行情和寄售使用虚构数据，实际对话界面以你实际使用的harness工具为准，岛建画面来自实际导入的地图。

### 01　菜价查询

> 云果，今天番茄最高能卖多少？顺便看看有没有人寄售小麦和胡萝卜。

<p align="center"><img src="docs/images/market.png" width="560" alt="示例行情。三条番茄报价中最高为 42，中位数为 38。其他玩家寄售小麦 8 个、胡萝卜 5 个。"></p>

### 02　代发寄售信息

> 云果，帮我在星光小站代发这张图里的寄售信息。先列出物品和数量，等我确认。

<p align="center"><img src="docs/images/draft.png" width="560" alt="寄售草稿。小麦 12 个，番茄 3 个。请玩家核对物品、数量和星空码，等待授权和独立复核，尚未发布。"></p>

也可以直接打字告诉云果要寄售什么。不过为了方便，直接截图给他看也行。

### 03　岛建规划

> 云果，在禾夏挖个水池，南边种三棵银杏。检查一下负载，另存一份地图给我。

<p align="center"><img src="docs/images/garden.png" width="560" alt="岛建对话演示。谷地工坊网页实拍，水池南边种了三棵银杏。水域 63 格，所有区块负载都低于 80%。"></p>

图中是把示例地图导入[谷地工坊 PetitMaker](https://petitmaker.com.cn/)后的网页截图。

## 代发帖审核机制

**你决定是否公开。** 菜价、格连商店、寄售和求购都只在[星光小站](https://xbgd.sanha2333.cn/submit)发布社区信息。

1. **先看草稿。** 云果直接看原图，不调用额外识图服务，不把截图上传到站点。只有你明确要求时才会在本机保存星空码，随时可要求更新或清除。
2. **逐张确认。** 发布后星空码和填入的资料可能公开。请先核对每组内容，涉及好友要征得本人同意。只有你明确同意发布这张表，云果才会去填网页。
3. **再看一遍原图。** 点击发布前，另一位只读助手独立对照原图或原文、网页截图和实际填入的值。看不清、内容改变、复核超时或缺少第二位助手，都会停止自动发布。结果不明时先查“我的发布”，不要重复发。

[平台条款](https://xbgd.sanha2333.cn/legal) · [发帖与隐私说明](docs/posting.md) · [给安装助手的技术指南](docs/guide.md)

## 许可证

- **原创代码与文字**采用 [Apache-2.0](LICENSE)。
- **随附的 PetitMaker 规划引擎代码**遵循 [FSL-1.1-ALv2](licenses/PetitMaker-LICENSE.txt)，限制竞争性商业用途。

角色、插图、编辑器画面、地图模板和第三方内容另有权利归属。详见[署名声明](NOTICE)与[来源和许可说明](docs/sources.md)。

## 致谢

- [星光小站](https://xbgd.sanha2333.cn/)和分享信息的玩家，让大家能互查菜价、寄售、求购和格连商店。
- [谷地工坊 PetitMaker](https://petitmaker.com.cn/) 与 [Stry233/PetitMaker 贡献者](https://github.com/Stry233/PetitMaker)，提供岛建规划引擎和可自由调整视角的地图编辑器。
- [Gameta.gg 中文百科](https://gameta.gg/petit-planet/zh-hans/)，整理了食谱、图鉴和友邻资料。

封面参考[官网友邻「云果」](https://planet.hoyoverse.com/zh-cn/home?tab=1)，由 OpenAI 图像模型为 AusertDream 的项目创作并编辑。插图与项目均为非官方同人创作。

Copyright © COGNOSPHERE. All Rights Reserved. Other properties and any right, title, and interest thereof and therein (intellectual property rights included) not derived from 《星布谷地》 belong to their respective owners.
