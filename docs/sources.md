# 来源和许可核对 · Provenance and redistribution

核对日期 2026-12-15。以下区分随仓库分发的文件和运行时访问的服务。原始附件没有提供构建清单，文中引用的上游版本仅用于对照。

## 项目原创部分 · Original contributions

[Apache-2.0 全文](../LICENSE)与 [Apache 官方文本](https://www.apache.org/licenses/LICENSE-2.0.txt)一致。它是宽松许可，没有要求整套衍生作品都采用相同许可，也没有普遍的对应源码交付要求。再分发时请按第 4 条附许可、标明修改、保留适用的权利声明，并随附相关 [NOTICE](../NOTICE) 内容。该许可含专利条款，不授予商标权。仅适用于本项目有权授予的原创部分。

Apache-2.0 applies to our own contributions. Section 4 covers license copies, notices and prominent marking of changes. It permits different terms for your additions and does not impose a general corresponding-source requirement. Retain third-party rights separately.

## 打包脚本 · Bundled planner

- 文件 [scripts/petitmaker_cli.js](../scripts/petitmaker_cli.js) 来自原始提交 [391dc64](https://github.com/AusertDream/petit-planet-helper/commit/391dc6466df819d4c74c53d5f017cb250293cdb5)。SHA-256 为 `c58382025b48fee07b3d80065ef8febeef1c91972e03850a737da76526769e80`。
- 署名 **Copyright 2026 PetitMaker contributors**。对照 [Stry233/PetitMaker v2.4.1060](https://github.com/Stry233/PetitMaker/tree/v2.4.1060)（`8dac355ccd9cccd67a21cd87dcaa3ef4677e6aee`）。随附的 [FSL 原文](../licenses/PetitMaker-LICENSE.txt) 和 [上游声明](../licenses/PetitMaker-NOTICE.txt) 已对照该版本的 Git 文件对象。上游声明里的相对路径指向上游仓库。
- **代码**。本地封装使用 Node 文件读写、参数解析和 JSON 输出，包含规则、存档逻辑、工具说明及本地化文本。可对照上游 [工具定义](https://github.com/Stry233/PetitMaker/tree/v2.4.1060/src/agent/tools/defs)、[地形操作](https://github.com/Stry233/PetitMaker/blob/v2.4.1060/src/agent/tools/defs/terraform.ts)和[地图评估](https://github.com/Stry233/PetitMaker/blob/v2.4.1060/src/agent/tools/defs/inspect.ts)。本次没有重打包或改授脚本。
- **数据**。本地目录返回 845 个不同 ID，都可在上游[物品配置](https://github.com/Stry233/PetitMaker/tree/v2.4.1060/src/config/catalog)找到同名 JSON。如[银杏树](https://github.com/Stry233/PetitMaker/blob/v2.4.1060/src/config/catalog/tree/tree-ginkgo.json)的名称、占地和负载均吻合。两个内嵌对象与上游[禾夏和塔法配置](https://github.com/Stry233/PetitMaker/tree/v2.4.1060/src/config/maps)在统一 JSON 与压缩 JS 表示后逐项相符。上游将地图模板列为根据游戏网格测量的衍生数据，另列美术、模型、品牌及其他第三方权利。物品 ID 或图标名不等于美术授权。参阅[素材声明](https://github.com/Stry233/PetitMaker/blob/v2.4.1060/docs/ASSET_LICENSES.md)与[依赖声明](https://github.com/Stry233/PetitMaker/blob/v2.4.1060/docs/THIRD_PARTY_NOTICES.md)。
- **范围与义务**。按原包声明保留 FSL-1.1-ALv2。该许可限制竞争性商业用途，适用条款延续到副本、修改及衍生作品。分发时应附条款或链接，不得移除版权声明。它没有普遍要求附对应源码。按[上游说明](https://github.com/Stry233/PetitMaker/blob/v2.4.1060/NOTICE)，至 v2.0.916（含）代码保留 Apache-2.0，此后每个适用版本自上游提供该版本满两年后才另有 Apache-2.0 选择。不能以本项目的提交时间推算。FSL 限制仍有效时，整个仓库不能概称为 Apache 开源。
- **待核实**。原包没有确切上游 commit、未压缩的 CLI 入口、构建命令、依赖锁或 source map。以上比对无法证明完全对应的源码版本或排除所有传递依赖。若要另行分发打包脚本、商业化或改授，先向打包者索取上述材料，逐项核查额外许可、署名、源码提供义务及游戏数据权利。上游列出的全部前端依赖不能直接当作本 CLI 的依赖清单。

**English summary.** The local CLI adapts PetitMaker for Node and embeds rules, help and localization, item metadata and two game-derived grids. All 845 exposed IDs have matching catalog filenames in the comparison release. Both map objects match after normalizing serialization. This is evidence of provenance, not a reproducible build. The precise input revision, original wrapper sources, build recipe and dependency manifest are missing. Obtain these from the packager to audit other notices or source obligations before further distribution or commercial use.

Retain the FSL terms or a link and all copyright notices for covered copies and modifications. Competing commercial use is restricted. FSL itself has no general corresponding-source provision. Code through v2.0.916 remains Apache-2.0. Later covered versions gain an Apache option two years after each upstream release. No conversion date is asserted for this bundle. Art, brands, game material and other dependencies have separate rights.

## 在线服务 · External services

| 来源 | 如何使用 | 权利边界 |
| --- | --- | --- |
| [星光小站](https://xbgd.sanha2333.cn/) | Python 按需查询物品和玩家发布的行情。 | [平台条款第二、三部分](https://xbgd.sanha2333.cn/legal)说明原创内容归发布者，站内聚合授权不等于可另建数据库。[robots.txt](https://xbgd.sanha2333.cn/robots.txt) 也不授予转载权。 |
| [Gameta](https://gameta.gg/petit-planet/zh-hans/) | 游戏知识优先用 `wiki` 查分类页，按需用 `wiki-page` 查详情。两者直接读取 HTML，不调用 Gameta API。 | [条款第 3、4 节](https://gameta.gg/terms/)允许个人非商业浏览和普通链接。自动访问、抓取、代理检索等须先获书面许可，HTML 页面也在范围内。 |
| [谷地工坊](https://petitmaker.com.cn/) | 本地规划无需联网。选择在网站预览时才导入存档。 | 网站服务、上游代码和游戏素材的权利分别处理。 |

No open code or dataset license was established for XingGuang Station or Gameta. Neither site's database is shipped here. Do not republish listings, player identifiers or datasets. A public URL, HTTP 200 or permissive robots policy does not grant reuse rights. Gameta requires advance written permission covering the intended automation and any AI use.

## 图像 · Image credits

[云果插图](images/yunguo.png)由 OpenAI 图像模型为 AusertDream 的云果小助手项目生成。参考[官网友邻页的种植家云果](https://planet.hoyoverse.com/zh-cn/home?tab=1)，重新设计耳麦和桌面地图场景。非官方同人作品，无官方合作或背书。技术指南里的两张命令截图由本项目在本地运行 CLI 后用浏览器截取，展示程序原始标准输出。未使用游戏截图或玩家存档。

Unofficial AI-generated fan art for AusertDream's project, based on Yunguo from the linked character page. The technical guides show CLI output captured in a local viewer. No license to the character or third-party material is conveyed. The [global fan guidance](https://planet.hoyoverse.com/zh-cn/news/168315) excludes the mainland China Simplified Chinese and Japan Japanese releases. Check the applicable regional terms before reuse.

[首页横幅](images/yunguo-banner.png)由 OpenAI 图像模型基于上述插图编辑。以下为本项目排版的对话演示，头像取自同人插图。没有使用私人会话、玩家存档、账号或个人星空码，没有公开发帖。

- [行情与寄售查询](images/market.png)使用虚构数据离线运行查询。番茄三条报价为 42、38、36，另有小麦 8 个、胡萝卜 5 个两条寄售。
- [代发寄售](images/draft.png)中的小麦 12 个和番茄 3 个取自[示例草稿](posting.md)的本地预览。演示停在玩家确认前。
- [岛建规划](images/garden.png)中的地图画面为 2026-12-15 在[谷地工坊 PetitMaker](https://petitmaker.com.cn/)截取的 3D 编辑器页面。使用空白浏览器环境，将[示例步骤](garden.json)在新建禾夏地图上的结果导入，调整角度后截取。水域和负载数据来自本地规划报告。编辑器由 [PetitMaker 贡献者](https://github.com/Stry233/PetitMaker)开发，界面及画面中的第三方素材不在本项目的 Apache 授权范围内。

OpenAI image generation adapted the fan illustration for the banner. The project designed the chat examples and used the illustration for the avatar. The [market](images/market-en.png) and [sale](images/draft-en.png) examples use fictional inputs processed offline. Nothing was posted. The [island demo](images/garden-en.png) includes a real screenshot of the PetitMaker 3D web editor showing our newly generated sample map. The editor interface and third-party assets are excluded from our Apache grant. No personal saves, chats or identifiers were used.

Copyright © COGNOSPHERE. All Rights Reserved. Other properties and any right, title, and interest thereof and therein (intellectual property rights included) not derived from 《星布谷地》 belong to their respective owners.
