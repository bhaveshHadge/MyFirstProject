"""Pull the numbers the fundraise pack quotes out of the Phase 3 v2 workbook.

Reads seed/v2/Phase 3 Users and revenue model v2.xlsx (the Drive sheet,
exported 17 Dec 2026) and writes seed/v2/numbers.json: yearly totals, the
revenue streams, unit economics, runway, scenarios, the assumptions tab and
the basket, plus the three "who pays" options and the hybrid, each built
only by adding up the workbook's own stream rows.

    python3 fundraise/extract_v2.py      (needs openpyxl)
"""
import json
import os

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.join(HERE, "..", "seed", "v2")
XLSX = os.path.join(V2, "Phase 3 Users and revenue model v2.xlsx")

wb = openpyxl.load_workbook(XLSX, data_only=True)


def rows(sheet):
    return [r for r in wb[sheet].iter_rows(values_only=True) if any(v not in (None, "") for v in r)]


def row(sheet, label, n=5, start=1):
    for r in rows(sheet):
        if r[0] == label:
            return [r[i] for i in range(start, start + n)]
    raise KeyError("%s: %s" % (sheet, label))


Y = ["y1", "y2", "y3", "y4", "y5"]


def yearly(sheet, label):
    return dict(zip(Y, row(sheet, label)))


streams = {k: yearly("Streams", k) for k in [
    "Service spread margin (vendor jobs)", "Own-technician contribution (before payroll)", "Building services",
    "Neighbourhood deals", "Care plans (extra margin)", "Household premium", "Partner referrals",
    "Sponsored coin offers (labelled, matched)", "Vendor subscriptions", "Society fee"]}
payroll = {y: -v for y, v in yearly("Streams", "Less own-technician payroll").items()}

OPTIONS = {
    "option_1_vendors_fund": {
        "name": "Option 1: vendors fund it",
        "how": "Vendors give bulk rates for building-level volume; the gap between the listed price and the bulk rate pays the "
               "family's coin discount and our margin. Vendors also pay a Rs 499 monthly subscription for tools, and brands "
               "fund labelled coin offers. Own technicians join in dense clusters.",
        "streams": ["Service spread margin (vendor jobs)", "Own-technician contribution (before payroll)",
                    "Vendor subscriptions", "Sponsored coin offers (labelled, matched)"],
        "less_payroll": True},
    "option_2_society_pays": {
        "name": "Option 2: the society pays",
        "how": "The committee buys building jobs through us (tank cleaning, common-area pest control, AMCs, painting) at a "
               "15-20% margin, and from month 13 half the societies pay a Rs 4 per flat monthly fee for dues and desk tools.",
        "streams": ["Building services", "Society fee"], "less_payroll": False},
    "option_3_family_pays": {
        "name": "Option 3: the family pays",
        "how": "Families pay for what they choose on top of single bookings: pooled neighbourhood orders (3% fee), annual "
               "care plans (8% extra margin on Rs 6,500), the Rs 799 premium plan, and partner referrals they opt into.",
        "streams": ["Neighbourhood deals", "Care plans (extra margin)", "Household premium", "Partner referrals"],
        "less_payroll": False},
}
avg_homes = yearly("Unit economics", "Average signed-up homes")
options = {}
for key, o in OPTIONS.items():
    rev = {y: sum(streams[s][y] for s in o["streams"]) - (payroll[y] if o["less_payroll"] else 0) for y in Y}
    options[key] = dict(o, revenue=rev, per_home={y: rev[y] / avg_homes[y] for y in Y})
hyb = {y: sum(options[k]["revenue"][y] for k in options) for y in Y}
after_payroll = yearly("Streams", "Net revenue after own-technician payroll")
assert all(abs(hyb[y] - after_payroll[y]) < 1 for y in Y), "options must add up to the model"
options["hybrid"] = {"name": "Hybrid: all three, weighted by what the pilots prove",
                     "how": "The Phase 3 v2 base case: every stream on, each kept only where the pilot shows it works.",
                     "revenue": hyb, "per_home": {y: hyb[y] / avg_homes[y] for y in Y}}

costs = yearly("Costs and runway", "Total costs")
for key in options:
    options[key]["operating_result"] = {y: options[key]["revenue"][y] - (costs[y] - payroll[y]) for y in Y}

assump = []
section = "Scenario"
for r in rows("Assumptions")[4:]:
    label, vals, note = r[0], [v for v in r[2:7]], r[7] if len(r) > 7 else None
    if all(v in (None, "") for v in vals) and not note:
        section = label
        continue
    assump.append({"section": section, "label": label, "values": vals, "note": note})

basket = []
for r in rows("Basket"):
    if (isinstance(r[1], (int, float)) and isinstance(r[3], float) and r[3] < 1 and isinstance(r[4], float) and r[4] < 1
            and r[5] in (0, 1)):
        basket.append(dict(zip(["trade", "list_price", "jobs_per_year", "bulk_discount", "coin_cap", "own_tech",
                                "m1", "m2", "m3"], r[:9])))

building = []
for r in rows("Building"):
    if isinstance(r[1], (int, float)) and isinstance(r[3], (int, float)) and r[3] < 1:
        building.append(dict(zip(["job", "price", "jobs_per_year", "margin", "margin_per_society"], r[:5])))

summary_targets = {lab: dict(zip(["m6", "m12", "m36", "m60"], row("Summary", lab, 4))) for lab in [
    "Active societies", "Signed-up homes", "Active homes", "Active vendors", "Net revenue in the month (Rs)",
    "GMV through platform in the month (Rs)", "Cash at month end (Rs)"]}

out = {
    "source": "Phase 3 Users and revenue model v2 (Google Sheet, 13 Dec 2026), base case (scenario 2), exported 17 Dec 2026",
    "targets": summary_targets,
    "gmv": yearly("Streams", "GMV through the platform"),
    "net_revenue": yearly("Streams", "Total net revenue"),
    "net_revenue_after_payroll": after_payroll,
    "own_tech_payroll": payroll,
    "total_costs": costs,
    "operating_result": yearly("Costs and runway", "Operating result"),
    "cash_year_end": yearly("Costs and runway", "Cash at year end"),
    "funding": yearly("Costs and runway", "Funding received"),
    "cash_below_zero_month": row("Costs and runway", "First month with cash below zero (0 = never in 60 months)", 1)[0],
    "founder_runway_months": row("Costs and runway",
                                 "Months of runway from founder capital alone before the raise (at Rs 44,000 a month)", 1)[0],
    "basket_captured": yearly("Summary", "Share of each home basket captured"),
    "coin_liability": yearly("Summary", "HouseCoins liability at year end"),
    "coins_burned_share_gmv": row("Summary", "Coins burned as share of service GMV", 1)[0],
    "coins_earned_per_active_home": yearly("HouseCoins", "Coins earned per active home (Rs)"),
    "coins_burned_per_active_home": yearly("HouseCoins", "Coins burned per active home (Rs)"),
    "streams": streams,
    "options": options,
    "unit": {lab: yearly("Unit economics", lab) for lab in [
        "Average active societies", "Average signed-up homes", "Net revenue per signed-up home (after own-tech payroll)",
        "  from household services (vendor + own tech net of payroll + care plans)", "  from building services",
        "  from neighbourhood deals", "  from premium, referrals and sponsored offers",
        "  from vendor subscriptions and society fee", "Net revenue per active society", "GMV per signed-up home",
        "Contribution per signed-up home", "Cost to acquire a home (society cost spread + drive)",
        "Payback on a home (months)", "Payback on a society (months)"]},
    "scenarios_y5": dict(zip(["conservative", "base", "aggressive"],
                             row("Model C", "Year-5 annual net revenue (Rs)", 3, start=2))),
    "supply": {"break_even_jobs_per_month": row("Supply", "Break-even per month", 1)[0],
               "pair_cost": row("Supply", "Pair cost per year (Rs)", 1)[0],
               "pairs": yearly("Supply", "Technician pairs needed")},
    "market": {"capturable_spend": row("Model B", "Capturable spend per home per year (Rs)", 1)[0],
               "basket_list": row("Model B", "Home basket GMV per home per year at list prices (Rs)", 1)[0],
               "building_per_home": row("Model B", "Building services GMV per home per year (Rs)", 1)[0],
               "deals_per_home": row("Model B", "Neighbourhood deal GMV per home per year at year-5 volume (Rs)", 1)[0],
               "tam_gmv": row("Model B", "TAM capturable GMV (Rs a year)", 2)[0],
               "tam_revenue": row("Model B", "TAM capturable GMV (Rs a year)", 2)[1],
               "sam_gmv": row("Model B", "SAM capturable GMV (Rs a year)", 2)[0],
               "sam_revenue": row("Model B", "SAM capturable GMV (Rs a year)", 2)[1],
               "india_home_services": row("Model B", "India home services market, all households, FY25 (Rs)", 1)[0]},
    "assumptions": assump,
    "basket": basket,
    "building": building,
}
with open(os.path.join(V2, "numbers.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=2, default=float)
print("Wrote seed/v2/numbers.json: %d assumptions, %d trades, %d building jobs" % (len(assump), len(basket), len(building)))
for k, o in options.items():
    print("%-22s y3 Rs %10.0f (Rs %4.0f a home)  y5 Rs %11.0f (Rs %5.0f a home)  y5 operating result Rs %12.0f" % (
        k, o["revenue"]["y3"], o["per_home"]["y3"], o["revenue"]["y5"], o["per_home"]["y5"], o["operating_result"]["y5"]))
