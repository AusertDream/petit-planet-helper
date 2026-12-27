# 云果小助手 · 安装与命令参考

[玩家首页](../README.md) · [English](guide-en.md)

命令从项目根目录运行。涉及公开发布时，先阅读[授权和独立复核流程](posting.md)。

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

![银杏树查询实测，宽高均为 1，负载为 300](images/catalog.png)

### 2. 挖水池、种树，再检查负载

[示例步骤](garden.json)先执行一次 `sink_pool`，再执行三次 `place_object`。输入保留在 `hexia.json`，成品另存为 `garden-map.json`。

```bash
node scripts/petitmaker_cli.js init --template hexia --out hexia.json
node scripts/petitmaker_cli.js batch --map hexia.json --calls-file docs/garden.json --out garden-map.json
node scripts/petitmaker_cli.js summary --map garden-map.json
```

本次 4 步全部成功。水域从 0 增至 63 格，没有区块达到负载上限的 80%。引擎会把未知负载计为 0，实际容量请以游戏为准。批处理即使有步骤失败也可能保存文件，记得检查 `failed` 和每步结果。

![禾夏规划结果，水域 63 格，区块上限 10000](images/summary.png)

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

- **百科**。游戏知识优先查 [Gameta 中文百科](https://gameta.gg/petit-planet/zh-hans/)。例如用 `python scripts/petit_helper.py wiki --section recipes --query 握鱼大手卷` 查菜谱，分类页信息不足时再用 `wiki-page --url <条目网址>` 查详情。仅在没有匹配条目或页面不可达时改查其他来源。两条命令直接读取 HTML，不访问 Gameta 的 `/api/`。按[服务条款第 3、4 节](https://gameta.gg/terms/)，自动访问及 AI 用途须先获相应书面许可。

## 从游戏截图或文字整理社区帖子

> “云果，看这张图，把我要寄售的物品和数量按好友分组。先给我预览，别发。”
>
> “我想求购迎春花抽纸盒，先帮我查有没有人也在求购。”

第二句先用 `python scripts/petit_helper.py wanted --query 迎春花抽纸盒` 查询。查询、起草和公开发布是三个不同操作。[星光小站发布页](https://xbgd.sanha2333.cn/submit)只发社区信息，不会在游戏内下单。

- **求购物品** 每张表只能填一件，最多 15 字，必填星空码。可附昵称、9 位 UID、米游社帖子链接或数字 ID。没有数量和价格栏。“资源需求”填物品名。组内 `confirm_only` 省略或为 `false` 时不勾选，星空码可能公开。仅在用户明确选择时填 `true`，按站方说明只向点过“确认收到”的那位报名者显示。授权前核对预览和勾选状态。
- **寄售物品** 逐件列名称和明确数量（1–99）。每组可填备注（`notes`，最多 40 个 UTF-16 单元），每件可填寄售价（`price`，整数 1–99,999,999）。未指定就省略。**格连商店** 只列商品名。**今日菜价** 只报页面当日预设作物及单价。这三类支持每表最多 60 组。格连和菜价使用“好友昵称”。

菜价预览每组可报 1–3 种作物，名称各 1–15 个基本汉字，整数单价 1–9999。网页须列明三种不同作物，各组同序同范围。只接受可见、可编辑、非必填的 number 栏，步长省略或为 1，标签与整数属性须一致且 1 ≤ min < max ≤ 9999。按原名核价，含端点，未报项留空，回读不符即停。
- **截图只由两个 Agent 直接查看**。不用 OCR 或网站识图，不上传截图到站点。看不清先问。公开前须逐表确认，填好网页后由独立只读 Agent 对照原始凭据与最终表单，不一致、缺少复核或已过期就停。
- 默认不保存星空码。本人指定后使用 `python scripts/starpost.py code set` 保存或更新，`code get` 脱敏查看，`code clear` 清除。私人草稿和配置都放在仓库外。

按[四类示例和复核操作](posting.md)创建私有草稿，运行 `python scripts/starpost.py preview ../private/draft.json` 离线预览。实际网页填报另需 Chrome、Playwright 及可启动独立线程的宿主。请遵守[平台规则](https://xbgd.sanha2333.cn/legal)，不得发布广告、现实交易或未经同意的他人信息。

## 作为 Agent 技能使用

仓库名为 `petit-planet-helper`。为兼容原有安装，[SKILL.md](../SKILL.md) 的技能标识仍为 `petit-planet-advisor`。在支持本地技能的客户端导入项目目录，保留脚本、示例和许可文件。若客户端要求目录名匹配标识，可在克隆时直接指定目录名，以下命令与前面的克隆命令二选一。

```bash
git clone https://github.com/AusertDream/petit-planet-helper.git petit-planet-advisor
```

> 云果，按 docs/garden.json 在禾夏做一座银杏水院。另存地图，告诉我每一步是否成功、哪些区块接近上限。
