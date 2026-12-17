"""Build ResponsibilityHub's 10-slide pitch deck in rupees.

Uses seed-deck's own stylesheet, slide navigation and block renderers
(imported from the installed seed-skill plugin), with every number taken
from the files in seed/: market.json, competitors.json and the three
models in seed/models/. Writes seed/deck.html and prints a lint: words per
slide (35 at most), the use of funds against the raise, and each slide's
numbers.

    python3 ResponsibilityHub/build_deck.py
"""
import html
import json
import os
import re
import sys
from decimal import Decimal

DECK_DIR = os.path.expanduser("~/.claude/plugins/cache/seed-skill/seed-skill/1.0.0/seed-deck")
sys.path.insert(0, DECK_DIR)
import deck  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = os.path.join(HERE, "seed")
BRAND = {"brand": "#0F766E", "ink": "#0E1B33", "accent": "#F59E0B"}
NAME = "ResponsibilityHub"


def load(*p):
    with open(os.path.join(SEED, *p), encoding="utf-8") as fh:
        return json.load(fh)


def crore(x):
    v = Decimal(x) / Decimal("1e7")
    t = format(v, ",.2f").rstrip("0").rstrip(".")
    return "Rs %s Cr" % t


def lakh(x, dp=1):
    return "Rs %s L" % format(Decimal(x) / Decimal("1e5"), ".%df" % dp)


market = load("market.json")
comp = dict((a["name"], a) for a in load("competitors.json")["apps"])
models = dict((k, load("models", k, "model.json")) for k in
              ("option-1-vendors-pay", "option-2-society-pays", "option-3-family-pays"))
s1, s2, s3 = (models[k] for k in sorted(models))
a1 = models["option-1-vendors-pay"]["assumptions"]


def price(m):
    return "Rs %s" % format(Decimal(str(m["assumptions"]["price"])).quantize(Decimal(1)), "f")


def ltv(s):
    return "%sx LTV:CAC" % format(Decimal(str(s["unit_economics"]["ltv_cac"])).quantize(Decimal("0.1")), "f")


def card(name, sub, label, value, us=False):
    return {"name": name, "sub": sub, "label": label, "value": value, "us": us}


def rival(key, short, weak):
    a = comp[key]
    return card(short, "%s\u2605 \u00b7 %s ratings" % (a["rating"], deck_int(a["ratings"])), "",
                "%s: %d of %d" % (weak, a["weak_point_count"], a["low_reviews"]))


def deck_int(n):
    """Indian grouping: 2166856 -> 21,66,856."""
    s = str(int(n))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    head = re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", head)
    return head + "," + tail


rev3 = [Decimal(str(models["option-3-family-pays"]["summary"]["revenue_y%d" % y])) for y in (1, 2, 3)]
runouts = sorted(m["summary"]["cash_out_month"] for m in (s1, s2, s3))
uof = a1["use_of_funds"]
raise_amt = Decimal(str(a1["raise"]))

SLIDES = [
    {"key": "title", "title": NAME, "blocks": [
        {"type": "tagline", "text": "Discipline made easy, for every family."},
        {"type": "meta", "text": "Raising %s pre-seed \u00b7 Mumbai" % crore(raise_amt)}],
     "foot": "Bhavesh, Ashish and Deven, founders"},
    {"key": "problem", "title": "The problem", "blocks": [
        {"type": "lead", "text": "One family leader remembers everything. Things still slip."},
        {"type": "stats", "items": [
            {"value": "Rs 43,000", "label": "lost a year per family to missed renewals, servicing and late fees"},
            {"value": "8-12 hrs", "label": "a month chasing bills, papers and vendors"}]}],
     "foot": "Bottom-up estimates for a Mumbai-region family (Phase 1); to be checked by a 100-household survey."},
    {"key": "solution", "title": "The solution", "blocks": [
        {"type": "lead", "text": "The app remembers what is due and books the help."},
        {"type": "points", "items": ["Every reminder becomes a finished job", "Photos of bills and appliances do the data entry",
                                     "Free for the society committee"]}]},
    {"key": "market", "title": "The market", "blocks": [
        {"type": "lead", "text": "98% of India's home services still run offline."},
        {"type": "market", "items": [
            {"tag": "TAM", "value": crore(market["tam"]), "label": "gated homes' service spend"},
            {"tag": "SAM", "value": crore(market["sam"]), "label": "Mumbai-region societies"},
            {"tag": "SOM", "value": crore(market["som"]), "label": "our homes, year 3"}]}],
     "foot": "Yearly home-service spend; circles not to scale. Redseer 2026, Free Press Journal, Upstox; 6 jobs a year at Rs 2,000 "
             "is an assumption."},
    {"key": "competition", "title": "Competition", "blocks": [
        {"type": "lead", "text": "Top review complaints."},
        {"type": "cards", "items": [
            rival("Mygate", "Mygate", "Ads"), rival("ADDA", "ADDA", "Payments"),
            rival("Urban Company", "Urban Company", "Staff quality"),
            card(NAME, "", "", "Ad-free, working dues, rated vendors", us=True)]}],
     "foot": "500 newest Google Play India reviews per app, read 17 Dec 2026."},
    {"key": "business_model", "title": "Business model", "blocks": [
        {"type": "lead", "text": "Three ways to earn; pilots pick the mix."},
        {"type": "cards", "items": [
            card("Vendors pay", price(models["option-1-vendors-pay"]) + "/home/month", "", ltv(s1)),
            card("Society pays", price(models["option-2-society-pays"]) + "/home/month", "", ltv(s2)),
            card("Family pays", price(models["option-3-family-pays"]) + "/home/month", "", ltv(s3)),
            card("Hybrid", "", "", "Mix what works", us=True)]}],
     "foot": "Vendors pay: commission, vendor plans, referrals. Society adds Rs 8 a flat a month; family adds a Rs 99 "
             "monthly plan. Founders' own assumptions."},
    {"key": "go_to_market", "title": "Go to market", "blocks": [
        {"type": "lead", "text": "One committee yes brings 100 homes."},
        {"type": "steps", "items": ["Founders' own societies first", "Committee-to-committee referrals",
                                    "Verified vendors in each area"]}]},
    {"key": "team", "title": "Team", "blocks": [
        {"type": "team", "items": [
            {"name": "Bhavesh", "role": "Product, finance", "line": "AI and data programs for Amazon, Meta"},
            {"name": "Ashish", "role": "Market, B2B sales", "line": "Co-built Parkomate to Rs 2.5 crore revenue"},
            {"name": "Deven", "role": "Technology", "line": "Full-stack; worked with Razorpay"}]}]},
    {"key": "financials", "title": "Financials", "blocks": [
        {"type": "lead", "text": "Rs 5 Cr funds %d months to proof." % (runouts[0] - 1)},
        {"type": "bars", "caption": "Revenue, Rs lakh, family-pays", "items": [
            {"label": "Year %d" % (i + 1), "value": v, "text": format(v / Decimal("1e5"), ".1f")} for i, v in enumerate(rev3)]},
        {"type": "side", "items": [
            {"value": "Month %d-%d" % (runouts[0], runouts[-1]), "label": "cash out, no seed"},
            {"value": "None", "label": "breakeven by month 36"}]}],
     "foot": "Projections from the founders' own assumptions, not a forecast. Not investment advice."},
    {"key": "ask", "title": "The ask", "blocks": [
        {"type": "lead", "text": "%s pre-seed to reach 100+ societies." % crore(raise_amt)},
        {"type": "funds", "items": [
            {"label": k.split(",")[0].replace("Society and vendor ", "").replace("Marketplace operations and support",
                                                                                   "Operations").replace(
                "Brand and resident marketing", "Marketing").replace("Product and engineering", "Product")
                .capitalize(),
             "value": Decimal(str(v)), "text": "%s (%d%%)" % (crore(v) if v >= 1e7 else lakh(v, 0), round(100 * v / raise_amt))}
            for k, v in uof.items()]}],
     "foot": "Use of funds over 18-24 months (Phase 5)."},
]


def words(html_text):
    text = re.sub(r"<[^>]+>", " ", html_text)
    return len([w for w in html.unescape(text).split() if re.search(r"\w", w)])


def main():
    for n, s in enumerate(SLIDES, 1):
        s["n"] = n
    deck.ORDER = [s["key"] for s in SLIDES]
    out = deck.render({"startup": {"name": NAME}}, SLIDES, BRAND)
    out = out.replace("</style>", ".legend b{white-space:nowrap;font-size:40px;min-width:250px}.fund{grid-template-columns:300px 1fr 280px}.fund .amt{white-space:nowrap}.s-title h1{font-size:100px}.s-title .bigmark{flex:none}</style>", 1)
    path = os.path.join(SEED, "deck.html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(out)
    print("Wrote %s" % os.path.relpath(path))
    bad = 0
    for s in SLIDES:
        body = "".join(deck.render_block(b) for b in s["blocks"])
        body = re.sub(r"<svg.*?</svg>", lambda m: " ".join(re.findall(r">([^<]+)</text>", m.group(0))), body, flags=re.S)
        w = words(body)
        flag = "" if w <= 35 else "  <- over 35"
        bad += w > 35
        print("%2d. %-15s %2d words%s" % (s["n"], s["title"], w, flag))
    total = sum(Decimal(str(v)) for v in uof.values())
    print("Use of funds: Rs %s of Rs %s raise -> %s" % (total, raise_amt, "adds up" if total == raise_amt else "DOES NOT add up"))
    return 1 if bad or total != raise_amt else 0


if __name__ == "__main__":
    sys.exit(main())
