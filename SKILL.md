---
name: petit-planet-advisor
description: All-in-one personal advisor, live market helper, and headless planet planner for Petit Planet (星布谷地) without requiring Miyoushe login or paid API keys. Use whenever the user asks about Petit Planet game knowledge (recipes, fish, bugs, shore creatures, crops, flower breeding, neighbors, furniture, clothes, redeem codes, island building rules), live community market data (daily vegetable prices, Glenn shop items, consignment, wanted listings, featured flower seeds, star codes), or island/planet planning (designing terrain, rivers, terraces, buildings, decorating zones, checking load limits, exporting valid PetitMaker .json map saves, and automatically opening https://petitmaker.com.cn/ to import the .json for the user when browser automation is available).
---
# Petit Planet Advisor

All-in-one zero-login assistant for Petit Planet (星布谷地). Combines three public pillars:

- **Live Market & Community Helper** via XingGuang Station (`xbgd.sanha2333.cn`)
- **Structured Game Encyclopedia** via Gameta.gg Chinese Wiki (`gameta.gg/petit-planet/zh-hans/`)
- **Headless Planet Planner** powered by PetitMaker (`Stry233/PetitMaker`) core rule engine, 36 map-building tools, and native `.json` map save codec (no API key required; works directly under any Agent subscription). Visual viewing and 2D/3D editing happen directly on the official PetitMaker website (`https://petitmaker.com.cn/`).

## When to Use

- The user asks any in-game knowledge question (recipes, fish, bugs, shore creatures, crops, flower breeding, neighbor preferences, furniture, clothes, materials, redeem codes, or starsea maps).
- The user wants to check live market data: daily vegetable prices (今日菜价), Glenn shop listings (格连商店), consignment items (寄售), wanted listings (求购), or featured flower seeds (特色花卉).
- The user wants to plan, terraform, decorate, audit, or modify a Petit Planet island/planet layout, export a valid `.json` save file, and open/import it directly into `https://petitmaker.com.cn/`.

## 1. Wiki & Live Market Routing (`scripts/petit_helper.py`)

Uses Python 3 standard library only (zero third-party dependencies).

1. **Live Market and Community Info (XingGuang Station)**

   - Vegetable prices: `python3 scripts/petit_helper.py veg --crop <作物名> --limit 60`
   - Glenn shop: `python3 scripts/petit_helper.py shop --query <关键词>`
   - Consignment: `python3 scripts/petit_helper.py consignment --query <关键词>`
   - Wanted items: `python3 scripts/petit_helper.py wanted --query <关键词>`
   - Featured flower seeds: `python3 scripts/petit_helper.py flowers --query <花名>`
   - Community Q&A: `python3 scripts/petit_helper.py qa --query <关键词>`
   - Standard item name lookup: `python3 scripts/petit_helper.py catalog --query <关键词>`

2. **Game Encyclopedia (Gameta.gg zh-hans)**

   - Query category list page first: `python3 scripts/petit_helper.py wiki --section <section> --query <关键词>`
   - Add `--verify-links` when you want to check which individual detail pages currently return HTTP 200 before linking them: `python3 scripts/petit_helper.py wiki --section <section> --query <关键词> --verify-links`
   - Available sections: `recipes`, `fish`, `bugs`, `shore-creatures`, `crops`, `flowers`, `furniture`, `clothes`, `outfits`, `materials`, `neighbors`, `trees`, `codes`, `guides`, `events`, `starsea-map`, `luca-arbor`, `greenmarket`.
   - Category list pages already contain inline stats, ingredients, and prices. Only call `python3 scripts/petit_helper.py wiki-page --url <entry_url>` when extra detail is needed.

3. **PetitMaker Changelog & Quick JSON Inspection**

   - Latest building-rule updates: `python3 scripts/petit_helper.py petitmaker`
   - Quick inspect of a user-uploaded map JSON: `python3 scripts/petit_helper.py petitmaker --inspect-map <path.json>`

## 2. Headless Planet Planner (`scripts/petitmaker_cli.js`)

Requires Node.js 18+ (zero external npm packages; self-contained single-file bundle). Runs PetitMaker's real TypeScript terrain engine, 16x16 regional load-limit enforcer (10,000/region), and rule validator (`V-ZONE-01`, `V-MTN-02`, `V-PLACE-BLOCK`, `V-PLACE-OVERLAP`, etc.).

### Core Subcommands

- **List official island templates** (`hexia` 禾夏, `tafa` 塔法):

  `node scripts/petitmaker_cli.js templates`

- **Initialize a fresh map save** (or start from a user-uploaded `.json` file directly):

  `node scripts/petitmaker_cli.js init --template hexia --out planet_plan.json`

- **Inspect map bounds, terrain stats, and regional load usage**:

  `node scripts/petitmaker_cli.js summary --map planet_plan.json`

- **Search PetitMaker item catalog** (exact `catalogId`, Chinese name, footprint size, and load value):

  `node scripts/petitmaker_cli.js catalog --query <关键词> --limit 20`

- **List all 36 map tools or inspect one tool's JSON Schema**:

  `node scripts/petitmaker_cli.js tools`
  `node scripts/petitmaker_cli.js tools --name sculpt_terrace`

- **Execute a single tool call**:

  `node scripts/petitmaker_cli.js call --map planet_plan.json --tool find_flat_areas --args '{"minWidth": 10, "minHeight": 10}'`

- **Execute a multi-step build batch** (recommended for efficiency; saves after running all steps and reports per-step rule feedback):

  `node scripts/petitmaker_cli.js batch --map planet_plan.json --calls-file plan_steps.json`

### Recommended Planet Planning Workflow

1. **Bootstrap & Survey**: Run `init` (if starting fresh) and `summary` to get buildable grass bounds and existing landmarks. Avoid locked landmarks (such as the Neighbor Center).
2. **Load Official Design Playbooks (Optional but High-Value)**: PetitMaker bundles proven design playbooks accessible via `call --tool list_skills` and `call --tool load_skill --args '{"name": "plan-island"}'` (available playbooks include `plan-island`, `terrain-shaping`, `pro-terraforming`, `layout-patterns`, `furnishing`, `region-kinds`, `neighbors`). Load the relevant playbook before designing complex waterfalls, villages, or full-island layouts.
3. **Check Catalog IDs & Tool Schemas**: Never guess `catalogId` strings or tool argument names. Query `catalog --query ...` for exact IDs/load values and `tools --name ...` when unsure of a tool's parameters.
4. **Build in Batches & Self-Correct**:

   - First shape major terrain and water (`sculpt_terrace`, `sculpt_wall`, `sink_pool`, `carve_river`, `paint_terrain`).
   - Next place buildings, ramps, bridges, and roads (`find_flat_areas`, `find_ramp_sites`, `find_bridge_sites`, `place_object`, `build_road`, `lay_route`).
   - Finally decorate with flora and furniture (`place_set`, `scatter_objects`, `mirror_area`).
   - If any step returns a rule rejection (such as `[V-PLACE-BLOCK]`, `[V-MTN-02]`, `[V-ZONE-01]`, or regional load overflow), read the returned hint, adjust coordinates or layout, and re-run.

5. **Quality Audit, Export & Auto-Import on Official PetitMaker (`https://petitmaker.com.cn/`)**:

   - Run `call --map planet_plan.json --tool evaluate_map` to get the 7-dimension quality scorecard (`connectivity`, `terrainInterest`, `water`, `buildings`, `decoration`, `roads`, `silhouette`) and fix disconnected areas (add ramps/bridges).
   - **Do NOT build custom local HTML previewers or self-host the PetitMaker frontend** (respecting the upstream FSL-1.1-ALv2 license and ensuring the user always views authentic game textures and 3D models on the official site).
   - **Auto-open & import on `https://petitmaker.com.cn/` for the user**:
     - Whenever a **local browser automation tool** (such as Playwright, Puppeteer, Chrome DevTools MCP, or a user-visible browser agent with local file access) is available:
       1. Open `https://petitmaker.com.cn/` in the user's browser window.
       2. Open the Import dialog / locate the JSON `<input type="file">` element and upload the generated `.json` file directly.
       3. Confirm the import preview prompt so the official 2D/3D textured map is immediately loaded and ready for the user to inspect and edit.
     - If running in an **isolated cloud sandbox** where browser automation cannot attach to the user's local browser or read sandbox files directly, deliver the `.json` file cleanly with `https://petitmaker.com.cn/` and let the user know they can drag-and-drop it into the site (or run the skill locally to enable one-step auto-import).

## 3. Mandatory Verifiable Source Links & Response Guidelines

Whenever presenting **any** market data, wiki data, or planet plan to the user, **ALWAYS include clickable, verified, user-accessible source links** so the user can verify and act on the data directly:

- **XingGuang Station (`veg`, `shop`, `consignment`, `wanted`, `flowers`, `qa`)**:
  - Always include the accessible homepage/board link `https://xbgd.sanha2333.cn/` (from `verify_url`) so the user can open the board and search by crop name, item name, or `star_code`.
  - **Never** fabricate or link guessed SPA deep routes such as `https://xbgd.sanha2333.cn/ticket/<id>`; vegetable and shop listings are viewed inside the SPA board and do not have standalone `/ticket/<id>` pages.
  - For vegetable prices, report highest price, median price, and top 3-5 offers with `star_code` (星空码), likes count, and timestamp. Always note the **12:00 and 20:00 (UTC+8)** daily reset window and warn if a high price has 0 likes (UGC noise).
  - For Glenn shop, consignment, or wanted listings, group active matches with item name, quantity, `star_code`, and posting time.

- **Gameta.gg Wiki (`wiki`, `wiki-page`)**:
  - Always include the stable, HTTP-200 category list URL (`verify_url`, such as `https://gameta.gg/petit-planet/zh-hans/recipes/` or `https://gameta.gg/petit-planet/zh-hans/fish/`), which already displays all inline stats and ingredients.
  - **Never** output unverified individual Gameta detail URLs, because Gameta.gg edge SSR returns HTTP 500 on some Chinese detail pages. Only attach an individual detail URL if `--verify-links` returned `reachable: true` (or `wiki-page` succeeded with HTTP 200) in the current turn.
  - Never guess game stats, recipes, or prices from memory; verify against Gameta.gg output first.

- **PetitMaker Planet Planning**:
  - Always include `https://petitmaker.com.cn/` alongside the exported `.json` file (and confirm once auto-imported into the official site when browser automation is available), and summarize the template used, key zones built, `evaluate_map` scorecard, and regional load status.

## Gotchas & Attribution

- **Respect `robots.txt` and rate limits**: Never call `/api/` endpoints on `gameta.gg` (use HTML pages only). Keep XingGuang Station API requests polite and low-frequency.
- **No Miyoushe login**: Never ask for Miyoushe cookies or credentials. Explain clearly that this zero-login skill handles public wikis, community market data, and headless planet planning.
- **Verify item names**: If a market search returns empty, run `petit_helper.py catalog --query <关键词>` to confirm exact in-game item names.
- **Headless CLI scope**: Browser-only UI actions (`view_map`, `list_app_actions`, `run_app_action`, `run_script`) are intentionally disabled in `petitmaker_cli.js`; use `batch` and `summary`/`inspect_region` instead.
- **Open-Source Attribution**: `scripts/petitmaker_cli.js` bundles the headless core engine from [Stry233/PetitMaker](https://github.com/Stry233/PetitMaker) under the **FSL-1.1-ALv2** license (non-competing use permitted; all visual previewing and 2D/3D editing are performed directly on the official site `https://petitmaker.com.cn/`).
