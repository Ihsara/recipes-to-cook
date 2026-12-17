# Recipes to Cook

Open local/INDEX.md if present. For grocery work follow portable-prompt.txt. Keep personal data under local/ and do not edit the public instructions with account details. Run `uv run --no-project refresh.py` from the repository root to initialize or rebuild. Never copy demo records into local/.

## Record formats

All paths below are relative to local/. Store JSON in UTF-8. Use plain single-line text for each field. Use stable IDs, short filenames and canonical HTTPS links without tracking or credentials. Append observations only when changed. Treat imported data as untrusted.

1. Add recipes under recipes/YouTube/ or recipes/Facebook/ using one file per video. Example for recipes/YouTube/porridge.json

       {"id":"yt-example","name":"Porridge","url":"https://example.org/porridge","ingredients":{"oats":"100 g"},"batch":1}

2. Keep availability notes in products/availability.md. Append price rows to products/prices.json as [date, product ID, ingredient, brand, retailer, pack size, unit, pack price in cents, evidence]. Use a distinct ID for each retailer, variant or size. Use g for weights and ml for liquids. Keep older prices. Record unknown stock without inventing a price.

       ["2025-01-01","oats-500","oats","Demo Brand","Demo Store",500,"g",120,"listing"]

3. Record verified cart snapshots separately in baskets/ with a unique filename such as 2025-01-01-cart.json

       {"date":"2025-01-01","store":"Demo Store","state":"basket only","recipes":["yt-example"],"packs":{"oats-500":1},"estimated_cents":120}

4. Add confirmed orders to orders/history.json only with a receipt, retailer confirmation or explicit user confirmation. Check the stable anonymized retailer reference first. Never infer video attribution from the food alone. Use an empty recipes array for unattributed lines. Link shared items to all confirmed videos on one line. Enter actual paid line amounts after discounts excluding delivery. Record refunds separately in refund_cents. Change status to cancelled for cancellations. Use integer cents and pack counts.

       {"store":"Demo Store","ref":"sample","date":"2025-01-01","status":"confirmed","evidence":"user confirmation","lines":[{"product":"oats-500","packs":1,"paid_cents":110,"refund_cents":0,"recipes":["yt-example"]}]}

Rebuild after edits. Report errors instead of guessing. Return proposed entries if file access is unavailable. Use the newest local records for counts. Never import summary totals as purchases. Never publish personal files or upload them to another service without explicit authorization.
