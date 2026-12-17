"""Rebuild the portable index without modifying any source records."""
import argparse
import json
import re
from urllib.parse import urlsplit
from collections import defaultdict
from datetime import date
from pathlib import Path


def check_text(value):
    if isinstance(value, dict):
        for key, item in value.items():
            check_text(key)
            check_text(item)
    elif isinstance(value, list):
        for item in value:
            check_text(item)
    elif isinstance(value, str) and re.search(r"[\x00-\x1f<>\[\]|\\]", value):
        raise ValueError("Use plain single-line text for index fields")


def read(path):
    record = json.loads(path.read_text(encoding="utf-8-sig"))
    check_text(record)
    return record


def count(n, label='order'):
    return f"{n} {label}" + ('' if n == 1 else 's')


def money(cents):
    return f"€{cents / 100:.2f}"


def build(root):
    recipes, products, seen = {}, {}, set()
    videos, brands, items, prices = (defaultdict(set) for _ in range(4))
    amounts, packs = defaultdict(int), defaultdict(int)
    history, quotes = [], []
    for path in sorted((root / "recipes").glob("*/*.json")):
        r = read(path)
        if not re.fullmatch(r"[\w .-]+/[\w .-]+\.json", path.relative_to(root / "recipes").as_posix()):
            raise ValueError("Use simple platform and recipe filenames")
        url = urlsplit(r["url"])
        if url.scheme != "https" or not url.hostname or re.search(r"[()\s]", r["url"]):
            raise ValueError("Use a canonical HTTPS source URL")
        if r["id"] in recipes:
            raise ValueError("Duplicate video ID")
        recipes[r["id"]] = (path.relative_to(root), r)
    for day, pid, food, brand, store, size, unit, cents, note in read(root / "products/prices.json"):
        key = (food, brand, store, size, unit)
        if products.setdefault(pid, key) != key or size <= 0 or type(cents) is not int or cents < 0:
            raise ValueError(f"Check product identity or price for {pid}")
        scale, label = {"g": (1000, "kg"), "ml": (1000, "L")}.get(unit, (1, unit))
        quotes.append((food, brand, day, f"| {food} | {brand} · {pid} | {store} | {size} {unit} | {money(cents)} | {money(cents*scale/size)}/{label} | {day} · {note} |"))
    total = 0
    for o in read(root / "orders/history.json"):
        oid = (o["store"].strip().casefold(), o["ref"].strip().casefold())
        if oid in seen or not all(oid):
            raise ValueError("Duplicate or missing order reference")
        seen.add(oid)
        if o["status"] == "cancelled":
            continue
        if o["status"] != "confirmed" or not o["evidence"].strip() or not o["lines"]:
            raise ValueError("A confirmed order requires evidence and lines")
        subtotal = 0
        for line in o["lines"]:
            pid = line["product"]
            brand = products[pid][1]
            paid, refund, qty = line["paid_cents"], line.get("refund_cents", 0), line["packs"]
            if any(type(x) is not int for x in (paid, refund, qty)):
                raise ValueError("Use integer cents and pack counts")
            if not (0 <= refund <= paid and qty > 0) or not set(line["recipes"]) <= recipes.keys():
                raise ValueError("Invalid line or unknown recipe")
            for rid in line["recipes"]:
                videos[rid].add(oid)
            brands[brand].add(oid)
            items[pid].add(oid)
            prices[pid].add(paid / qty)
            packs[pid] += qty
            amounts[pid] += paid - refund
            subtotal += paid - refund
        total += subtotal
        history.append(f"- {o['date']} · {o['store']} · {o['ref']} · {money(subtotal)}")
    out = ["# Recipes to Cook", "", f"Updated {date.today()} · **{count(len(history), 'confirmed order')}** · **{money(total)} net product spend** · {count(len(recipes), 'recipe')}",
           "", "Recorded history only. A basket is not an order. Shared orders appear under each linked video but count once overall.",
           "", "[Availability and product links](products/availability.md) · [Order ledger](orders/history.json) · [How to update](../AGENTS.md)",
           "", "## 1. Recipes by platform"]
    for platform in sorted({p.parent.name for p, _ in recipes.values()}):
        out += ["", f"### {platform}", ""]
        for rid, (p, r) in recipes.items():
            if p.parent.name == platform:
                ingredients = ", ".join(f"{key} — {val}" for key, val in r["ingredients"].items())
                out += [f"- [{r['name']}]({r['url']}) · [{rid}]({p.as_posix().replace(' ', '%20')}) · **{count(len(videos[rid]))}**", f"  - {ingredients}"]
    out += ["", "## 2. Reference prices by ingredient", "", "Observed prices only. Compare like variants and units. See availability for stock limitations.",
            "", "| Ingredient | Brand · ID | Store | Pack | Price | Unit cost | Date · evidence |", "|---|---|---|---:|---:|---:|---|"]
    out.extend(row for *_, row in sorted(quotes))
    out += ["", "## 3. Purchases by brand and product", "", "Counts include confirmed orders even if refunded. Spend excludes refunds and delivery. Pack prices are before refunds.", ""]
    for brand in sorted({key[1] for key in products.values()}):
        out.append(f"- **{brand}** · {count(len(brands[brand]))}")
        for pid, (food, b, store, size, unit) in products.items():
            if b == brand:
                span = f"{money(min(prices[pid]))}–{money(max(prices[pid]))}" if prices[pid] else "no paid price"
                out.append(f"  - {pid} · {food} · {count(len(items[pid]))} · {count(packs[pid], 'pack')} · {money(amounts[pid])} net · {span}")
    out += ["", "## 4. Confirmed orders", ""] + (sorted(history, reverse=True) or ["No confirmed orders recorded."])
    out += ["", "## 5. Basket snapshots", ""]
    for p in sorted((root / "baskets").glob("*.json"), reverse=True):
        if not re.fullmatch(r"[\w.-]+\.json", p.name):
            raise ValueError("Use simple basket filenames without spaces")
        cart = read(p)
        out.append(f"- [{cart['date']} · {cart['store']}]({p.relative_to(root).as_posix()}) · {money(cart['estimated_cents'])} estimated · {cart['state']}")
    return "\n".join(out) + "\n"


def initialize(root, demo=False):
    root.mkdir(exist_ok=False)
    for folder in ("recipes/YouTube", "recipes/Facebook", "products", "orders", "baskets"):
        (root / folder).mkdir(parents=True)
    (root / "products/availability.md").write_text("# Availability\n", encoding="utf-8")
    prices, orders = [], []
    if demo:
        for platform, slug in [("YouTube", "porridge"), ("Facebook", "oatcakes")]:
            recipe = dict(id=slug, name=slug.title(), url=f"https://example.org/{slug}",
                          ingredients={"oats": "100 g"}, batch=1)
            (root / "recipes" / platform / f"{slug}.json").write_text(
                json.dumps(recipe, indent=2), encoding="utf-8")
        prices = [["2025-01-01", "oats-500", "oats", "Demo Brand", "Demo Store", 500, "g", 120, "fictional"]]
        orders = [dict(store="Demo Store", ref="demo-1", date="2025-01-02", status="confirmed",
                       evidence="fictional example", lines=[dict(product="oats-500", packs=1,
                       paid_cents=110, refund_cents=0, recipes=["porridge", "oatcakes"])])]
    for name, data in [("products/prices.json", prices), ("orders/history.json", orders)]:
        (root / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Use a separate fictional dataset")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent / ("demo" if args.demo else "local")
    if not root.exists():
        initialize(root, args.demo)
    report = build(root)
    tmp = root / "INDEX.md.tmp"
    tmp.write_text(report, encoding="utf-8")
    tmp.replace(root / "INDEX.md")
    print(root.name + "/INDEX.md", report.splitlines()[2].replace("€", "EUR "))
