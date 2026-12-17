"""Words for the fundraise pack: the 10 section docs and the VC question bank.

Every rupee figure is read from seed/v2/numbers.json (Phase 3 v2 base case),
seed/market.json and seed/competitors.json, through the helpers below. The
prose is the founders' v2 plan (Phases 1-7 v2, 13 Dec 2026) restated for an
investor reader.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = os.path.join(HERE, "..", "seed")


def load(*p):
    with open(os.path.join(SEED, *p), encoding="utf-8") as fh:
        return json.load(fh)


N = load("v2", "numbers.json")
MKT = load("market.json")
COMP = {a["name"]: a for a in load("competitors.json")["apps"]}
COMP["ANACITY"] = COMP["ANACITY (ApnaComplex)"]
O = N["options"]
U = N["unit"]
Y = ["y1", "y2", "y3", "y4", "y5"]


def ind(n):
    """Indian digit grouping: 2166856 -> 21,66,856."""
    s = str(int(round(n)))
    neg = s.startswith("-")
    s = s.lstrip("-")
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        s = re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", head) + "," + tail
    return ("-" if neg else "") + s


def rs(n):
    return ("minus Rs %s" % ind(-n)) if n < 0 else "Rs %s" % ind(n)


def _trim(t):
    """Drop trailing decimal zeros only (10.50 -> 10.5, 10 -> 10), and group the whole part."""
    if "." in t:
        t = t.rstrip("0").rstrip(".")
    whole, _, frac = t.partition(".")
    return ind(int(whole)) + ("." + frac if frac else "")


def cr(n, dp=2):
    v = n / 1e7
    t = _trim("%.*f" % (dp, abs(v)))
    return ("minus Rs %s crore" if v < 0 else "Rs %s crore") % t


def lk(n, dp=1):
    v = n / 1e5
    t = _trim("%.*f" % (dp, abs(v)))
    return ("minus Rs %s lakh" if v < 0 else "Rs %s lakh") % t


def money(n):
    if abs(n) < 1e5:
        return rs(n)
    return cr(n) if abs(n) >= 1e7 else lk(n)


def pct(x, dp=0):
    return "%.*f%%" % (dp, 100 * x)


def yrow(d, f=money):
    return " | ".join(f(d[y]) for y in Y)


def tbl(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


T = N["targets"]
PH = U["Net revenue per signed-up home (after own-tech payroll)"]
YH = "| Year 1 | Year 2 | Year 3 | Year 4 | Year 5"


def rival_line(key, label):
    a = COMP[key]
    return "%s (%s stars, %s ratings): %s, %d of %d recent 1-2 star reviews" % (
        key, a["rating"], ind(a["ratings"]), label, a["weak_point_count"], a["low_reviews"])


DISCLAIMER = ("_Projections come from the founders' own assumptions in the Phase 3 v2 model (base case). They are a plan, "
              "not a forecast, and not investment advice. Figures marked [A] are assumptions to test in the pilot._")

# ---------------------------------------------------------------- sections
SECTIONS = []


def section(num, slug, title, body):
    SECTIONS.append({"num": num, "slug": slug, "title": title, "body": body.strip() + "\n\n" + DISCLAIMER})


section(1, "title-and-story", "Title and the one-line story", f"""
**What the slide says.** ResponsibilityHub: discipline made easy, for every family. We are raising a **Rs 1.5 crore first
cheque** after pilot 1, from Mumbai, with three founders.

## The story in 60 seconds

In most Indian families one person, the family leader, carries every responsibility: society dues, the AC service,
insurance renewals, warranties, parents' medicines, school fees. Nothing is hard on its own; it is scattered, and every
job is bought one at a time at full price from whoever answers the phone.

ResponsibilityHub is a home operating system that enters through the housing society. It remembers what is due, reminds
the right person and turns each reminder into a booking at a **bulk rate the whole building earns together**. Families
earn **HouseCoins** for running their home well (on-time dues, a recorded home, reviews) and spend them on the next job.
The platform is **ad-free** and never sells data.

The society is how families arrive; **the building is the unit** that makes everything cheaper for families and
profitable for us; the household is the product.

## Why now

- Gated living is growing: about {ind(16_000_000)} gated-community households in India's top 50 cities (Redseer 2026).
- Home services are still almost all offline and unorganised (about 98%, Redseer via Upstox); the online share is
  growing fast but is sold one job at a time.
- Incumbent society apps compete on gate security and fund themselves with ads; their own reviewers complain about it
  (see the Competition doc).
- AI photo capture now makes "set up your home in minutes" practical: a photo of an appliance or a warranty does the
  data entry.

## The raise in one paragraph

A **Rs 1.5 crore** first cheque around month 7, after pilot 1 shows bookings, for about 10-15% (roughly Rs 10-15 crore
post-money). Then about **Rs 6 crore around month 16**, on 5-10 societies of booking data. In the model the two rounds
carry the company to about month {int(N['cash_below_zero_month'])}; a third round is planned by month 30-36.

## Name

"ResponsibilityHub" stays the working and company name. Phase 1 v2 recommends a shorter consumer brand before launch
(Aangan, Sorted or Niyam shortlisted; none yet checked for trademark or domain). Decide before investor meetings.

## Open items before this slide is final

- Brand name decided; contact line on the last slide.
- Founders' agreement signed with the equal-equity line (Phase 4 v2).
""")

section(2, "problem", "The problem", f"""
**What the slide says.** A family loses an estimated **Rs 15,500 (low case) to Rs 43,000 (mid case)** a year to scattered
life admin, and buys about **Rs 17,060** of recurring home services a year one job at a time, at full price.

## Who has the problem

The family leader: 32-50, married, school-age children, parents in their 60s-70s, living in a 1-3 BHK in a 50-150 flat
society in Mumbai, Thane or Navi Mumbai, household income about Rs 15-40 lakh a year [A]. They spend about 8-12 hours a
month tracking, chasing and searching [A].

## What it costs a family (Phase 1 v2, per year, all [A])

{tbl(["Leak", "Low", "Mid", "High", "Recoverable share", "Recovered, mid"], [
    ["Repairs paid while under warranty or AMC", "Rs 2,000", "Rs 5,000", "Rs 12,000", "60%", "Rs 3,000"],
    ["Missed servicing: breakdowns, power bills, shorter life", "Rs 3,000", "Rs 8,000", "Rs 20,000", "50%", "Rs 4,000"],
    ["Late fees and interest", "Rs 1,500", "Rs 4,000", "Rs 10,000", "70%", "Rs 2,800"],
    ["Insurance lapses, lost no-claim bonus", "Rs 2,000", "Rs 6,000", "Rs 25,000", "40%", "Rs 2,400"],
    ["Forgotten subscriptions and renewals", "Rs 2,000", "Rs 5,000", "Rs 12,000", "30%", "Rs 1,500"],
    ["Lost documents, duplicate purchases", "Rs 1,000", "Rs 3,000", "Rs 8,000", "50%", "Rs 1,500"],
    ["Vehicles", "Rs 1,000", "Rs 3,000", "Rs 10,000", "20%", "Rs 600"],
    ["Health: missed check-ups and refills", "Rs 1,000", "Rs 4,000", "Rs 15,000", "20%", "Rs 800"],
    ["Overpaying vendors in emergencies", "Rs 2,000", "Rs 5,000", "Rs 12,000", "60%", "Rs 3,000"],
    ["**Total**", "**Rs 15,500**", "**Rs 43,000**", "**Rs 1,24,000**", "", "**Rs 19,600**"]])}

The platform can plausibly recover **Rs 7,250 (low) to Rs 19,600 (mid)** a year for a family. It keeps about
**{rs(PH['y3'])} per signed-up home in year 3**, roughly 5-12% of what it saves the family. **We lead with the low case**
until 10 home audits replace these estimates.

## The second half of the problem: buying one job at a time

A home's recurring basket at list prices is about **{rs(N['market']['basket_list'])} a year** across 11 trades (AC,
RO, pest control, deep cleaning, chimney, washing machine, geyser, plumbing and electrical, carpentry, painting). Each job
is bought alone, so no family has the volume to bargain, and the vendor spends half the day travelling between one-off
jobs. A building of 100 flats has the volume of a small business, but nobody aggregates it.

## Evidence from rivals' own customers

From the 500 newest Google Play reviews (India) of each app, read 17 Dec 2026 (low = 1-2 stars):

- {rival_line('Mygate', 'notifications and spam')}
- {rival_line('ADDA', 'payments')}
- {rival_line('ANACITY', 'bugs')}
- {rival_line('Urban Company', 'service quality')}

These are what reviewers wrote, counted by keyword rules; they are not facts about the companies.

## What would make this section stronger

- 10 home audits (Phase 6 week 6) to replace the loss table with a measured median.
- Home desk result (week 5): share of 50 homes that booked at bulk rates (target 15%).
""")

section(3, "solution", "The solution", f"""
**What the slide says.** Reminders turn into bookings at the building's bulk rate; HouseCoins reward a well-run home;
ad-free and data-safe.

## How it works for a family

1. **Join through the society invite** (the committee brings the building). Set up the home in minutes: add the family,
   photograph appliances and warranties. AI reads the labels; the user approves every field.
2. **Nothing to remember.** The responsibility engine knows what is due and nudges the right person on WhatsApp.
3. **One tap to book, at a fair price.** "AC service due: Rs 750, pay **Rs 675 + 75 coins**." The vendor confirms on
   WhatsApp, uploads before-and-after photos, the family rates the job.
4. **Rewarded for discipline.** On-time dues, a recorded home and reviews earn HouseCoins (1 coin = Rs 1 of discount on
   the platform only; not cashable, not transferable, expire after 12 months).

## The unit economics of one booking (stage 1, AC service)

{tbl(["Item", "Rs"], [["Listed price", "750"], ["Vendor bulk rate (20% below list)", "600"],
                       ["Family pays", "675 cash + 75 coins"], ["Payment gateway (2% of cash)", "13.50"],
                       ["Platform margin", "about 61"],
                       ["Stage 2 volume tier (vendor at 100 jobs a month, Rs 550)", "about 111"],
                       ["Own technician (stage 3), contribution before payroll", "about 611"]])}

**Before GST.** The stress test (Phase 7 v2) found that if the platform is the seller and owes 18% GST on a GST-inclusive
price from unregistered vendors, this margin becomes about minus Rs 41. A CA opinion on seller vs commission structure is
the first task (see the VC stress test sheet, item GST-1).

## Three supply stages

{tbl(["Stage", "Supply", "Trigger to move up"], [
    ["1 Bulk-rate vendor", "Agreed bulk rate per trade (e.g. Rs 600 on Rs 750)", "Start of pilot"],
    ["2 Volume-tier vendor", "Rate steps down with monthly volume (Rs 600 / 550 / 525)", "A vendor passes about 50 jobs a month for 2 months"],
    ["3 Own technicians", "Technician + helper pairs, multi-trade", "A 2-3 society cluster shows 70+ AC-equivalent jobs a month, steady 3 months"]])}

A pair costs about {rs(N['supply']['pair_cost'])} a year and breaks even at about
{N['supply']['break_even_jobs_per_month']:.0f} AC-equivalent jobs a month. The model hires its first pair in year 3.

## What we build first (BUILD NOW, 26 weeks)

Shared core (login, responsibility engine, WhatsApp reminders, vault and photo capture, UPI payments, the HouseCoins
ledger with coins at checkout); Society Desk (complaints, notices) and Dues lite; My Family lite; Home & Equipment;
Services for 4 trades (AC, RO, pest control, deep cleaning) with service days. Building jobs and neighbourhood deals run
**by hand** first (week 10 and week 19) before any code.

## Product principles

Nothing to remember; set up in minutes; one owner per responsibility; help one tap away at a fair price; discipline is
rewarded; ad-free and data-safe (no ads, no paid ranking, data never sold; offers only when matched and labelled).
""")

m = N["market"]
section(4, "market", "The market", f"""
**What the slide says.** TAM **{cr(MKT['tam'], 0)}**, SAM **{cr(MKT['sam'], 0)}**, SOM **{cr(MKT['som'])}** a year, all
sized as **capturable spend (GMV)** a home can book through us, not as our revenue.

## Why we size on capturable spend

v1 sized the market on platform revenue (Rs 218 a home), which made it look small. v2 sizes it the way the business
earns: on the spend that flows through the platform, then shows what we keep.

Capturable spend per home per year = home basket {rs(m['basket_list'])} + building jobs {rs(m['building_per_home'])} +
pooled neighbourhood orders {rs(m['deals_per_home'])} = **{rs(m['capturable_spend'])}** [A].

## The three numbers

{tbl(["Level", "How", "Capturable GMV a year", "Platform revenue at the year-5 rate"], [
    ["TAM", "16 million gated homes, top 50 cities (Redseer) x Rs 28,380", cr(MKT['tam'], 0), cr(m['tam_revenue'], 0)],
    ["SAM", "44.45 lakh serviceable flats, Mumbai region x Rs 28,380", cr(MKT['sam'], 0), cr(m['sam_revenue'], 0)],
    ["SOM", "Year-5 GMV through the platform, base case (0.74% of SAM)", cr(MKT['som']), cr(N['net_revenue']['y5'])]])}

SAM flats = 1.27 lakh co-operative societies in Maharashtra (Free Press Journal, 3 Jul 2026) x 70% in MMR (Housing.com)
x 50% serviceable [A] x 100 flats a society [A].

The "platform revenue" column uses the year-5 rate of about 9 paise per rupee of capturable spend, which blends capture
share and take rate; neither is measured yet.

## Context facts

- India home services market about Rs 5,100-5,210 billion in FY25, mostly unorganised (Redseer via Outlook Business).
- Online home services about Rs 52.8 billion in FY26 (exchange4media).
- About 98% of home services still offline (Redseer via Upstox).
- Gated communities expected to house about 32 million households by FY2031 (NBM&CW citing Redseer).
- Urban Company FY25: revenue Rs 1,144 crore, 6.8 million transacting users, 82% of NTV from repeat users (Entrackr).

## Assumptions behind it (all to test)

- Rs 28,380 capturable spend: list prices anchored on Urban Company Mumbai rate cards (AC from Rs 649; pest control from
  Rs 1,299-1,498) and founder estimates elsewhere; Rs 9,000 of pooled staples is the least certain part.
- 100% of gated homes have a capturable basket; 50% of MMR societies serviceable; 100 flats a society.

## How an investor will push

"Your SOM is 0.74% of SAM in 5 years: why so small, and why will the basket go through you?" Answer: density per
building matters more than reach; the SOM is the model's own output, not a target picked to look big.
""")

section(5, "competition", "Competition", f"""
**What the slide says.** Society apps sell ads and gate security; service apps sell single jobs. Nobody aggregates the
building's demand, rewards the household or stays ad-free.

## Rivals and their weak points (Google Play India, 500 newest reviews each, read 17 Dec 2026)

{tbl(["App", "Rating", "Ratings", "Low reviews read", "Weak point", "Evidence"], [
    [k, COMP[k]["rating"], ind(COMP[k]["ratings"]), COMP[k]["low_reviews"], w, "%d of %d" % (COMP[k]["weak_point_count"], COMP[k]["low_reviews"])]
    for k, w in [("Mygate", "notifications and spam"), ("ADDA", "payments"), ("ANACITY", "bugs"),
                 ("Urban Company", "service quality")]] + [[
    "NoBrokerHood", COMP["NoBrokerHood"]["rating"], ind(COMP["NoBrokerHood"]["ratings"]), COMP["NoBrokerHood"]["low_reviews"],
    "too few low reviews to name one", "-"]])}

Mygate: 44 of its 145 low reviews name ads or pop-ups by name. The weak point is the complaint that sets an app apart
from the others (its share of low reviews minus the pooled share of the rest).

## Scale of the incumbents (from Phase 5 v2)

- Mygate raised Rs 225 crore from Dharana in June 2026; serves about 27,000 communities and 5.7 million homes.
- NoBrokerHood covers 25,000+ communities.
- Urban Company: listed, Rs 1,144 crore FY25 revenue; sells single jobs at full price to individual homes.

## Where we are different

{tbl(["", "Society apps (Mygate, ADDA, NoBrokerHood, ANACITY)", "Urban Company", "ResponsibilityHub"], [
    ["Core job", "Gate, dues, notices", "Single service bookings", "Run the home; book at the building's rate"],
    ["Price to the family", "Free (ad-funded)", "List price per job", "Bulk rate; coins pay part"],
    ["Ads", "Yes (reviewers complain)", "Promotions", "None; never sells data"],
    ["Unit", "Society", "Individual home", "Building (density)"],
    ["Rewards for the household", "No", "Memberships", "HouseCoins for dues, records, reviews"]])}

## Honest risks

- Mygate has the capital and distribution to copy bulk-rate bookings. Our defence is focus and density per building, not
  a feature.
- We do not compete on gate security (NEXT, never the wedge).
- Leakage: a vendor can undercut the platform price for a repeat job (see the stress test).
""")

o1, o2, o3, oh = O["option_1_vendors_fund"], O["option_2_society_pays"], O["option_3_family_pays"], O["hybrid"]
section(6, "business-model", "Business model: three options and a hybrid", f"""
**What the slide says.** We can earn three ways (vendors fund it, the society pays, the family pays) or a hybrid of all
three, kept only where the pilots prove it works. Year-3 net revenue per signed-up home: **{rs(o1['per_home']['y3'])} /
{rs(o2['per_home']['y3'])} / {rs(o3['per_home']['y3'])}**, hybrid **{rs(oh['per_home']['y3'])}**.

## The three options

**{o1['name']}.** {o1['how']}

**{o2['name']}.** {o2['how']}

**{o3['name']}.** {o3['how']}

**{oh['name']}.** {oh['how']}

Each option is the sum of the Phase 3 v2 stream rows it contains; the three add up exactly to the base case. Costs are the
base case's costs in every option (same team, same growth), so an option on its own shows what is lost if the other two
fail.

## Net revenue by option (Rs a year)

{tbl(["Option", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"], [
    [o["name"]] + [money(o["revenue"][y]) for y in Y] for o in (o1, o2, o3, oh)])}

## Per signed-up home per year

{tbl(["Option", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"], [
    [o["name"]] + [rs(o["per_home"][y]) for y in Y] for o in (o1, o2, o3, oh)])}

## Operating result if only that option works (same costs)

{tbl(["Option", "Year 3", "Year 5"], [
    [o["name"], money(o["operating_result"]["y3"]), money(o["operating_result"]["y5"])] for o in (o1, o2, o3, oh)])}

## How the pilots pick the mix

{tbl(["Option", "Pilot test", "Pass mark", "When"], [
    ["Vendors fund it", "Home desk with coins, 50 flats; written bulk rates for 4 trades", "15%+ of homes book; average discount 20%+ (30%+ if GST falls on us)", "Weeks 1-5"],
    ["Society pays", "3 committees each offered one building job", "2 of 3 buy", "Weeks 2-10"],
    ["Family pays", "One pooled order in one building; care-plan offer after a second AC service", "30%+ of active homes join; care plan uptake measured", "Week 19 onwards"],
    ["Hybrid", "Monthly review: revenue per home by stream vs this table", "Keep a stream when it beats its row", "Every month"]])}

## What is proven and what is not

About half of year-3 revenue per home (building jobs {rs(U['  from building services']['y3'])} and neighbourhood deals
{rs(U['  from neighbourhood deals']['y3'])}) is untested. The stress test suggests showing **services, fees and premium
only (about Rs 450-500 a home)** alongside the full hybrid until those lines are proven.

## HouseCoins: the cost and the liability

Coins burned cost about {pct(N['coins_burned_share_gmv'])} of service GMV and are already deducted inside the margins.
Liability at year end: {yrow(N['coin_liability'])} (years 1-5). With the Phase 2 earn rules, homes earn 5-6x what they can
spend; Phase 4 v2 cuts setup coins to about 1,000 and monthly coins to about 35 before launch. The model still uses the
old rules, so the liability is overstated.

## GST (the biggest open question)

If the platform is the seller and owes 18% GST on a GST-inclusive price, the AC margin goes from about Rs 61 to about
minus Rs 41, and the bulk discount needed for a Rs 61 margin rises from 20% to about 34%. The alternatives (commission
model with registered vendors invoicing the family; GST on top of the price; deeper discounts; lower coin caps) are being
put to a CA. **Every service margin in this pack is before GST.**

## Never

Revenue from selling user data, or advertising revenue. Sponsored coin offers are labelled and matched to the home.
""")

section(7, "go-to-market", "Go to market", f"""
**What the slide says.** Money starts by hand in week 1; the app catches up. One committee yes brings a building of about
100 homes.

## The wedge

The society committee. A free Society Desk (complaints, notices, dues) solves the committee's WhatsApp chaos, and the
committee brings the residents. Families stay for the home: reminders, records and fair prices.

## The 26-week plan (Phase 6 v2; week 1 = 12-18 Dec 2026)

{tbl(["Week", "Milestone"], [
    ["1", "Manual WhatsApp home desk for 50 flats in a founder's society; bulk-rate talks with 8+ vendors"],
    ["3", "First rupee of margin (desk booking at bulk rate, coins in a sheet); incorporation filed"],
    ["4", "Bulk rates confirmed for AC, RO, pest control, deep cleaning (20%+ below list); vendor terms signed"],
    ["5", "Home desk 4-week result (target: 15% of 50 homes booked)"],
    ["10", "First building job delivered by hand (tank cleaning)"],
    ["12", "HouseCoins ledger live; first investor conversations on desk data"],
    ["14", "Pilot 1 live in the app"],
    ["17", "First AC service day (20+ homes), before the summer peak"],
    ["19", "First pooled neighbourhood order by hand (only after the CA and food-licensing check)"],
    ["20", "Coins at checkout live; 10+ investor conversations"],
    ["22", "Pilot 3 live; first in-app booking from a reminder"],
    ["26", "Month 6: 3 societies, about 104 homes, 7+ vendors; first cheque closing (weeks 26-30)"]])}

## Growth after that (Phase 3 v2 base case)

{tbl(["", "Month 6", "Month 12", "Month 36", "Month 60"], [
    [k] + [ind(T[k][mm]) for mm in ("m6", "m12", "m36", "m60")]
    for k in ("Active societies", "Signed-up homes", "Active homes", "Active vendors")])}

- Before the raise: 0.5 new societies a month (months 1-6), 1 a month after [A].
- After the raise: 2 new societies per sales person a month [A]; sales staff 1 / 3 / 7 / 14 / 22 in years 1-5 [A].
- Adoption: 25% of flats sign up in a society's first 3 months, 45% after [A]; 60% of signed-up homes active in a
  month [A]; 8% of societies lost a year [A].

## Cost to acquire

A society costs Rs 8,000 to onboard before the raise and Rs 33,000 after (with sales) [A]; with Rs 100 per home for the
demo day and WhatsApp drive, a home costs about {rs(U['Cost to acquire a home (society cost spread + drive)']['y1'])}.
Payback on a home: {round(U['Payback on a home (months)']['y1'])} months in year 1, {round(U['Payback on a home (months)']['y3'])} in year 3,
{round(U['Payback on a home (months)']['y5'])} in year 5.

## Referral loops

Neighbour joins and books: +200 coins. Committee signs the society up: +2,000 coins. Vendor recommended and verified:
+300 coins. Committee-to-committee referral is part of the pilot definition of done.

## Risks

Committee decisions take weeks to months (the stress test suggests 1 society per sales person a month in year 1, not 2);
committee turnover; resident adoption below 20%; founders' time (all under 15 hours a week until the cheque).
""")

section(8, "team", "Team", f"""
**What the slide says.** Three founders with one loop: Bhavesh writes the spec and sets the economics, Ashish proves it
with real users and brings the supply, Deven builds it.

## Founders

{tbl(["Founder", "Owns", "Background (from the v1 deck)"], [
    ["Bhavesh", "Product, coin and pricing economics, company, legal and fundraising", "AI and data programs for Amazon, Meta"],
    ["Ashish", "Societies, homes and supply: vendors, bulk rates, service days, building jobs, merchants, later technicians", "Co-built Parkomate to Rs 2.5 crore revenue"],
    ["Deven", "Technology: shared core, HouseCoins ledger, data security", "Full-stack; worked with Razorpay"]])}

## Equity (one line used everywhere)

The three founders hold equal equity (one-third each), vesting over 4 years with a 1-year cliff, tied to the work each
founder owns. Money a founder puts in is a founder loan (repayable, or convertible at the first priced round), not extra
equity. A lawyer drafts it; signing is planned for week 6.

## Time and capacity (honest view)

All three give 12-15 hours a week until the first cheque. Deven has 15 code slices for a 26-week window (about 2 over);
a part-time freelancer joins from about week 9 if fewer than 4 slices ship by week 8, paid from founder capital
(Rs 30,000-50,000 a month). Ashish's list fits only because the home desk, building jobs and the deal pilot run one
after another, and Bhavesh runs the coin sheet and vendor statements during the pilot.

## Hiring after the first cheque

Founders move toward full time with stipends; a second developer, a part-time operations person (trigger: more than 3
societies live) and the first field sales hire. The first technician pair is not expected before year 2-3.

## Gaps investors will see

- Part-time founders until the cheque.
- No dedicated sales hire in the first-cheque use of funds (the model assumes one); fix before the meeting.
- Advisers to add: a CA for GST and coin accounting, a lawyer for coins as loyalty points and data protection, an
  operator from home services.
""")

section(9, "financials", "Financials", f"""
**What the slide says.** Net revenue of **{cr(N['net_revenue']['y5'])} in year 5** on **{cr(N['gmv']['y5'])} of GMV**.
The two raises carry the company to month {int(N['cash_below_zero_month'])}; not profitable within 5 years.

## Five years, base case (Rs)

{tbl(["", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"], [
    ["GMV through the platform", yrow(N['gmv'])],
    ["Net revenue", yrow(N['net_revenue'])],
    ["Own-technician payroll", yrow(N['own_tech_payroll'])],
    ["Total costs", yrow(N['total_costs'])],
    ["Operating result", yrow(N['operating_result'])],
    ["Funding received (year 1 includes Rs 10 lakh founder capital)", yrow(N['funding'])],
    ["Cash at year end", yrow(N['cash_year_end'])],
    ["Share of each home basket captured", yrow(N['basket_captured'], pct)],
    ["Net revenue per signed-up home", yrow(PH, rs)]]).replace(" | Rs", " | Rs")}

## Revenue streams (Rs)

{tbl(["Stream", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"], [[k, yrow(v)] for k, v in N['streams'].items()])}

## Scenarios (year-5 net revenue)

Conservative {cr(N['scenarios_y5']['conservative'])}, base {cr(N['scenarios_y5']['base'])}, aggressive
{cr(N['scenarios_y5']['aggressive'])}. Levers: growth (0.6x / 1x / 1.5x), basket capture (0.7x / 1x / 1.25x), bulk
discount (-4 / 0 / +4 points), leakage (1.4x / 1x / 0.7x), deal volume (0.5x / 1x / 1.5x). Each 5 points of bulk
discount moves year-5 revenue by about Rs 1.5 crore.

## Unit economics per signed-up home

{tbl(["", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"], [
    ["Contribution per home", yrow(U['Contribution per signed-up home'], rs)],
    ["Cost to acquire a home", yrow(U['Cost to acquire a home (society cost spread + drive)'], rs)],
    ["Payback on a home (months)", yrow(U['Payback on a home (months)'], lambda v: "%.1f" % v)],
    ["Net revenue per active society", yrow(U['Net revenue per active society'], rs)]])}

## Runway

- Founder capital Rs 10 lakh covers about {N['founder_runway_months']:.0f} months at Rs 44,000 a month before any raise.
- With Rs 1.5 crore in month 7 and Rs 6 crore in month 16, cash first goes below zero in month
  {int(N['cash_below_zero_month'])}. Team and marketing grow from Rs 6 lakh a month (year 1) to Rs 70 lakh (year 5) [A].
- A third round is needed by about month 30-36. Hiring is tied to revenue per home.

## What is not in the model yet (stress test)

GST on platform-sold services; the cut HouseCoins earn rules; a sales hire and the freelancer in the first-cheque budget;
one booking metric used everywhere.
""")

section(10, "the-ask", "The ask and use of funds", f"""
**What the slide says.** **Rs 1.5 crore** first cheque after pilot 1 (month 6-7) for about 10-15% (roughly Rs 10-15 crore
post-money), then about **Rs 6 crore around month 16**.

## Use of the first cheque (Phase 5 v2)

{tbl(["Use", "Amount", "Share"], [
    ["Team (founder stipends, second developer, operations)", "Rs 72 lakh", "48%"],
    ["Society and household acquisition", "Rs 10 lakh", "7%"],
    ["Tools, cloud, AI, WhatsApp, legal and CA", "Rs 4 lakh", "3%"],
    ["Serving costs", "Rs 2 lakh", "1%"],
    ["Buffer (runway to the next round)", "Rs 62 lakh", "41%"],
    ["**Total**", "**Rs 1.5 crore**", "**100%**"]])}

## What the cheque buys (milestones for the next round)

- 15 societies and about 543 signed-up homes by month 12; 37 active vendors.
- Bookings per active home per quarter, average bulk discount and coin redemption measured monthly.
- Building jobs and pooled orders proven or dropped (the hybrid decided on data).
- Stage 2 volume tiers live with at least one vendor.
- A GST structure that leaves a positive margin, in writing from a CA.

## Why two steps, not Rs 5 crore now

The v1 plan asked for Rs 4-6 crore before any data; the v1 stress test called it too big for the stage. A smaller first
cheque on booking data prices the company better and the second round is raised on 5-10 societies of evidence.

## Who we are talking to

Idea and pre-seed funds that write cheques of this size: AJVC, 100X.VC, First Cheque, Eximius, Antler, ConsumerX,
Anicut, Kae, Multiply, and operator angels from home services and society apps.

## If the data is thin by week 20

Raise Rs 50-75 lakh from operator angels or an accelerator first, extend the pilot to 3 societies, and approach funds at
month 9-10 with 6 months of bookings.

## Fixes to the use of funds before meetings (stress test)

Add a field sales person (about Rs 40,000-50,000 a month) or lower the model's growth for months 7-15; cost the
freelancer (about Rs 1.3-2.1 lakh for weeks 9-26) from founder capital.
""")

# ---------------------------------------------------------------- VC questions
# columns: category, question, why, answer, evidence, gap, prep, owner, priority
Q = []


def q(cat, question, why, answer, evidence, gap, prep, owner, prio):
    Q.append([cat, question, why, answer, evidence, gap, prep, owner, prio])


q("Problem", "How do you know families lose Rs 15,500-43,000 a year?", "The headline number must survive diligence.",
  "We lead with the low case. The table is bottom-up per leak; 10 home audits replace it by week 6.",
  "Phase 1 v2 loss table; recoverable Rs 7,250-19,600", "All figures are estimates today.",
  "Run the 10 home audits; quote the median recoverable loss.", "Ashish", "High")
q("Problem", "Is this a painkiller or a vitamin? Who wakes up wanting this?", "Habit apps die without urgent pain.",
  "The urgent moments are a breakdown, a dues deadline or a renewal; we turn each into a booking at a bulk rate.",
  "Home desk: share of 50 homes booking in 4 weeks (target 15%)", "No booking data yet.",
  "Show home desk bookings and repeat bookings by week 5.", "Ashish", "High")
q("Problem", "Why will a family give you its appliances, documents and parents' data?", "Trust and privacy risk.",
  "Ad-free, never sells data, consent ledger, minimum data. Coins reward setup.",
  "Product principles; C1 consent ledger", "No lawyer review yet.", "Lawyer note on data protection before the pilot app.", "Bhavesh", "Medium")
q("Market", "Your TAM is %s of GMV. How much of that can you actually keep?" % cr(MKT['tam'], 0),
  "VCs discount GMV-based TAMs.", "At the year-5 rate we keep about 9 paise per rupee of capturable spend: %s of platform revenue." % cr(m['tam_revenue'], 0),
  "Model B; seed/market.json", "The 9% rate blends capture and take, neither measured.", "Show the rate as a range from the scenarios.", "Bhavesh", "Medium")
q("Market", "Why is Rs 28,380 the capturable spend per home?", "The spend figure drives every market number.",
  "Rs 17,060 basket at list prices across 11 trades + Rs 2,320 building jobs + Rs 9,000 pooled staples.",
  "Basket tab; Urban Company Mumbai rate cards", "Rs 9,000 of staples is the weakest part.", "Survey 30 homes for real yearly spend by trade.", "Ashish", "Medium")
q("Market", "Why Mumbai first, and how do you expand?", "Geography sets the SAM.",
  "1.27 lakh societies in Maharashtra, 70% in MMR; density per building matters more than cities.",
  "Free Press Journal; Housing.com", "No expansion plan beyond MMR yet.", "One slide on city 2 criteria (society density, vendor supply).", "Bhavesh", "Low")
q("Market", "Your SOM is only 0.74% of SAM in 5 years. Is the ambition big enough?", "They want venture scale.",
  "The SOM is the model's own output (about 1,000 societies), not a target; the aggressive case is %s of year-5 revenue." % cr(N['scenarios_y5']['aggressive']),
  "Model C scenarios", "Base case alone is not venture scale.", "Show what has to be true for 10x (capture, cities).", "Bhavesh", "Medium")
q("Competition", "Mygate has Rs 225 crore and 5.7 million homes. Why won't they do this?", "The obvious incumbent question.",
  "They fund themselves with ads and sell gate security; 44 of their 145 recent low reviews name ads. Bulk-rate bookings with an ad-free promise conflict with their model.",
  "Google Play reviews read 17 Dec 2026", "They could copy bookings quickly.", "Prepare the density answer: buildings where 40% of flats book through us.", "Bhavesh", "High")
q("Competition", "Why won't Urban Company give buildings a bulk rate?", "UC is the service leader.",
  "UC sells single jobs to individual homes at list price; our unit is the building, and the committee brings it.",
  "UC FY25: Rs 1,144 crore revenue, 82% NTV from repeat users", "UC quality is strong (4.8 stars).", "Show a service-day price vs a UC price for the same job.", "Ashish", "Medium")
q("Competition", "What stops a society app from adding HouseCoins?", "Is the moat a feature?",
  "Coins are not the moat; the bulk rate funded by building volume is. Coins are how the family feels it.",
  "AC example: Rs 750 -> Rs 675 + 75 coins", "Moat is unproven until density exists.", "Track bookings per building, not per city.", "Bhavesh", "Medium")
q("Business model", "Which of your three options actually works?", "Three options can look like no decision.",
  "We run all three by hand in the first 26 weeks and keep what passes its test; the hybrid is the base case.",
  "Per home year 3: Rs %s / %s / %s; hybrid Rs %s" % tuple(ind(o['per_home']['y3']) for o in (o1, o2, o3, oh)),
  "Each option alone loses more money.", "Put pass marks and dates for each option on one page.", "Bhavesh", "High")
q("Business model", "Rs %s per home in year 3: half of it is untested. Why should we believe it?" % ind(PH['y3']),
  "Stress test found building jobs and deals carry half.", "We show two numbers: proven lines only (about Rs 450-500) and the hybrid. Building jobs and deals are upside until tested.",
  "Building Rs %s, deals Rs %s a home in year 3" % (ind(U['  from building services']['y3']), ind(U['  from neighbourhood deals']['y3'])),
  "No committee has bought a job yet.", "Week 10 building job; week 19 pooled order.", "Ashish", "High")
q("Business model", "What is your take rate?", "Benchmark against marketplaces.",
  "About 10% of service GMV in year 1 rising to about 18% in year 5 (vendor margin plus own technicians); net revenue is about 5-6% of total GMV including deals.",
  "Basket tab take rate; Streams", "Take rate depends on the GST structure.", "Recompute after the CA opinion.", "Bhavesh", "Medium")
q("Business model", "Is the vendor subscription paid ranking?", "Ad-free promise vs revenue.",
  "No. Subscription buys tools, statements and faster payouts, never job allocation.",
  "Phase 7 risk 11", "The concept doc still says subscribers get more jobs.", "Rewrite subscription benefits in the concept doc.", "Bhavesh", "Medium")
q("GST and regulation", "Who owes GST on a service sold through you, and what does it do to the margin?",
  "Stress test risk 1: it can erase the margin.",
  "If we are the seller of an unregistered vendor's service at a GST-inclusive price, the AC margin goes from about Rs 61 to about minus Rs 41. Options: commission model with registered vendors, GST on top, deeper discounts, lower caps.",
  "Phase 7 worked example", "No CA opinion yet; every margin in the deck is before GST.", "CA opinion in weeks 2-3; model a GST line per trade and a seller/commission switch.", "Bhavesh", "High")
q("GST and regulation", "Are HouseCoins a wallet under RBI rules?", "Prepaid instruments are regulated.",
  "No: not purchasable, not cashable, not transferable, platform-only loyalty points that expire in 12 months.",
  "C7 rules (Phase 2 v2)", "No lawyer note yet.", "Lawyer note on coins as loyalty points before launch.", "Bhavesh", "High")
q("GST and regulation", "Pooled food orders: who is liable for food safety?", "Deals touch FSSAI rules.",
  "Merchants hold the licence and deliver; we pool demand and payment. No deal runs before the legal check.",
  "Phase 2 module 12 checks", "Not checked yet.", "Include food licensing in the CA and lawyer brief.", "Bhavesh", "Medium")
q("HouseCoins", "Coin liability reaches %s in year 5. Is that a hidden debt?" % cr(N['coin_liability']['y5']),
  "Liabilities on the balance sheet.", "It is overstated: the model uses the old earn rules (homes earn 5-6x what they can spend). Phase 4 cuts setup to about 1,000 and monthly to about 35.",
  "HouseCoins tab", "Model not yet updated with the cut rules.", "Recompute liability with the cut rules before meetings.", "Bhavesh", "High")
q("HouseCoins", "What do coins cost you?", "Rewards can eat the margin.",
  "Coins burned are about %s of service GMV and are already deducted inside every margin; a cap per trade never exceeds the vendor discount minus our margin." % pct(N['coins_burned_share_gmv']),
  "C7 rule: cap <= discount - margin", "If discounts fall short, caps must drop.", "Show caps by trade next to written rates.", "Bhavesh", "Medium")
q("HouseCoins", "Won't coins feel fake if balances are huge but you can only use 10%?", "Consumer trust.",
  "We show rupees saved, not big balances, and cut earn rules so earn and burn are closer.",
  "Phase 4 v2 earn rules", "Untested with residents.", "Ask home desk families how they read coins.", "Ashish", "Medium")
q("Unit economics", "What is the payback on a home and a society?", "Core efficiency test.",
  "Payback on a home: %.0f months in year 1, %.0f in year 3, %.0f in year 5; a home costs about Rs 833 to acquire." % (
      U['Payback on a home (months)']['y1'], U['Payback on a home (months)']['y3'], U['Payback on a home (months)']['y5']),
  "Unit economics tab", "Year-1 payback is long because revenue per home starts low.", "Show payback by cohort once the pilot runs.", "Bhavesh", "Medium")
q("Unit economics", "What is your leakage? Won't vendors take repeat jobs off-platform?", "The classic marketplace leak.",
  "Modelled at 25% of repeat jobs in year 1, falling to 10%. Defences: coins only in-app, service history, re-do guarantee, care plans, volume tiers, own technicians.",
  "Streams: leakage already deducted", "GST makes the platform price higher than a direct call, raising the incentive to leak.", "Measure leakage with vendor reports and a quarterly survey.", "Ashish", "High")
q("Unit economics", "Do bulk discounts of 20% really exist?", "The margin rests on them.",
  "We are collecting written rates from 8 vendors in 4 trades by week 4; service days target 25-30%.",
  "Phase 6 week 4 milestone", "No written rates yet.", "Bring signed rate cards to the meeting.", "Ashish", "High")
q("Unit economics", "Own technicians: why would you take on payroll?", "Ops-heavy models scare investors.",
  "Only after a cluster shows 70+ AC-equivalent jobs a month for 3 months; a pair breaks even at about %.0f jobs a month and earns about 4-5x the vendor margin." % N['supply']['break_even_jobs_per_month'],
  "Supply tab", "Seasonality: AC peaks March-May; 80% utilisation may be high (65% more defensible).", "Show the pair economics at 65% utilisation.", "Bhavesh", "Low")
q("Go to market", "How long does a committee take to say yes?", "Sales cycle sets growth.",
  "We assume 2 societies per sales person a month after the raise; the stress test suggests 1 in year 1. Founders' own societies first, then committee referrals.",
  "Assumptions: new societies per sales person", "No sales cycle data yet.", "Log every committee meeting with dates from week 1.", "Ashish", "High")
q("Go to market", "What share of a society's flats actually sign up?", "Adoption drives everything.",
  "25% in the first 3 months, 45% after; 60% of signed-up homes active in a month.",
  "Assumptions: adoption", "Untested.", "Pilot 1 drive targets 20-25% in month 1, 40% by month 3.", "Ashish", "High")
q("Go to market", "What happens when the committee changes?", "Committee turnover risk.",
  "We want a society resolution and a second champion in every building; residents keep their homes on the app.",
  "Phase 7: not yet addressed", "No mitigation in the plan yet.", "Add resolution and second champion to the pilot kit.", "Ashish", "Medium")
q("Go to market", "What is your CAC and how will it change?", "Efficiency of growth.",
  "Rs 8,000 per society before the raise, Rs 33,000 after with sales; about Rs 833 a home including the drive.",
  "Assumptions: costs", "Rs 25,000 of sales cost per society is an estimate.", "Track real cost per society signed.", "Bhavesh", "Medium")
q("Traction", "What traction do you have today?", "Always asked first.",
  "Pre-launch. Week 1 home desk for 50 flats is running; first margin targeted in week 3; investor conversations start in week 12 on desk data.",
  "Phase 6 v2 timeline", "No bookings yet.", "Do not pitch funds before week 12 data.", "Bhavesh", "High")
q("Traction", "Which metric should we watch?", "One north-star metric.",
  "Bookings per active home per quarter, with average bulk discount and coin redemption beside it.",
  "Phase 7 inconsistency fix", "Deck, model and roadmap use different booking metrics.", "Use one metric everywhere.", "Bhavesh", "Medium")
q("Team", "You are all part-time. When do you go full-time?", "Commitment.",
  "All three give 12-15 hours a week until the first cheque, then move toward full-time with stipends from the cheque.",
  "Phase 4 v2", "Part-time founders are a red flag for most funds.", "State dates for full-time in the term sheet discussion.", "Bhavesh", "High")
q("Team", "Can one part-time engineer build all this?", "Execution risk.",
  "Manual first; 15 slices; freelancer from week 9; notices cut before anything on the money path.",
  "Phase 2 and 4 capacity check", "Freelancer not costed before the cheque.", "Budget Rs 1.3-2.1 lakh from founder capital.", "Deven", "High")
q("Team", "How is equity split, and what if one founder puts in money?", "Cap table hygiene.",
  "Equal thirds, 4-year vesting, 1-year cliff; money in is a founder loan, not extra equity.",
  "Phase 4 v2 equity line", "Agreement not signed.", "Sign by week 6.", "Bhavesh", "High")
q("Financials", "When do you break even?", "Path to profitability.",
  "Not within 5 years in the base case; year-5 operating result %s. A third round by month 30-36." % money(N['operating_result']['y5']),
  "Costs and runway tab", "Burn grows with team and marketing.", "Show the levers (capture, discount) that bring breakeven forward.", "Bhavesh", "High")
q("Financials", "How long does the money last?", "Runway.",
  "Cash first goes below zero in month %d after the Rs 1.5 crore and Rs 6 crore rounds." % int(N['cash_below_zero_month']),
  "Costs and runway tab", "Assumes the second round closes in month 16.", "Show the plan if round 2 slips 6 months.", "Bhavesh", "High")
q("Financials", "What is your downside case?", "Investors underwrite the low case.",
  "Conservative year-5 net revenue %s vs base %s." % (cr(N['scenarios_y5']['conservative']), cr(N['scenarios_y5']['base'])),
  "Model C", "Conservative case needs more capital for the same team.", "Pair the conservative case with a slower hiring plan.", "Bhavesh", "Medium")
q("Financials", "Is basket capture of 26% in year 3 realistic?", "Stress test: aggressive.",
  "It is the key lever; 15-25% is more defensible. The sensitivity table shows revenue at lower capture.",
  "Model C sensitivity", "Unmeasured.", "Show the 15-25% case beside the base.", "Bhavesh", "High")
q("Raise", "Why Rs 1.5 crore, and why at Rs 10-15 crore post-money?", "Valuation discipline.",
  "Enough for 3 pilots to 15 societies with 41% buffer; ownership of 10-15% is standard for an idea-stage cheque.",
  "Phase 5 v2 use of funds", "No priced comparables gathered.", "Collect 5 comparable pre-seed rounds.", "Bhavesh", "Medium")
q("Raise", "Your use of funds has no sales hire, but the model grows with one. Which is right?", "Inconsistency.",
  "We will add a field sales person (Rs 40,000-50,000 a month) or lower months 7-15 growth.",
  "Phase 7 inconsistencies", "Currently inconsistent.", "Fix before any meeting.", "Bhavesh", "High")
q("Raise", "What will you have proven by the next round?", "Milestones for round 2.",
  "15 societies, about 543 homes, written bulk rates, bookings per home, which options of the hybrid work, a GST structure with a positive margin.",
  "Phase 3 v2 month-12 targets", "Dependent on pilot data.", "Put milestones on the ask slide.", "Bhavesh", "Medium")
q("Risks", "What kills this company?", "They want to see you know.",
  "GST erasing the margin; families not booking through the app; building jobs and deals not materialising; founders' capacity; the first cheque not closing by month 7.",
  "Phase 7 top 10 risks", "Several are unmitigated today.", "One page: each risk, test and date.", "Bhavesh", "High")
q("Risks", "As the seller, who pays for a damaged AC?", "Seller-of-record liability.",
  "Re-do guarantee with limits, vendor insurance or a platform policy, photo proof on every job.",
  "Phase 7 risk 9", "No insurance quote yet.", "Get one insurance quote.", "Ashish", "Medium")
q("Exit", "Who buys you, or how do you get to an IPO?", "Return path.",
  "Society apps, home-service platforms and fintechs that want a household's recurring spend; Urban Company's listing shows the public-market path.",
  "Competition doc", "Speculative at this stage.", "Keep it to one sentence.", "Bhavesh", "Low")

for i, r in enumerate(Q, 1):
    r.insert(0, i)
