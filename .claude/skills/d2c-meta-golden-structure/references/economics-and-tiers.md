# Economics and tiers

`help/<id>` means `https://www.facebook.com/business/help/<id>`. Read 31 Oct 2026 unless marked. The multipliers 0.8, 1.3, 3, 5, 10 and 20 orders, and the tier bands, are heuristics, not Meta's. Calibrate them with real account data when you have it: that beats every public benchmark here, especially for India.

## Contents

1. Break-even in full
2. Worked examples (modelled, not real accounts)
3. Tier derivation and the full pillar table
4. How much a read can tell you
5. What the literal playbook rule does
6. Benchmarks, with dates
7. How much of a high ROAS is warm traffic
8. MER and repeat purchase
9. Translating a budget between markets
10. Free layers, basket lever, marketplace leak

---

## 1. Break-even in full

| Term | Formula | Notes |
|---|---|---|
| Order value, V | Average value as Meta reports it | Check in Events Manager: VAT or GST in or out; delivery in or out |
| Net revenue | V ÷ (1 + tax), if V includes tax | Name the basis next to every ROAS |
| Contribution per order placed, C | (1 − u)(net − COGS) − delivery − packaging − fees − u × return cost | u = share of orders placed that are returned or undelivered |
| Break-even CPA | C ÷ (1 + location fee) | Location fee sits on top of budget (help/1238737454289085) |
| **Break-even ROAS, BE** | V ÷ break-even CPA | Not 1 ÷ gross margin |
| Floor at first read | 0.8 × BE | The 0.8 allows for noise at about 8 to 10 orders |
| **Scale line** | 1.3 × BE | Allow 1.25 to 1.5: higher when overheads are high or cash is short |
| Target CPA | Break-even CPA ÷ 1.3 | |
| Retargeting floor | BE ÷ 0.6 | Reported ROAS, one agency's factor (section 7). Replace it if you test |
| Repeat-buying credit | Lower the prospecting floor only with own 90-day data | See section 8 |

**The per-order-placed assumption.** This formula assumes Meta's purchase count is taken when the order is placed. We did not read that on a Meta page. Check it against the store's own orders. It matters most for COD, where an RTO order may already have been counted.

**Location fees** read 31 Oct 2026 (help/1238737454289085): Austria 5%, France 3%, Italy 3%, Spain 3%, Türkiye 5%, UK 2%. None listed for the US or India on that page. GST on Meta spend in India was not researched: ask the accountant whether it belongs in the formula.

## 2. Worked examples (modelled, not real accounts)

Inputs for A and B are assumptions: 18% GST inside the price, gross margin measured on net revenue, 2% payment fee, u = 15%. Delivery, packing and return cost are INR 60, 15, 60 for A and INR 90, 30, 90 for B. C is a modelled UK homeware business on a VAT-inclusive value.

| | A: INR 800, 70% GM | B: INR 2,500, 50% GM | C: GBP 85, UK homeware |
|---|---|---|---|
| Net revenue after tax | 678 | 2,119 | 70.83 |
| COGS | 203 | 1,059 | 25% of net |
| Contribution per order placed | **303** | **717** | **38.64** after fee |
| Contribution margin on value | 37.9% | 28.7% | 45.5% |
| 1 ÷ gross margin (the naive answer) | 1.43 | 2.00 | n/a |
| **Break-even ROAS** | **2.64** | **3.49** | **2.20** |
| Floor, 0.8 × BE | 2.11 | 2.79 | 1.76 |
| **Scale line, 1.3 × BE** | **3.43** | **4.53** | **2.86** |
| Target CPA | 233 | 551 | 29.72 |
| Stop 1, 3 × BE CPA | 910 | 2,151 | 116 |
| Stop 2, 5 × BE CPA | 1,517 | 3,585 | 193 |
| Stop 3, 10 × BE CPA | 3,034 | 7,169 | 386 |
| Scale read, 20 × target CPA | 4,668 | 11,030 | 594 |
| BE if u is 30% | 3.58 | 4.59 | n/a |

**What this shows.**
- Gross margin is the wrong input. Low order values lose most, because delivery is a fixed cost.
- In India, RTO alone moves break-even by about 1x. Published figures are loose but high: 20% to 30% national; home furnishings 10% to 25%; beauty 5% to 15%; fashion 25% to 40% ([Base, 21 Sep 2026, a compilation](https://base.com/en-IN/blog/rto-rates-in-india/)); 39.2% at festive peak and 21.0% in March for brands using its recommended fixes ([Unicommerce, 2026](https://unicommerce.com/india-d2c-report-2026-april/)). Tier 2 and 3 markets carry more COD, so a regional push needs its own break-even.
- A fixed 3.5x floor equals break-even for B, but it stops every profitable ad set between 2.2x and 3.5x for C.

## 3. Tier derivation and the full pillar table

**B = daily budget ÷ target CPA** (or actual CPA if higher). Purchases a month ≈ 30 × B. **Tier takes the lower of this and recent actual purchases**, so a large budget on a new store cannot flatter.

Why those bands:
- **About 30 a month:** 7 orders a week, so a week's ROAS is ± 74%. Below this, weekly reading means nothing, and Meta's own remedy is to optimise for an earlier event (help/269269737396981).
- **About 105 a month:** half of Meta's learning exit (help/112167992830700), ± 40% a week.
- **About 217 a month:** one ad set can reach 50 a week (help/112167992830700). Value optimisation needs about the same: 100 events with 5 distinct values in 14 days (help/571188993373447, read 5 Oct 2026).
- **About 300 a month:** Meta's ten-times guidance (help/355670007911605).
- **About 1,000 a month:** 4.6 ad sets can reach 50 a week, ± 13% a week, and a lift test can reach Meta's 500 conversions (help/221353413010930).
- **About 1,730 to 2,170 a month:** every ad set in an 8 to 10 ad set build can leave learning.

| Tier | Purchases a month | B | Ad sets at 50 a week | Error on one week's ROAS |
|---|---|---|---|---|
| T0 Pre-signal | under 30 | under 1 | under 0.2 | worse than ± 74% |
| T1 Thin | 30 to 100 | 1 to 3.5 | 0.1 to 0.5 | ± 74% to ± 40% |
| T2 One engine | 100 to 300 | 3.5 to 10 | 0.5 to 1.4 | ± 40% to ± 23% |
| T3 Few engines | 300 to 1,000 | 10 to 33 | 1.4 to 4.6 | ± 23% to ± 13% |
| T4 Full | 1,000+ (1,730 to 2,170 for 8 to 10 ad sets) | 33+ (57 to 72) | 4.6+ | ± 13% or better |

**Two formulas, two jobs.** B and the tier use purchases, because they ask how much a read can tell you. Ad sets supported uses the cost of the event you optimise on, because it asks what the budget can feed.

**Verdict by element.**

| Playbook element | Verdict | Reason |
|---|---|---|
| Hero products | Keep the idea | Without orders, rank by contribution, stock, photos and claim safety |
| Mostly hero, some new products | Adapt | 100/0 at T0. The 20% evidence is about creative tests |
| 65/35 catalogue and video | Reject as a rule | We found no independent evidence for it. Set a creative mix from the account |
| Persona ad sets | Creative in one ad set until T3 | Our read: if persona ad sets share creative, Meta's example of what to combine applies (help/2419480091640105) |
| Video + static + UGC | Adapt | Real, rights-cleared assets only |
| Weekly refresh | By tier | On a trigger at T0 and T1; through Creative test where volume can read it |
| Catalogue engine | Depends | On tier, feed honesty and event checks. Do not treat it as reliable |
| Hooks | Reject as a budget line | Optional creative test under the six questions |
| Retargeting | Adapt | Hard limit, sized by pool, none at T0, value rule first where offered |
| Existing posts | Depends | Claims, audio, real engagement |
| Regional | Depends | Zero for single-language markets |
| Scale at a fixed ROAS | Reject the number | Multiple of break-even, on enough orders |
| +20% step | Keep the step | Cadence is weekly by default |
| Duplicate winners | Reject | Only to change one variable |
| Kill at a fixed ROAS | Reject | Staged rule, at least 7 days |
| Push winners into the engine | Adapt by tier | T0 and T1 add the ad and accept the restart. T2 up: Creative test if offered |

## 4. How much a read can tell you

With n orders, each of average value, the 95% range on observed ROAS is roughly ± 1.96 ÷ √n. If order values vary with coefficient of variation cv, it is ± 1.96 × √((1 + cv²) ÷ n). Assumes orders arrive at random at a steady rate (Poisson). Real results are noisier, and learning-phase CPAs tend to run high, so these are if anything generous.

| Orders | Exact 95% range, as a multiple of what you observed | Approx ± |
|---|---|---|
| 1 | 0.03 to 5.57 | 196% |
| 3 | 0.21 to 2.92 | 113% |
| 5 | 0.32 to 2.33 | 88% |
| 10 | 0.48 to 1.84 | 62% |
| 20 | 0.61 to 1.54 | 44% |
| 30 | 0.67 to 1.43 | 36% |
| 50 | 0.74 to 1.32 | 28% |
| 100 | 0.81 to 1.22 | 20% |

So an observed 3.5x on 4 orders is consistent with a true 0.95x to 8.96x.

**Telling two levels apart.** Orders needed at the lower level ≈ ((1.645 + 0.842) ÷ (2 × (√ρ − 1)))², where ρ = high ÷ low (one-sided 5%, 80% power). Break-even against the scale line (ρ = 1.3) takes **about 79 orders**, whatever the business.

**The stop rule on the break-even base** (cumulative, by 10 × BE CPA; calculated):

| True result | Stopped at 3 × | at 5 × | at 10 × | Total |
|---|---|---|---|---|
| 20% above the scale line | 0.9% | 0.2% | 1.1% | about 2% |
| On the scale line (1.3 × BE) | 2.0% | 0.6% | 4.5% | about 7% |
| Exactly break-even | 5.0% | 2.0% | 17.5% | about 25% |
| 0.7 × BE | 12.2% | 6.3% | 43.2% | about 62% |
| 0.5 × BE | 22.3% | 12.3% | 52.8% | about 87% |

**The honest trade-off.** This spends more per decision than a fixed cheap kill rule. It stops clear losers about as well, lets more moderate losers through, and stops good cells far less often. Modelled on count noise, not measured: on an INR 800 order with break-even 2.64, a true 2x is killed about 89% of the time by the literal rule at INR 1,000, and stopped about 53% of the time by this one by INR 3,034. If the owner can only afford a tiny spend per test, they cannot run this kind of test: pool the spend into fewer cells, read an earlier event, or do not advertise yet.

These come from the author's calculator, which is not installed here.

**At large budgets.** Where every stop spend passes before day 7, the full week is the first read, and it holds many more orders. On count noise alone, an India skincare model at INR 5,000 a day reads about 100 orders at break-even: a true break-even is stopped about 2% of the time, and a cell exactly on the scale line reaches it about half the time. The calculator prints this for any business. Real results are noisier.

**The scale read.** At 20 target CPAs, "20 or more orders" fires about 82% of the time at 1.2 × target, 53% on target, 15% at break-even and under 1% at 0.7 × BE.

## 5. What the literal playbook rule does

The playbook kills below 3.5x after INR 1,000 and scales at 5x. Poisson, every order at the average value:

| Order value | Orders at 3.5x | Kill if orders are | Scale if orders are | Chance a true 5x is killed | Chance a true 3.5x looks like a scale |
|---|---|---|---|---|---|
| INR 800 | 4.4 | 4 or fewer | 7 or more | 25% | 15% |
| INR 1,000 | 3.5 | 3 or fewer | 5 or more | 27% | 28% |
| INR 1,500 | 2.3 | 2 or fewer | 4 or more | 35% | 21% |
| INR 2,500 | 1.4 | 1 or fewer | 2 or more | 41% | 41% |

These are a model of one check, not measured results, and the four rows are point values. Orders are whole numbers, so the chance jumps with order value: 17.9% to 45.6% across INR 800 to 2,500, and about 9% to 28% from INR 300 to 750. Order values that vary smooth it: about 24% to 41% across INR 800 to 2,500 at a coefficient of variation of 0.25 to 0.5, and higher with a wider spread (about 34% to 49% at 1.0, simulated).

At INR 2,500, one order separates kill from scale. With 8 true 3.5x ad sets at INR 1,000 order value, at least one looks like a winner 92% of the time. Telling 3.5x from 5x properly takes about 41 orders, or 9 to 29 times the INR 1,000. Translated at ECB rates of 30 Oct 2026, INR 1,000 is GBP 7.86 or USD 10.53, which on a GBP 85 order is a fifth of one break-even CPA.

**Pillar results a week at INR 300 per result:** persona ad set at an even INR 300 a day (our assumption: the playbook gives INR 1,200 under a campaign budget across four ad sets, which may not split evenly), 7.0; catalogue at INR 2,200, 51; hooks at INR 550, 12.8; retargeting at INR 700 as one ad set, 16.3; regional at INR 350, 8.2. The whole INR 5,000 in one ad set, 117. At INR 500 per result nothing leaves learning but the single-ad-set build. Built literally, about 10 ad sets (our count; the playbook does not state one) need about 2,170 purchases a month for all to leave learning.

**A fair note.** Meta says Learning limited is not a penalty, and many accounts run that way. But it also says results in learning are not necessarily indicative of future performance (help/112167992830700), and that is exactly when the rule fires.

## 6. Benchmarks, with dates

| Market | Category | Meta ROAS | Basis | Period | Source |
|---|---|---|---|---|---|
| Not split by country | All | 1.88 (CPA $38.99, CVR 1.53%, AOV $73.36) | Median, 40,000+ brands; window not stated | Aug 2025 to Jul 2026 | [Triple Whale](https://www.triplewhale.com/blog/facebook-ads-benchmarks) |
| Same | Home & Garden | 2.25 | Same; wider than home décor | Same | Same |
| Same | Apparel | 2.24 | Same | Same | Same |
| Same | Beauty | 1.54 | Same | Same | Same |
| Same | Health & Wellness | 1.44 | Same; no clean supplements median found | Same | Same |
| US DTC | Prospecting / non-acquisition | 1.83 / 5.88 reported; 2.07 / 3.53 incremental | 299 brands, $231M, 7-day click | Q1 2026 | [CTC](https://commonthreadco.com/pages/q1-2026-channel-mix-benchmark) |
| US DTC | Account | 2.37 reported; 2.87 incremental | 46 geo-holdouts, $15M to $100M brands | Jan to Apr 2025 | [Stella](https://www.stellaheystella.com/blog/incrementality-study-how-incremental-is-meta-really) |
| UK | All tracked | 2.01 Sep, 1.92 Aug, last click | Thin; last click undercounts Meta | 2026 | [IRP Commerce](https://www.irpcommerce.com/en/gb/ecommercemarketdata.aspx) |
| India | Mostly health and wellness | 1.57 spend-weighted, 0.94 to 2.54 | One agency's own 8 accounts, undated | Undated | [Miracle Studio](https://creative.miraclestudio.in/blog/meta-ads-d2c-playbook-2026) |
| EU | Any | No sample-backed figure found | | | |

Pattern worth quoting: sources that disclose a sample report 1.86x to 2.19x, and those that do not report 2.5x to 3.71x ([Makometrics](https://makometrics.com/blog/facebook-ads-roas-benchmark)).

**Sanity check on any claim:** ROAS = AOV × CVR × CTR × 1,000 ÷ CPM. Then ask: which window, which audiences, new or returning, what spend, how many orders, what MER?

**India's CPM data is soft.** One source prints India months from $0.36 to $5.02. Meta publishes no absolute CPMs by country that we could find.

## 7. How much of a high ROAS is warm traffic

- [CTC, Q1 2026](https://commonthreadco.com/pages/q1-2026-channel-mix-benchmark): retargeting and retention is 4.3% of Meta spend and 12.6% of Meta-attributed revenue, falling to 7.1% after incrementality factors. Its factor on that line is 0.60, which is where BE ÷ 0.6 comes from. It covers retargeting and retention together, so it is broader than retargeting alone, and it is one agency's factor.
- On those figures, 14% retargeting lifts reported ROAS from 1.83 to 2.40 (up 31%) but incremental ROAS only from 2.07 to 2.27 (up 10%). Those rates would also fall as the share rises.
- [Haus, 640 tests, 28 Jul 2025](https://www.haus.io/blog/the-meta-report-lessons-from-640-haus-incrementality-experiments): retargeting about 15% of delivered Meta spend. Advantage+ reported 2.4% higher ROAS but DTC incremental ROAS was 12% lower; 58% of brands did better on manual, so 42% went the other way. Average brand there spends $14M a year on Meta.
- [Stella, 46 studies](https://www.stellaheystella.com/blog/incrementality-study-how-incremental-is-meta-really): no consistent link between platform ROAS and incrementality.
- [Gordon, Moakler and Zettelmeyer](https://arxiv.org/abs/2201.07055): 663 Facebook experiments, median lower-funnel lift 5%, against 24% and 64% from the best non-experimental methods.
- **Conversion Lift**, the real experiment: eligibility about $5,000 and 500 conversions (help/221353413010930); recommended power at least $10,000, 10% holdout and more than 500 conversions (help/4264682973751516); at least 28 days (help/1598740610886911). Below that, every incrementality figure here is borrowed from much larger US brands. We found no public study for India.
- **Free side read:** Columns › Compare attribution models › Incremental (help/1271619100603114). Modelled, with no stated minimum: on a handful of orders read little into it.

## 8. MER and repeat purchase

- **MER = total revenue ÷ total ad spend** across all channels. CTC's median across 299 brands is 4.23x, and it warns that very high MER often reflects Google-led demand capture.
- **Incremental MER** = (revenue this period − pre-ad baseline) ÷ ad spend. Break-even MER is the same as BE ROAS.
- For a store with almost no sales before ads, own-store revenue ÷ ad spend is already close to an incrementality read.
- **Foxwell's card** ([source](https://www.foxwelldigital.com/blog/how-to-scale-meta-ads-without-blowing-up-your-cpa), year not printed, footer 2026): contribution margin after ads above 15%; new-customer CAC at most 70% of first-order gross profit; 90-day gross profit at least 2 × CAC; payback inside 30 days; new-to-returning between 60/40 and 70/30. Use it as the check before giving prospecting any credit for repeat purchase.
- Repeat credit: allowed CPA = first-order contribution × (1 + repeat orders per customer in 90 days), from own cohort data only. At 0.2 repeat orders, a break-even of 2.59 falls to 2.16.
- Subscriptions: set lines on the first order until own cohort data proves retention. Count new subscribers' first orders in MER, because renewals flatter it. Auto-renewal law is in `gates-and-markets.md` where researched, and is otherwise a lawyer's question.

## 9. Translating a budget between markets

Do it by B, never by FX. INR 5,000 a day converts to GBP 39.30 or USD 52.66 at ECB rates of 30 Oct 2026, but it buys 20,000 to 39,000 impressions in India. The same reach costs about GBP 156 to 387 a day in the UK and USD 466 to 913 in the US (third-party CPMs, [Lebesgue, 27 Jul 2026](https://lebesgue.io/facebook-ads/facebook-cpm-by-country), [Superads](https://www.superads.ai/facebook-ads-costs/cpm-cost-per-mille/india), [AdAmigo](https://www.adamigo.ai/blog/meta-ads-cpm-cpc-benchmarks-by-country-2026), all soft). The useful translation is the number of target CPAs a day.

## 10. Free layers, basket lever, marketplace leak

- **Free layers first.** Email capture, a welcome flow and created audiences cost nothing and keep working if the paid test fails. In one modelled business (a spreadsheet, not live results) the email layer was the only piece positive in every scenario. Website audiences do not backfill in Ads Manager (help/1474662202748341), so every day without them is lost. Follow local email-consent law.
- **Basket lever.** Run `/profit` per basket type (single item, typical set, threshold basket). BE ROAS barely moves while BE CPA can move several-fold, so a larger basket is usually a stronger lever than a better ad. Use real bundles, delivery thresholds and offers that pass the market's law. Delivery thresholds must be stated with the charge below them where the market requires it.
- **Marketplace leak.** Sellers also on Amazon or Flipkart will see ads convert off-site. Filter marketplace imports out of own-store MER and the tier count. Track halo separately. Do not email or upload marketplace buyers, whose addresses are often relay addresses and whose consent was not given to you. Price parity and delivery matter: an ad can send a shopper to a cheaper delivered price elsewhere.
