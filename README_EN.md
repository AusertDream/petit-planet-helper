# 云果小助手 · Yunguo Helper for Petit Planet

[简体中文](README.md) · English · [Sources and licenses](docs/sources.md)

Want a pond with three ginkgo trees on Hexia? Check the footprint and load of each tree, then save the design to a separate map file. You can also look up community prices and listings.

![Yunguo wearing a headset and sketching an island plan in an orchard](docs/images/yunguo.png)

Unofficial community tool. The cover is AI-generated fan art made with OpenAI for this project, based on the [official character page](https://planet.hoyoverse.com/zh-cn/home?tab=1). [Credits and rights](NOTICE)

## Try a local plan

Use Git and Node.js 18+. Tested with Node.js 24.18.0. The examples need no npm packages, game login or API key. Start in a fresh directory because the commands overwrite existing output files.

```bash
git clone https://github.com/AusertDream/petit-planet-helper.git
cd petit-planet-helper
```

### 1. Look up a ginkgo tree

```bash
node scripts/petitmaker_cli.js catalog --query 银杏 --limit 1
```

The first result is `tree-ginkgo`. It occupies one cell and adds 300 load. The plan below uses that ID. Omit `--limit 1` to see the sapling as well.

![Catalog output for tree-ginkgo, width 1, height 1, load 300](docs/images/catalog.png)

### 2. Build the pond, plant the trees and check the load

The [example plan](docs/garden.json) runs `sink_pool` once and `place_object` three times. The original stays in `hexia.json` and the result goes to `garden-map.json`.

```bash
node scripts/petitmaker_cli.js init --template hexia --out hexia.json
node scripts/petitmaker_cli.js batch --map hexia.json --calls-file docs/garden.json --out garden-map.json
node scripts/petitmaker_cli.js summary --map garden-map.json
```

All four steps succeeded. Water increased from 0 to 63 cells and no region reached 80% of its limit. Unknown loads count as zero, so check capacity in the game. A batch can save partial results. Review `failed` and each step before using the file.

![Hexia summary showing 63 water cells and a regional load limit of 10,000](docs/images/summary.png)

Both screenshots show the actual stdout of the catalog and summary commands in a local viewer. To see the design in 2D or 3D, import the result into the [PetitMaker community editor](https://petitmaker.com.cn/). These commands do not upload your map or change the game.

### 3. Explore templates and review the map

Choose Hexia (`hexia`) or Taffeh (`tafa`). This build lists 36 tools. A single call can also write to disk, so this example uses `--out` to preserve the input.

```bash
node scripts/petitmaker_cli.js templates
node scripts/petitmaker_cli.js tools
node scripts/petitmaker_cli.js tools --name sink_pool
node scripts/petitmaker_cli.js call --map garden-map.json --tool evaluate_map --out reviewed.json
```

## Market and reference lookups

Use Python 3.10+ with its standard library, tested on 3.13.9. Substitute `python3` if needed. The first command searches [XingGuang Station](https://xbgd.sanha2333.cn/) for wheat (小麦), the second shows price query options and the third inspects your map offline.

```bash
python scripts/petit_helper.py catalog --query 小麦
python scripts/petit_helper.py veg --help
python scripts/petit_helper.py petitmaker --inspect-map garden-map.json
```

- **Market.** Use `veg` for prices, `shop` for Glenn’s shop, `consignment` for sales and `wanted` for requests. Check user reports on demand. Listings can expire. Follow the [site terms](https://xbgd.sanha2333.cn/legal) and avoid republishing posts or player identifiers.

- **Wiki.** Open the [Chinese Gameta wiki](https://gameta.gg/petit-planet/zh-hans/) manually. [Sections 3–4](https://gameta.gg/terms/) require prior written permission for automation and AI use. By default, `wiki` and `wiki-page` make no requests. The `--gameta-permission` flag only records your confirmation for that invocation. It grants no rights.

## Use with an agent

The repository is `petit-planet-helper`. Its [SKILL.md](SKILL.md) identifier remains `petit-planet-advisor` for existing installations. Import the project directory into a compatible client, keeping scripts, examples and license files together. If the folder must match the identifier, use this alternative clone command instead of the first one.

```bash
git clone https://github.com/AusertDream/petit-planet-helper.git petit-planet-advisor
```

> 云果小助手, use docs/garden.json to build a ginkgo garden on Hexia. Save a new copy, check each step and report any regions nearing their load limit.

## Licensing and credits

Original instructions, Python code, prose and examples use the permissive [Apache-2.0](LICENSE). Bundled [PetitMaker](https://github.com/Stry233/PetitMaker) code is subject to [FSL-1.1-ALv2](licenses/PetitMaker-LICENSE.txt), which restricts competing commercial use. Templates, characters, images and external content have separate rights. Read [NOTICE](NOTICE) and the [provenance review](docs/sources.md) before redistributing.

Copyright © COGNOSPHERE. All Rights Reserved. Other properties and any right, title, and interest thereof and therein (intellectual property rights included) not derived from 《星布谷地》 belong to their respective owners.
