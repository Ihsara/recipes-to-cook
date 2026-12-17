# Recipes to Cook

Turn a recipe video into a Finnish grocery checklist. Keep a local record of what you actually ordered, how often you made purchases for a recipe, and how prices changed by brand.

## Install in Gemini

Follow the [Gemini installation guide](Gemini/Install-a-Gemini-skill.md). Upload the [Gemini skill](Gemini/recipe-basket/SKILL.md) under **Customize → Skills**. Add the [fictional price index](Gemini/Recipe-Price-Index.md) separately as a notebook source to try the tests.

## Try it in a chat

Copy [the portable prompt](portable-prompt.txt) into your assistant, then paste a YouTube link, Facebook Reel or ingredient list. For a first test, try this request.

> One batch uses 100 g oats and one apple. I have 40 g oats. Give me a Finnish shopping list and show what still needs checking. Don't change a basket.

Expect 60 g of oats (*kaurahiutaleet*) and one apple (*omena*). The pack you buy can be larger. A useful answer separates the amount needed from the amount sold.

For ongoing use, add the prompt to a private ChatGPT or Claude project or a Gemini notebook. In Antigravity IDE, open this folder. For a skill-capable assistant, use [recipe-basket/SKILL.md](recipe-basket/SKILL.md). Keep your own list links in private settings.

The assistant needs appropriate access to read private playlists, inspect K-Ruoka, S-kaupat, Wolt or Lidl Finland, or prepare a basket. If access is missing, paste the description and use the checklist. The Python tool only reads local records and builds a report. It has no retailer integration, scheduled jobs or checkout code.

## Try the tracker

From the downloaded repository folder, use Python 3.10+ and [uv](https://docs.astral.sh/uv/). The tracker uses the standard library.

```sh
uv run --no-project refresh.py --demo
uv run --no-project refresh.py
uv run --no-project -m unittest -v
```

Open `demo/INDEX.md` for two fictional videos sharing one order. Open `local/INDEX.md` for your own empty library. Follow [the record examples](AGENTS.md) to add a recipe, a price observation, a basket or a confirmed order. Run the second command again after edits.

| Question | Where to look |
|---|---|
| How many orders came from a video? | Recipes by platform, linked by video ID |
| Which brand cost less per kilogram? | Reference prices by ingredient and date |
| How much did I pay? | Purchases by brand and product, net of refunds |
| Did I order this or just add it? | Confirmed orders and basket snapshots are separate |

An order shared by two videos counts once overall and once under each video. Cancelled orders are excluded. Refunds reduce spending while preserving the original order count. Keep identifiers stable across imports.

## Keep records private

Store personal data only in `local/`. Git ignores that folder and `demo/` by default. This is not encryption. Never force-add your records, paste credentials into prompts or share a ZIP of your working folder. Share the public repository link instead. Review any generated report before uploading it elsewhere. Private projects and notebook copies do not synchronize automatically.
