# Install a skill in Gemini and use it in a notebook

The skill tells Gemini how to work. A notebook holds the sources it should use. Install the skill once in the intended Google account, then give each relevant notebook a short instruction to use it.

## 1. Prepare the file

For the grocery example, use the [ready-to-upload SKILL.md](recipe-basket/SKILL.md). On GitHub click **Download raw file** on the skill page. For another task, save a plain UTF-8 text file named `SKILL.md`. On Windows, check that the filename does not end in `.md.txt`. Start with this structure.

```markdown
---
name: recipe-basket
description: Use for cooking video links and requests to turn recipes into Finnish shopping lists.
---

# Recipe basket

Check the creator's title, link and ingredients. Keep original amounts.
Combine shared ingredients and subtract usable pantry quantities once.
Begin with "Basket check · Finland". Include Finnish ingredient names.
Distinguish historical prices from verified current stock.
If the video is inaccessible, ask for the caption. Never invent quantities.
Default to read-only. Never order or pay.
```

Use lowercase words separated by hyphens for the name. Make the description specific about when the skill should run. For a folder upload, put `SKILL.md` at its top level. Include only reviewed files the skill needs. Keep credentials, private links, receipts and personal records out of a shareable skill.

## 2. Install in Gemini

1. Sign in to the Google account that owns your notebook. Open [Gemini Skills](https://gemini.google.com/customize/skills), or use **Customize → Skills** in the sidebar.
2. Search for the skill's name. If it already exists, review it before creating another copy.
3. Choose **Create → Upload → files** and select `SKILL.md`. For the recipe example, that one file is enough.
4. Continue if prompted. Check the attachment list and click **Upload**.
5. In the editor, check **Name**, **Description** and **Instructions**. Look at the end of the instructions too, so you can catch a truncated import.
6. Click **Create**. Wait for **Skill created** and check that the skill appears in the list.

## 3. Use it in a notebook

Open the notebook in Gemini. Add the reference material it needs under **Sources** if missing. For a reproducible test, download [Recipe Price Index](Recipe-Price-Index.md) using the GitHub **Download raw file** button and add it as a notebook source. It contains fictional data. Keep it separate from real purchases. Keep changing data in sources so you can update it independently of the instructions.

Open the notebook's **⋮ → Notebook settings → Instructions**. Preserve existing instructions and append the following example. Save, reload and reopen settings to verify it persisted.

> For recipe links and grocery questions, use the recipe-basket skill when available. Use the Recipe Price Index and newer verified notebook records. Verify new video IDs, creators and titles against the linked page. If you cannot verify the ingredients, ask for the caption. Label historical prices and live availability separately. Only count confirmed purchases. Default to read-only and never check out.

This is a preference. To explicitly select the skill, type `@recipe` in the notebook chat and choose **recipe-basket** under **Skills**. Look for its name in the composer before sending.

## 4. Verify three things separately

| Test | What to send | What to check |
|---|---|---|
| Explicit skill | Select the skill with @, then ask “I need 100 g oats and one apple. I have 40 g oats. What remains?” | Gemini shows the skill in use. The answer starts with “Basket check · Finland” and calls for 60 g oats and one apple. |
| Notebook sources | “Use only this notebook. Combine the two YouTube recipes from scratch. Show historical K-Ruoka packs, total and confirmed orders. Exclude the Facebook example.” | With the sample source, expect 4 apples, 500 g oats, €3.20 and zero orders. Check the citation opens Recipe Price Index. With different data, compare against your own source. |
| Automatic selection | In a fresh notebook chat paste only https://www.youtube.com/watch?v=4hMfOmqD720 | Check that Gemini invokes the skill and identifies Tasty's peanut butter cookies, with 1 cup peanut butter, ½ cup sugar and 1 egg. Verify the final answer against the creator's description. |

These are read-only checks. They do not verify live retailer access, cart editing, local file writes or scheduling.

## Facebook Reel fallback

In a direct-link test, Gemini selected the skill but could not read the Facebook Reel. The same Reel opened in a signed-in browser. Access can vary by video and account.

If that happens, attach screenshots showing the ingredients and amounts or paste the relevant transcript. Keep the original URL with the evidence so the recipe remains identifiable. A single picture of the finished dish is rarely enough. Try this follow-up in the same chat.

> Use the attached ingredient frames or transcript for the linked Reel. Keep the original units. Mark any ingredient or quantity you cannot verify. Produce a Finnish checklist for one batch, keep estimates separate and leave the basket unchanged.

## Troubleshooting

- **Skill missing from @** — Check the Google account, confirm creation on the Skills page and reload the notebook. Select the menu result instead of leaving plain text in the composer.
- **Wrong recipe** — Check the exact link and creator. If needed, paste the description. Never use an unrelated recipe from earlier chats as a substitute.
- **Wrong prices or order counts** — Inspect the cited notebook source and its date. Replace stale data with a reviewed export. An uploaded snapshot does not automatically track a local ledger.
- **No live access** — Request a checklist and clearly labelled unknowns. Installing instructions alone does not grant account access.

## Reusable request for a browser assistant

> Install the attached SKILL.md in my signed-in Gemini account through Customize → Skills. Check for an existing match first and preserve unrelated settings. Verify the imported fields and saved skill. In my designated notebook, preserve current instructions and add a short instruction to use the skill for relevant requests. Reload to verify. Run one explicit @ test, one source-grounded test and one fresh prompt without @. Report which passed, link the test chats and flag any missing access. Keep tests read-only outside Gemini.

For supported file formats and current upload requirements, see [Google's Gemini Skills guide](https://support.google.com/gemini/answer/17094296?hl=en).
