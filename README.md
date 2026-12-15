# 云果小助手 · 星布谷地

简体中文 · [English](README_EN.md) · [来源与许可](docs/sources.md)

想在禾夏挖一方水池，沿岸种三棵银杏？云果可以先查树的占地和负载，再把方案写进一份独立的地图文件。也可以按需查星光小站的菜价和交易信息。

![戴着耳麦的云果在果园里用铅笔规划小岛](docs/images/yunguo.png)

《星布谷地》非官方社区工具。封面为 OpenAI 图像模型为本项目生成的同人插图，角色参考[官网友邻页](https://planet.hoyoverse.com/zh-cn/home?tab=1)。[署名与权利说明](NOTICE)

## 先试一次本地规划

准备 Git 和 Node.js 18+。以下示例在 Node.js 24.18.0 上实测，无需安装 npm 包、登录游戏或填写 API Key。请在新目录中运行，已有同名输出文件会被覆盖。

```bash
git clone https://github.com/AusertDream/petit-planet-helper.git
cd petit-planet-helper
```

### 1. 查银杏树占几格

```bash
node scripts/petitmaker_cli.js catalog --query 银杏 --limit 1
```

返回的 `tree-ginkgo` 是下一步种树要用的物品 ID。它占 1 × 1 格，负载为 300。去掉 `--limit 1` 还能看到银杏树苗。

![银杏树查询实测，宽高均为 1，负载为 300](docs/images/catalog.png)

### 2. 挖水池、种树，再检查负载

[示例步骤](docs/garden.json)先执行一次 `sink_pool`，再执行三次 `place_object`。输入保留在 `hexia.json`，成品另存为 `garden-map.json`。

```bash
node scripts/petitmaker_cli.js init --template hexia --out hexia.json
node scripts/petitmaker_cli.js batch --map hexia.json --calls-file docs/garden.json --out garden-map.json
node scripts/petitmaker_cli.js summary --map garden-map.json
```

本次 4 步全部成功。水域从 0 增至 63 格，没有区块达到负载上限的 80%。引擎会把未知负载计为 0，实际容量请以游戏为准。批处理即使有步骤失败也可能保存文件，记得检查 `failed` 和每步结果。

![禾夏规划结果，水域 63 格，区块上限 10000](docs/images/summary.png)

两张截图均来自本地演示页，页面直接显示上方查询和摘要命令的标准输出。若想看 2D / 3D 效果，可将成品导入社区编辑器[谷地工坊](https://petitmaker.com.cn/)。命令本身不会上传地图或改动游戏。

### 3. 换模板或检查地图评分

可选模板为禾夏 `hexia` 和塔法 `tafa`。用 `tools` 查看本版的 36 个工具。单次调用也可能写回文件，下面用 `--out` 保留原图。

```bash
node scripts/petitmaker_cli.js templates
node scripts/petitmaker_cli.js tools
node scripts/petitmaker_cli.js tools --name sink_pool
node scripts/petitmaker_cli.js call --map garden-map.json --tool evaluate_map --out reviewed.json
```

## 查行情和资料

使用 Python 3.10+ 标准库，实测版本 3.13.9。若系统使用 `python3`，替换命令中的 `python` 即可。第一条命令联网查询[星光小站](https://xbgd.sanha2333.cn/)的物品名，第二条查看菜价查询参数，第三条离线检查刚生成的地图。

```bash
python scripts/petit_helper.py catalog --query 小麦
python scripts/petit_helper.py veg --help
python scripts/petit_helper.py petitmaker --inspect-map garden-map.json
```

- **行情**。用 `veg` 查菜价，`shop` 查格连商店，`consignment` 查寄售，`wanted` 查求购。按需查询，玩家发布的信息可能过期。请遵守[平台条款](https://xbgd.sanha2333.cn/legal)，勿批量转载或公开他人标识。

- **百科**。请手动打开 [Gameta 中文百科](https://gameta.gg/petit-planet/zh-hans/)。按[服务条款第 3、4 节](https://gameta.gg/terms/)，自动访问及 AI 用途须先获相应书面许可。`wiki` 和 `wiki-page` 默认不发请求。只有已获许可的使用者才可用 `--gameta-permission` 确认，该参数不授予权限。

## 从游戏截图或文字整理社区帖子

> “云果，看这张图，把我要寄售的物品和数量按好友分组。先给我预览，别发。”
>
> “我想求购迎春花抽纸盒，先帮我查有没有人也在求购。”

第二句先用 `python scripts/petit_helper.py wanted --query 迎春花抽纸盒` 查询。查询、起草和公开发布是三个不同操作。[星光小站发布页](https://xbgd.sanha2333.cn/submit)只发社区信息，不会在游戏内下单。

- **求购物品** 每张表只能填一件，最多 15 字，必填星空码。可附昵称、9 位 UID、米游社帖子链接或数字 ID。没有数量和价格栏。
- **寄售物品** 逐件列名称和明确数量。**格连商店** 只列商品名。**今日菜价** 只报页面当日预设作物及单价。这三类支持每表最多 60 组。
- **截图只由两个 Agent 直接查看**。不用 OCR 或网站识图，不上传截图到站点。看不清先问。公开前须逐表确认，填好网页后由独立只读 Agent 对照原始凭据与最终表单，不一致、缺少复核或已过期就停。
- 默认不保存星空码。本人指定后使用 `python scripts/starpost.py code set` 保存或更新，`code get` 脱敏查看，`code clear` 清除。私人草稿和配置都放在仓库外。

按[四类示例和复核操作](docs/posting.md)创建私有草稿，运行 `python scripts/starpost.py preview ../private/draft.json` 离线预览。实际网页填报另需 Chrome、Playwright 及可启动独立线程的宿主。请遵守[平台规则](https://xbgd.sanha2333.cn/legal)，不得发布广告、现实交易或未经同意的他人信息。

## 作为 Agent 技能使用

仓库名为 `petit-planet-helper`。为兼容原有安装，[SKILL.md](SKILL.md) 的技能标识仍为 `petit-planet-advisor`。在支持本地技能的客户端导入项目目录，保留脚本、示例和许可文件。若客户端要求目录名匹配标识，可在克隆时直接指定目录名，以下命令与前面的克隆命令二选一。

```bash
git clone https://github.com/AusertDream/petit-planet-helper.git petit-planet-advisor
```

> 云果，按 docs/garden.json 在禾夏做一座银杏水院。另存地图，告诉我每一步是否成功、哪些区块接近上限。

## 许可与署名

原创指令、Python 代码、文档文字及示例采用 [Apache-2.0](LICENSE) 宽松许可。打包的 [PetitMaker](https://github.com/Stry233/PetitMaker) 代码另受 [FSL-1.1-ALv2](licenses/PetitMaker-LICENSE.txt) 约束，限制竞争性商业用途。地图模板、角色、图片和外部站点内容另有权利归属。分发前请阅读 [NOTICE](NOTICE) 和[来源核对记录](docs/sources.md)。

Copyright © COGNOSPHERE. All Rights Reserved. Other properties and any right, title, and interest thereof and therein (intellectual property rights included) not derived from 《星布谷地》 belong to their respective owners.
