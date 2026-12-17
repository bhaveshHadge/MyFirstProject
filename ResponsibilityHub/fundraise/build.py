"""Build the fundraise pack from the v2 numbers.

Writes, in fundraise/out/:
  pitch-deck-v2.html (10 slides, seed-deck's style) and pitch-deck-v2.pdf
  docs/NN-<slug>.md and .html (one per slide)
  assumptions.csv and vc-stress-test.csv

    python3 fundraise/extract_v2.py   # once, needs openpyxl
    python3 fundraise/build.py        # needs the markdown package and Playwright for the PDF
"""
import csv
import html
import os
import re
import sys

import markdown

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import (COMP, MKT, N, O, PH, Q, SECTIONS, U, cr, ind, lk, pct, rs)  # noqa: E402

DECK_DIR = os.path.expanduser("~/.claude/plugins/cache/seed-skill/seed-skill/1.0.0/seed-deck")
sys.path.insert(0, DECK_DIR)
import deck  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
BRAND = {"brand": "#0F766E", "ink": "#0E1B33", "accent": "#F59E0B"}
NAME = "ResponsibilityHub"
Y = ["y1", "y2", "y3", "y4", "y5"]


def card(name, sub, value, us=False):
    return {"name": name, "sub": sub, "label": "", "value": value, "us": us}


def rival(key, weak):
    a = COMP[key]
    return card(key, "%s\u2605 \u00b7 %s ratings" % (a["rating"], ind(a["ratings"])),
                "%s: %d of %d" % (weak, a["weak_point_count"], a["low_reviews"]))


def short_cr(n):
    return cr(n).replace(" crore", " Cr")


FUNDS = [("Team", 7_200_000), ("Acquisition", 1_000_000), ("Tools", 400_000), ("Serving", 200_000), ("Buffer", 6_200_000)]
RAISE = 15_000_000
o = O
SLIDES = [
    {"key": "title", "title": NAME, "blocks": [
        {"type": "tagline", "text": "Discipline made easy, for every family."},
        {"type": "meta", "text": "Raising Rs 1.5 Cr first cheque \u00b7 Mumbai"}],
     "foot": "Bhavesh, Ashish and Deven, founders. Working name; consumer brand to be chosen."},
    {"key": "problem", "title": "The problem", "blocks": [
        {"type": "lead", "text": "Homes buy services job by job, at full price."},
        {"type": "stats", "items": [
            {"value": "Rs 15,500+", "label": "lost a year per family to missed servicing and renewals"},
            {"value": rs(N["market"]["basket_list"]), "label": "of home services a year per family"}]}],
     "foot": "Phase 1 v2 low case (home audits to confirm); basket from Phase 3 v2 at Urban Company Mumbai list prices."},
    {"key": "solution", "title": "The solution", "blocks": [
        {"type": "lead", "text": "Reminders become bookings at the building's bulk rate."},
        {"type": "points", "items": ["AC service: Rs 750 listed, pay Rs 675 + 75 coins",
                                     "HouseCoins reward on-time dues and a recorded home",
                                     "Ad-free; data never sold"]}],
     "foot": "1 HouseCoin = Rs 1 off on the platform only; not cashable; expires after 12 months."},
    {"key": "market", "title": "The market", "blocks": [
        {"type": "lead", "text": "Sized on what a home can book through us."},
        {"type": "market", "items": [
            {"tag": "TAM", "value": short_cr(round(MKT["tam"], -7)), "label": "gated homes' spend"},
            {"tag": "SAM", "value": short_cr(round(MKT["sam"], -7)), "label": "Mumbai-region flats"},
            {"tag": "SOM", "value": short_cr(MKT["som"]), "label": "our GMV, year 5"}]}],
     "foot": "Capturable GMV a year at Rs 28,380 a home (assumption). Redseer 2026, Free Press Journal, Housing.com. "
             "Circles not to scale."},
    {"key": "competition", "title": "Competition", "blocks": [
        {"type": "lead", "text": "Their reviewers' complaints."},
        {"type": "cards", "items": [
            rival("Mygate", "Spam, ads"), rival("ADDA", "Payments"), rival("Urban Company", "Staff quality"),
            card(NAME, "", "Ad-free, bulk rates", us=True)]}],
     "foot": "500 newest Google Play India reviews per app, read 17 Dec 2026. Mygate raised Rs 225 Cr in June 2026."},
    {"key": "business_model", "title": "Business model", "blocks": [
        {"type": "lead", "text": "Three ways to earn; pilots set the mix."},
        {"type": "cards", "items": [
            card("Vendors fund it", "", "%s a home" % rs(o["option_1_vendors_fund"]["per_home"]["y3"])),
            card("Society pays", "", "%s a home" % rs(o["option_2_society_pays"]["per_home"]["y3"])),
            card("Family pays", "", "%s a home" % rs(o["option_3_family_pays"]["per_home"]["y3"])),
            card("Hybrid", "", "%s a home" % rs(o["hybrid"]["per_home"]["y3"]), us=True)]}],
     "foot": "Year-3 net revenue per signed-up home, Phase 3 v2 base case. Before GST (CA opinion pending). "
             "Founders' own assumptions."},
    {"key": "go_to_market", "title": "Go to market", "blocks": [
        {"type": "lead", "text": "Money starts by hand, week 1."},
        {"type": "steps", "items": ["WhatsApp home desk for 50 flats at bulk rates",
                                    "Pilot 1 live in week 14; AC service day in April",
                                    "15 societies by month 12, %d by month 36" % round(N["targets"]["Active societies"]["m36"])]}],
     "foot": "Phase 6 v2 roadmap; Phase 3 v2 base case targets."},
    {"key": "team", "title": "Team", "blocks": [
        {"type": "team", "items": [
            {"name": "Bhavesh", "role": "Product, economics", "line": "AI and data programs for Amazon, Meta"},
            {"name": "Ashish", "role": "Societies, supply", "line": "Co-built Parkomate to Rs 2.5 crore revenue"},
            {"name": "Deven", "role": "Technology", "line": "Full-stack; worked with Razorpay"}]}],
     "foot": "Equal equity, 4-year vesting with a 1-year cliff."},
    {"key": "financials", "title": "Financials", "blocks": [
        {"type": "lead", "text": "%s revenue in year 5." % short_cr(N["net_revenue"]["y5"])},
        {"type": "bars", "caption": "Net revenue, Rs lakh", "items": [
            {"label": "Year %d" % (i + 1), "value": N["net_revenue"][y], "text": "%.1f" % (N["net_revenue"][y] / 1e5)}
            for i, y in enumerate(Y) if y in ("y1", "y3", "y5")]},
        {"type": "side", "items": [
            {"value": short_cr(N["gmv"]["y5"]), "label": "year-5 GMV"},
            {"value": "Month %d" % N["cash_below_zero_month"], "label": "cash out"}]}],
     "foot": "Not profitable within 5 years; low case %s in year 5. Projections from the founders' own assumptions, "
             "not a forecast. Not investment advice." % short_cr(N["scenarios_y5"]["conservative"])},
    {"key": "ask", "title": "The ask", "blocks": [
        {"type": "lead", "text": "Rs 1.5 Cr now; Rs 6 Cr at month 16."},
        {"type": "funds", "items": [
            {"label": k, "value": v, "text": "%s (%d%%)" % (lk(v, 0), round(100 * v / RAISE))} for k, v in FUNDS]}],
     "foot": "For 10-15% (about Rs 10-15 Cr post-money). Use of the first cheque, Phase 5 v2."},
]


def words(html_text):
    text = re.sub(r"<[^>]+>", " ", html_text)
    return len([w for w in html.unescape(text).split() if re.search(r"\w", w)])


CSS_EXTRA = (".legend b{white-space:nowrap;font-size:40px;min-width:250px}.fund{grid-template-columns:300px 1fr 280px}"
             ".fund .amt{white-space:nowrap}.s-title h1{font-size:100px}.s-title .bigmark{flex:none}")


def build_deck():
    for n, s in enumerate(SLIDES, 1):
        s["n"] = n
    deck.ORDER = [s["key"] for s in SLIDES]
    out = deck.render({"startup": {"name": NAME}}, SLIDES, BRAND).replace("</style>", CSS_EXTRA + "</style>", 1)
    path = os.path.join(OUT, "pitch-deck-v2.html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(out)
    bad = 0
    for s in SLIDES:
        body = "".join(deck.render_block(b) for b in s["blocks"])
        body = re.sub(r"<svg.*?</svg>", lambda m: " ".join(re.findall(r">([^<]+)</text>", m.group(0))), body, flags=re.S)
        w = words(body)
        bad += w > 35
        print("  %2d. %-15s %2d words%s" % (s["n"], s["title"], w, "  <- over 35" if w > 35 else ""))
    total = sum(v for _, v in FUNDS)
    print("  Use of funds: Rs %s of Rs %s -> %s" % (ind(total), ind(RAISE), "adds up" if total == RAISE else "DOES NOT add up"))
    return path, bad or total != RAISE


DOC_CSS = ("body{font-family:Arial,sans-serif;font-size:11pt;line-height:1.45;color:#0E1B33}"
           "h1{color:#0F766E;font-size:20pt}h2{color:#0F766E;font-size:14pt;margin-top:18pt}"
           "table{border-collapse:collapse;margin:6pt 0}th{background:#0F766E;color:#fff;text-align:left}"
           "th,td{border:1px solid #c9d3d6;padding:4pt 6pt;vertical-align:top}")


def build_docs():
    d = os.path.join(OUT, "docs")
    os.makedirs(d, exist_ok=True)
    paths = []
    for s in SECTIONS:
        head = "# %02d %s\n\nResponsibilityHub fundraise pack v2 \u00b7 slide %d of 10 \u00b7 17 Dec 2026 \u00b7 " \
               "numbers from Phase 3 v2 (base case)\n\n" % (s["num"], s["title"], s["num"])
        md = head + s["body"]
        base = os.path.join(d, "%02d-%s" % (s["num"], s["slug"]))
        with open(base + ".md", "w", encoding="utf-8") as fh:
            fh.write(md)
        body = markdown.markdown(md, extensions=["tables"])
        with open(base + ".html", "w", encoding="utf-8") as fh:
            fh.write("<!DOCTYPE html><html><head><meta charset='utf-8'><title>%s</title><style>%s</style></head><body>%s"
                     "</body></html>" % (html.escape(s["title"]), DOC_CSS, body))
        paths.append(base + ".html")
    return paths


def unit_and_kind(label, v, note):
    note = note or ""
    if isinstance(v, (int, float)):
        if "multiplier" in label.lower():
            val, unit = "%sx" % v, "multiplier"
        elif "(points)" in label:
            val, unit = "%+.0f points" % (100 * v), "percentage points"
        elif 0 < abs(v) < 1 or (v == 0 and ("Share" in label or "share" in label)):
            val, unit = "%s%%" % ("%.1f" % (100 * v)).rstrip("0").rstrip("."), "%"
        elif "(Rs)" in label or "Rs)" in label:
            val, unit = rs(v), "Rs"
        else:
            val, unit = ("%g" % v), "count"
    else:
        val, unit = ("" if v is None else str(v)), ""
    if note.startswith("[A]"):
        kind = "Estimate: test in pilot"
    elif re.search(r"Free Press|Housing\.com|Redseer|Outlook|jobhai|rate card|Urban Company", note):
        kind = "Sourced fact"
    elif note:
        kind = "Founder estimate (concept doc / v1)"
    else:
        kind = "Model setting"
    return val, unit, kind


USED = {"Scenario": "Slide 9; doc 09 (scenarios)", "Market (Mumbai region and India)": "Slide 4; doc 04",
        "Adoption": "Slides 7, 9; docs 07, 09", "Household service basket (see Basket tab for trades)": "Slides 3, 6; docs 03, 06",
        "Own technicians (stage 3)": "Doc 03, doc 06", "Building services and neighbourhood deals (see Building tab)": "Slide 6; doc 06",
        "Care plans, premium, partners, sponsored offers, vendors, society fee": "Slide 6; doc 06",
        "HouseCoins": "Slides 3, 6; docs 03, 06", "Costs and funding": "Slides 9, 10; docs 09, 10"}


def build_assumptions():
    head = ["ID", "Area", "Assumption", "Value / Year 1", "Year 2", "Year 3", "Year 4", "Year 5", "Unit",
            "Source or basis", "Sourced fact or estimate", "Used in", "How we test or replace it"]
    rows = []

    def add(area, label, vals, unit, src, kind, used, test):
        vals = list(vals) + [""] * (5 - len(vals))
        rows.append(["A%03d" % (len(rows) + 1), area, label] + vals[:5] + [unit, src, kind, used, test])

    for a in N["assumptions"]:
        if a["label"] == "Scenario levers":
            continue
        vs, unit, kind = [], "", ""
        for v in a["values"]:
            if v is None:
                vs.append("")
                continue
            val, unit_, kind_ = unit_and_kind(a["label"], v, a["note"])
            vs.append(val)
            unit, kind = unit_ or unit, kind_
        if a["section"] == "Scenario" and a["label"] != "Scenario in use (1 = conservative, 2 = base, 3 = aggressive)":
            vs = ["Conservative " + vs[0], "Base " + vs[1], "Aggressive " + vs[2], "In use " + vs[3], ""]
        if not kind:
            kind = "Model setting"
        test = "Pilot data (monthly review)" if kind.startswith("Estimate") else (
            "Re-check source yearly" if kind == "Sourced fact" else "Replace with pilot or quote")
        add(a["section"].split(" (")[0], a["label"], vs, unit, (a["note"] or "").replace("[A] ", "").replace("[A]", ""),
            kind, USED.get(a["section"], "Doc 09"), test)

    for b in N["basket"]:
        add("Household basket (per trade)", b["trade"],
            [rs(b["list_price"]), "%g jobs a year" % b["jobs_per_year"], "%d%% bulk discount" % round(100 * b["bulk_discount"]),
             "%d%% coin cap" % round(100 * b["coin_cap"]), "margin %s / %s / %s (stage 1/2/own tech)" % (
                 rs(b["m1"]), rs(b["m2"]), rs(b["m3"]))],
            "Rs per job", "List price: Urban Company Mumbai rate cards where available (AC from Rs 649, pest control from "
            "Rs 1,299-1,498), founder estimate elsewhere; discount and cap per Phase 2 v2 burn table",
            "Estimate: test in pilot", "Slides 2, 3, 6; docs 03, 06", "Written vendor rates by week 4 (A-2)")
    for b in N["building"]:
        add("Building jobs (paid by the society)", b["job"],
            [rs(b["price"]), "%g jobs a year" % b["jobs_per_year"], "%d%% margin" % round(100 * b["margin"]),
             "%s a society a year" % rs(b["margin_per_society"])], "Rs per job", "Phase 3 v2 Building tab, all [A]",
            "Estimate: test in pilot", "Slide 6; doc 06", "First building job by hand, week 10 (A-8)")
    for i in MKT["inputs"]:
        add("Market size (seed/market.json)", i["name"], [i["value"]], i["unit"], i["source"],
            "Sourced fact" if i["kind"] != "assumption" else "Estimate: test in pilot", "Slide 4; doc 04",
            "Survey 30 homes for yearly spend by trade" if i["kind"] == "assumption" else "Re-check source yearly")
    for k in ["Mygate", "ADDA", "ANACITY", "Urban Company", "NoBrokerHood"]:
        a = COMP[k]
        add("Competitor evidence", "%s: weak point in 1-2 star reviews" % k,
            ["%s stars" % a["rating"], "%s ratings" % ind(a["ratings"]), "%d low of %d read" % (a["low_reviews"], a["reviews_read"]),
             a.get("weak_point") or "none named", "%d mention it" % (a.get("weak_point_count") or 0)], "reviews",
            "Google Play India, 500 newest reviews, read 17 Dec 2026 (seed/reviews/)", "Sourced fact", "Slides 2, 5; docs 02, 05",
            "Re-read before each investor meeting")
    for label, val, src in [
        ("Platform is the seller of services (sets price, pays vendor the bulk rate)", "Yes [A]", "Phase 2 v2; CA to confirm"),
        ("GST on platform-sold services", "18%, price GST-inclusive [A]", "Phase 7 v2 stress test; NOT in the Phase 3 model yet"),
        ("AC margin if the platform owes GST", "about minus Rs 41 (vs Rs 61 without GST)", "Phase 7 v2 worked example"),
        ("Bulk discount needed for a Rs 61 AC margin with GST", "about 34%", "Phase 7 v2")]:
        add("GST and structure", label, [val], "", src, "Estimate: CA opinion pending", "Slides 3, 6; docs 03, 06",
            "CA opinion weeks 2-3 (B-4)")
    for label, val in [("First cheque", "Rs 1.5 crore in month 7, for about 10-15%"), ("Post-money", "about Rs 10-15 crore"),
                       ("Second round", "about Rs 6 crore around month 16"), ("Third round", "needed by about month 30-36")] + [
                          ("Use of first cheque: %s" % k, "%s (%d%%)" % (lk(v, 0), round(100 * v / RAISE))) for k, v in FUNDS]:
        add("The raise", label, [val], "", "Phase 5 v2 fundraising story", "Founder plan", "Slide 10; doc 10",
            "Revisit after pilot 1 data")
    for label, old, new in [("Setup coins per home", "1,500 (model)", "about 1,000 (Phase 4 v2 proposal)"),
                            ("Monthly coins per active home", "90 (model)", "about 35 (Phase 4 v2 proposal)")]:
        add("HouseCoins earn rules (to cut)", label, [old, new], "coins", "Phase 4 v2: homes earn 5-6x what they can spend",
            "Founder estimate", "Slides 3, 6; docs 03, 06", "B-2 coin economics sheet; update the model")
    with open(os.path.join(OUT, "assumptions.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(head)
        w.writerows(rows)
    return len(rows)


def build_questions():
    head = ["#", "Category", "The question a VC will ask", "Why they ask it", "Our answer now (30 seconds)",
            "Number or evidence to show", "Weak spot / what could go wrong", "Fix or prep before the meeting", "Owner",
            "Priority", "Status"]
    with open(os.path.join(OUT, "vc-stress-test.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(head)
        for r in Q:
            w.writerow(r + ["Open"])
    return len(Q)


def pdf(html_path):
    from playwright.sync_api import sync_playwright
    pdf_path = html_path.replace(".html", ".pdf")
    shots = os.path.join(OUT, "shots")
    os.makedirs(shots, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME", "/opt/pw-browsers/chromium"), args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1280, "height": 720})
        pg.goto("file://" + html_path)
        for i in range(1, 11):
            pg.wait_for_timeout(200)
            pg.screenshot(path=os.path.join(shots, "slide-%02d.png" % i))
            pg.keyboard.press("ArrowRight")
        pg.emulate_media(media="print")
        pg.pdf(path=pdf_path, width="13.333in", height="7.5in", print_background=True, prefer_css_page_size=True)
        b.close()
    return pdf_path


def main():
    os.makedirs(OUT, exist_ok=True)
    print("Deck:")
    path, bad = build_deck()
    print("  PDF: %s" % os.path.relpath(pdf(path)))
    print("Docs: %d" % len(build_docs()))
    print("Assumptions: %d rows" % build_assumptions())
    print("VC questions: %d" % build_questions())
    print("Options, year 3 per home: " + ", ".join("%s %s" % (k, rs(v["per_home"]["y3"])) for k, v in O.items()))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
