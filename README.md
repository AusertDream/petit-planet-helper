<h1 align="center"><img src="docs/images/yunguo-banner.png" width="100%" alt="云果小助手 · 查菜价、发寄售信息、规划小岛"></h1>

<p align="center"><strong>《星布谷地》非官方玩家助手</strong><br>
发张图，整理寄售清单。说个想法，拿到一份能继续改的小岛地图。</p>

<p align="center"><strong>简体中文</strong> · <a href="README_EN.md">English</a> · <a href="#安装云果">安装云果</a> · <a href="#对话演示">对话演示</a></p>

## 安装云果

在你常用的助手里打开新对话，比如 Codex 或 DSH。**复制下面整段发给它**，让它先检查当前设备能用哪些功能。

> 请从 https://github.com/AusertDream/petit-planet-helper 给当前助手安装「云果小助手」，只给我个人使用。先检查你是否支持本地技能、看图和运行所需工具，缺少什么请告诉我。保留已有个人设置。安装好后，查一下银杏树占几格、负载多少。不要保存星空码或发布信息。

**试用答案**　银杏树占 **1 × 1 格**，负载 **300**。这一步可以离线完成，无需登录游戏。各助手的权限和能力不同，查物品成功不代表已经可以看图或发帖。

## 对话演示

下面两段对话用本项目的实际运行结果排版，使用虚构的寄售示例和新建地图。没有截取玩家私聊，也没有真的发帖。

### 🧺 发张图，整理寄售清单

把游戏截图和这句话一起发给助手。也可以直接说物品名和数量。

> 云果，按好友把图里要寄售的东西分开列，数量看不清就问我。只给我看草稿。

<p align="center"><img src="docs/images/draft.png" width="560" alt="寄售对话演示。云果列出小麦 12 个、番茄 3 个，等待玩家确认，尚未发布。"></p>

想找货时，换个问法就行。**“现在有人寄售小麦吗？”** 是查现有帖子。**“我想求购小麦，帮我写一条。”** 会先得到一份求购草稿。星光小站每条求购只填一种物品，没有价格和数量栏。

### 🌳 说出想法，拿到小岛地图

> 云果，用自带的银杏水院示例，在禾夏做一个水池，南边种三棵银杏。帮我看哪些区块快满了，把地图另存一份给我。

<p align="center"><img src="docs/images/garden.png" width="560" alt="禾夏造景对话演示。水池南侧有三棵银杏，水域 63 格，没有区块达到 80% 负载。示意图不是游戏画面。"></p>

把另存的地图导入[谷地工坊](https://petitmaker.com.cn/)就能从不同角度看布局。想换个位置？接着说 **“把中间那棵移到池边，留出一条小路。”** 规划不会改动游戏，实际负载以游戏内为准。

## 还可以这样问

| 目标 | 直接发给云果 |
| --- | --- |
| 菜价 | 今天谁收番茄的价格高？把发布时间和来源一起给我。 |
| 商店 | 帮我找卖水稻种子的商店，先列最近的。 |
| 求购 | 谁在收小麦？我只想看看，不发帖。 |
| 物品 | 银杏树和银杏树苗的占地、负载一样吗？ |

行情来自[星光小站](https://xbgd.sanha2333.cn/)的玩家分享，可能过期。查菜谱或友邻资料可手动打开 [Gameta 中文百科](https://gameta.gg/petit-planet/zh-hans/)，[站方条款](https://gameta.gg/terms/)要求自动访问和 AI 使用事先取得书面许可。

## 发帖前，谁来核对？

**你决定是否公开。** 菜价、格连商店、寄售和求购都只在[星光小站](https://xbgd.sanha2333.cn/submit)发布社区信息，不会在游戏里买卖物品。

1. **先看草稿。** 云果直接看原图，不调用额外识图服务，不把截图上传到站点。只有你明确要求时才会在本机保存星空码，随时可要求更新或清除。
2. **逐张确认。** 发布后星空码和填入的资料可能公开。请先核对每组内容，涉及好友要征得本人同意。只有你明确同意发布这张表，云果才会去填网页。
3. **再看一遍原图。** 点击发布前，另一位只读助手独立对照原图或原文、网页截图和实际填入的值。看不清、内容改变、复核超时或缺少第二位助手，都会停止自动发布。结果不明时先查“我的发布”，不要重复发。

[平台条款](https://xbgd.sanha2333.cn/legal) · [发帖与隐私说明](docs/posting.md) · [给安装助手的技术指南](docs/guide.md)

## 来源与署名

封面参考[官网友邻「云果」](https://planet.hoyoverse.com/zh-cn/home?tab=1)，由 OpenAI 图像模型为 AusertDream 的项目创作并编辑。插图与项目均为非官方同人创作。

原创代码和文字使用 [Apache-2.0](LICENSE)。随附的 [PetitMaker](https://github.com/Stry233/PetitMaker) 代码受 [FSL-1.1-ALv2](licenses/PetitMaker-LICENSE.txt) 约束，限制竞争性商业用途。角色、图像、地图模板与外部内容另有权利归属。[署名声明](NOTICE) · [来源与许可核对](docs/sources.md)

Copyright © COGNOSPHERE. All Rights Reserved. Other properties and any right, title, and interest thereof and therein (intellectual property rights included) not derived from 《星布谷地》 belong to their respective owners.
