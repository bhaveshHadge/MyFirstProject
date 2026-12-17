# 03 The solution

ResponsibilityHub fundraise pack v2 · slide 3 of 10 · 17 Dec 2026 · numbers from Phase 3 v2 (base case)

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

| Item | Rs |
|---|---|
| Listed price | 750 |
| Vendor bulk rate (20% below list) | 600 |
| Family pays | 675 cash + 75 coins |
| Payment gateway (2% of cash) | 13.50 |
| Platform margin | about 61 |
| Stage 2 volume tier (vendor at 100 jobs a month, Rs 550) | about 111 |
| Own technician (stage 3), contribution before payroll | about 611 |

**Before GST.** The stress test (Phase 7 v2) found that if the platform is the seller and owes 18% GST on a GST-inclusive
price from unregistered vendors, this margin becomes about minus Rs 41. A CA opinion on seller vs commission structure is
the first task (see the VC stress test sheet, item GST-1).

## Three supply stages

| Stage | Supply | Trigger to move up |
|---|---|---|
| 1 Bulk-rate vendor | Agreed bulk rate per trade (e.g. Rs 600 on Rs 750) | Start of pilot |
| 2 Volume-tier vendor | Rate steps down with monthly volume (Rs 600 / 550 / 525) | A vendor passes about 50 jobs a month for 2 months |
| 3 Own technicians | Technician + helper pairs, multi-trade | A 2-3 society cluster shows 70+ AC-equivalent jobs a month, steady 3 months |

A pair costs about Rs 5,00,000 a year and breaks even at about
68 AC-equivalent jobs a month. The model hires its first pair in year 3.

## What we build first (BUILD NOW, 26 weeks)

Shared core (login, responsibility engine, WhatsApp reminders, vault and photo capture, UPI payments, the HouseCoins
ledger with coins at checkout); Society Desk (complaints, notices) and Dues lite; My Family lite; Home & Equipment;
Services for 4 trades (AC, RO, pest control, deep cleaning) with service days. Building jobs and neighbourhood deals run
**by hand** first (week 10 and week 19) before any code.

## Product principles

Nothing to remember; set up in minutes; one owner per responsibility; help one tap away at a fair price; discipline is
rewarded; ad-free and data-safe (no ads, no paid ranking, data never sold; offers only when matched and labelled).

_Projections come from the founders' own assumptions in the Phase 3 v2 model (base case). They are a plan, not a forecast, and not investment advice. Figures marked [A] are assumptions to test in the pilot._