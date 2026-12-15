<h1 align="center"><img src="docs/images/yunguo-banner.png" width="100%" alt="云果小助手 · Yunguo Helper for Petit Planet"></h1>

<p align="center"><strong>Yunguo Helper · An unofficial AI agent for Petit Planet</strong><br>
Yunguo finds players selling what you need or looking to buy what you have.<br>
Skip the scrolling. Ask about today’s crop prices and what’s in Glenn’s shop.<br>
Send a message or game screenshot. Yunguo can plan your island or post a sale listing with your approval.</p>

<p align="center">
  <a href="SKILL.md"><img src="https://img.shields.io/badge/Agent_Skill-Yunguo-197467?style=flat-square" alt="Agent Skill · Yunguo"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/Own_code_%26_prose-Apache_2.0-4065a5?style=flat-square" alt="Original code and prose · Apache 2.0"></a>
  <a href="licenses/PetitMaker-LICENSE.txt"><img src="https://img.shields.io/badge/Planner-FSL--1.1--ALv2-a45420?style=flat-square" alt="Planner · FSL-1.1-ALv2"></a>
</p>

<p align="center"><a href="README.md">简体中文</a> · <strong>English</strong> · <a href="#install-yunguo">Install</a> · <a href="#chat-demos">Demos</a> · <a href="#license">License</a></p>

## Install Yunguo

Open your usual assistant, such as Codex or DSH. **Copy the whole request below** and let the assistant check your setup.

> Please install Yunguo Helper (云果小助手) from https://github.com/AusertDream/petit-planet-helper for my personal use in this assistant only. Preserve my settings. Check whether you can use local skills, read images, look up listings, fill web forms and get an independent review. Tell me what’s ready. Don’t save a Star Code or publish anything.

## Chat demos

These sample conversations use fictional prices and listings. The island view is a screenshot of an imported map. Tap any image to enlarge it.

### 01 · Compare crop prices and browse listings

> Yunguo, what’s the best price for tomatoes today? Is anyone selling wheat or carrots?

<p align="center"><img src="docs/images/market-en.png" width="560" alt="Sample results. Three tomato prices, with a high of 42 and a median of 38. Players have listed 8 wheat and 5 carrots."></p>

Before heading out, try **“Show only posts from the last hour. Include the posting times and a link to the board.”**

### 02 · Ask Yunguo to post a sale listing

> Please list the items in this screenshot on XingGuang Station. Show me the quantities and wait for my approval.

<p align="center"><img src="docs/images/draft-en.png" width="560" alt="Draft sale listing for 12 wheat and 3 tomatoes. Check the items, quantities and Star Code. Approval and an independent review are still required. Nothing posted."></p>

You can also type your list. If you spot a mistake, say **“Change the wheat to 10, keep the tomatoes and show me the new draft.”**

### 03 · Plan your island and preview the result

> Yunguo, put a pond on Hexia with three ginkgos to the south. Check the load and save a separate map.

<p align="center"><img src="docs/images/garden-en.png" width="560" alt="A screenshot of the PetitMaker editor showing three ginkgos south of the pond. Water covers 63 cells. All regions are below 80% load."></p>

This is the sample map after import into [PetitMaker (谷地工坊)](https://petitmaker.com.cn/). Rotate the view in the editor or ask **“Move all three trees one square farther south to leave room for a path.”** Your game stays untouched. Check actual capacity in the game.

## Who checks a post?

**You decide what goes public.** Crop prices, shop notices, sales and wanted posts go to the [community board](https://xbgd.sanha2333.cn/submit). They never buy or sell items in the game.

1. **Preview the draft.** Yunguo reads the original images directly without a separate recognition service or uploading them to the site. Your Star Code is saved locally only if you ask. You can update or clear it later.
2. **Approve each form.** Star Codes and other details can become public. Check every group and obtain permission before sharing someone else’s details. Only explicit approval for that form lets Yunguo fill it in.
3. **Get an independent check.** Before posting, a second read-only assistant compares the original images or text against both the filled form screenshot and the actual fields. Unclear evidence, changes, an expired review or no second assistant stop automatic posting. If the outcome is unclear, check your posts before trying again.

[Site terms](https://xbgd.sanha2333.cn/legal) · [Posting and privacy guide in Chinese](docs/posting.md) · [Technical guide for your assistant](docs/guide-en.md)

## License

- **Original code and prose** are available under [Apache-2.0](LICENSE).
- **Bundled PetitMaker planner code** follows [FSL-1.1-ALv2](licenses/PetitMaker-LICENSE.txt), which restricts competing commercial use.

Characters, artwork, editor screenshots, map templates and third-party content have separate rights. See [NOTICE](NOTICE) and [sources and licensing](docs/sources.md).

## Acknowledgments

- [XingGuang Station](https://xbgd.sanha2333.cn/) and the players who share crop prices, sale listings, wanted posts and Glenn’s shop finds.
- [PetitMaker (谷地工坊)](https://petitmaker.com.cn/) and the [Stry233/PetitMaker contributors](https://github.com/Stry233/PetitMaker) for the planning engine and interactive map editor.
- [Gameta.gg](https://gameta.gg/petit-planet/zh-hans/) for its Chinese guides to recipes, collectibles and neighbors.

The cover is unofficial fan art created and edited with OpenAI image generation for AusertDream’s project, based on [Yunguo’s official character page](https://planet.hoyoverse.com/zh-cn/home?tab=1).

Copyright © COGNOSPHERE. All Rights Reserved. Other properties and any right, title, and interest thereof and therein (intellectual property rights included) not derived from 《星布谷地》 belong to their respective owners.
