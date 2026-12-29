# Operations

`help/<id>` means `https://www.facebook.com/business/help/<id>`. Read 31 Oct 2026 unless marked. Everything here is read-only for you. The owner publishes, activates and moves money.

## Contents

1. Landing page readiness
2. Preflight protocol
3. Existing-account audit and consolidation
4. Non-Shopify and COD
5. Creative operations
6. Decay: every fact is dated

---

## 1. Landing page readiness

This checklist is ours, not Meta's. A failure in any of items 1 to 7 means **do not advertise yet**, because paid traffic into a broken page only buys the loss faster.

1. It loads and works on a phone: no overflow, no blocked buttons, and it buys in a real test order.
2. The price shown matches the feed, the ad and the checkout, including mandatory charges where the market requires them.
3. Delivery cost and time are stated. Any free-delivery threshold states the charge below it. No delivery-by promise without carrier data.
4. Returns terms are stated, and a real business identity and contact are visible.
5. Product facts match the ad: size, material, what is in the set, what the photo shows.
6. Stock: the advertised variants can really be bought, and overselling is off.
7. Consent and privacy: the banner and policy match what the site actually does.
8. Claims on the page pass the same check as the ad. A claim held out of the ad but printed on the landing page is still a claim.
9. Images are real and honest. An AI render of a product is part of the product description.
10. Trust: real reviews only, shown lawfully, with no borrowed badges.

## 2. Preflight protocol

Run this before any spend, and again after any platform, app or consent change. Record the result and the date.

| # | Check | How | Pass |
|---|---|---|---|
| 1 | **Test order** | Place one real order through the checkout, and refund it | It appears in Events Manager and in the store |
| 2 | **Content IDs** | Open the Purchase and AddToCart events for that order in Events Manager and Test events | `content_ids` match catalogue IDs (help/606577526529702). If Purchase has none, catalogue exclusions of recent buyers will fail |
| 3 | **Value basis** | Compare the event value with the order | You can state in one line whether tax and delivery are in or out. Write it beside every ROAS |
| 4 | **Deduplication** | Compare browser and server copies of the same event | Same event ID, one count. Pairs of near-identical rows can be browser and server copies |
| 5 | **UTMs as they actually arrive** | Click a real ad preview and a catalogue link, then read the landing URL and the order's attribution | You know which string marks a paid Meta visit in this account. Do not assume. A sales channel may stamp its own `utm_source` on every catalogue link, and that value also serves organic surfaces, so it does not prove a paid click |
| 6 | **Consent decline, per region** | From a connection in that region, in a fresh private window: (a) the banner appears unprompted; (b) before any choice, Pixel Helper shows no Meta events and no `_fbp` cookie; (c) after Decline, no browser events, and Test events shows no server events for that session; (d) after Accept, events arrive | Results and screenshots filed. If server events arrive after Decline, stop and raise it with the platform. A connection from the wrong country proves nothing |
| 7 | **Match floors** | Events Manager and Commerce Manager | Event match quality 6.0 or more, and 8 to 10 for Purchase (festive guide). Catalogue match rate above 75%, ideally 90% or more (help/1183006658734497). Conversion Lift asks for above 5 (help/221353413010930) |
| 8 | **Catalogue health** | Commerce Manager | A warning that AddToCart or Purchase were not received may mean low traffic rather than a broken pixel. The test order settles it. Note the 48-hour match delay (help/644889989181423) |
| 9 | **Feed audit** | Read every title, price and description that could print in an ad | Honest, in the market's spelling, no retired claims, no unjustified compare-at prices, feed price equals site price |
| 10 | **Overselling off** | Inventory policy on every advertised variant | An item drops out of catalogue ads only if the store sends it as out of stock. A variant that may be sold at zero stock can still be advertised |
| 11 | **Dataset category** | Events Manager | Not under a restriction that removes Purchase (help/511197658391698) |
| 12 | **Audiences created** | Audiences tab | Filling before traffic arrives (help/1474662202748341) |
| 13 | **Enhancements reviewed** | First draft, Review defaults and Advanced preview | As `meta-mechanics.md` section 9 |
| 14 | **Spending limit** | Billing, owner only | An ad account spending limit at the approved loss (help/998181913623584, read 5 Oct 2026). A daily budget alone is not a cap |
| 15 | **People** | Named | Who approves ads, who moderates comments, who has a second admin seat |
| 16 | **Renewals, for subscriptions** | Check the subscription app, and compare Purchase events with new first orders over a week | Renewals do not fire Purchase, or you know they do and discount the read. If they do, reported ROAS is inflated. Not researched on a Meta page |

**Audit traps.**
- A public store JSON field such as `updated_at` can simply equal the moment of the fetch. Do not infer that "something changed every product" from it.
- Rapid scripted page fetches can return a bot-check page with a success code. Treat a missing expected string as a failed fetch, not a pass.
- If checking ranking or ads from one country's connection, the result reflects that connection.

## 3. Existing-account audit and consolidation

**Audit, read-only.** Confirm identity first. Then:

1. List active campaigns and ad sets with spend, results, cost per result, learning status and date of last significant edit, over a stated period and attribution setting.
2. Count ad sets. Compute ad sets supported. The gap is usually the finding.
3. Compute break-even and tier as usual. Compare reported ROAS to the floor and scale line, and read MER beside it. If Meta is the only paid channel and reported ROAS is above MER, Meta is claiming more revenue than the shop took, so the two cannot both be right on one revenue basis. Before trusting either, check the value basis (tax and delivery), duplicate Purchase events, view-through credit, and which orders the shop figure includes.
4. Check overlap and fragmentation: same objective and similar creative split by interests or lookalikes (help/2419480091640105, help/537699989762051).
5. Check catalogue sets for "All products" with mixed claims, and check enhancements and ad sources.
6. Run the preflight.
7. Check account health: restrictions, spending limit, verification, second admin.
8. Do not judge any cell on under 7 days of data or a handful of orders.

**Consolidation path (our sequence, using Meta's combine guidance; the owner approves and acts).**

1. **Pick the engine:** the ad set with the most verified results and clean controls. Do not pick on reported ROAS alone, since warm cells flatter.
2. **Decide what stays separate:** only reasons in `meta-mechanics.md` section 2.
3. **Move creative:** add the proven ads to the engine and accept the restart (Creative test at T2 and up where offered).
4. **Combine similar ad sets** following help/2419480091640105. An automated rule can also detect fragmentation and combine (help/380468733452428).
5. **Pause, do not delete.** Keep history. Keep total budget steady while moving it, then step only after a read.
6. **One change set a week, and read after 7 days.** Expect a learning restart, and say so first. Where an account is far over what its budget supports, work in stages (our heuristic): each week pause about the weakest third of the ad sets and move their budget to the engine, so total budget stays steady and the engine does not jump many times over in one change. Pausing everything in one change is the owner's call, made knowing it restarts learning on nearly all the spend.
7. **Never during a peak freeze.** If a peak is near, wait.

## 4. Non-Shopify and COD

**What was researched.** Catalogue sync and event set-up were researched mainly through Shopify. These are gaps, so mark them in any plan that depends on them.

**Non-Shopify (WooCommerce, Magento, custom and others): not researched.** Meta's requirements stay the same whatever the platform: a catalogue in the portfolio, connected to the pixel, ViewContent, AddToCart and Purchase with `content_ids` matching catalogue IDs (help/232493917827200, help/606577526529702). So run every preflight check rather than trusting a plug-in's claims, and check who is sending server events, whether they respect consent, and what value they send. Do not quote settings from a platform you have not read.

**COD and RTO. Partly researched.**
- Compute break-even per order placed, with RTO in u. In this project, put it in `rechazos_pct` and `coste_rechazo`. Ask whether the stated RTO is on COD orders or on all orders, and show both readings.
- **When does Purchase fire?** Not researched on a Meta page. Find out for this store: at order placement, or after a COD confirmation step? Compare Meta's count with the store's orders over a week. Then:
  - If it fires at placement, Meta counts orders that may never be delivered, so reported ROAS overstates and the formula's per-order-placed basis is right.
  - If it fires only after confirmation, delivered share is higher, but events arrive later, and the optimisation signal changes.
- Filter MER to delivered revenue where you can, and say which basis you used.
- Real RTO often rises in festive periods and in tier 2 and 3 markets (see `economics-and-tiers.md`), so re-run break-even for those.
- **Not researched:** GST on Meta spend in India and whether it belongs in the formula; any India location fee (none is listed on help/1238737454289085); COD-specific Meta optimisation features. Ask the accountant, and read the screen.

## 5. Creative operations

**Register, one row per asset.** Asset, who made it, ownership or licence, audio source, people shown and releases held, customer permission, claims it makes and evidence, markets cleared, approver, date approved, where it is live. This is often the hidden blocker, and a weekly refresh is impossible without it.

**Rules that hold in every market.**
- **No fake UGC.** No staged customer, invented review or AI "happy customer": a fake happy customer is a fake review everywhere.
- **Real product imagery.** AI-generated product renders can change the product and become a misleading description. If AI is used at all, generate the empty background and composite the real packshot, and check what size the scene implies.
- **Creators.** Label by market (never reuse a label across markets), contract for disclosure, treat gifts as payment, monitor. Meta's paid partnership label applies when a partner is paid or gifted (help.instagram.com/616901995832907).
- **Existing posts:** claims check, audio check, releases, real engagement, in that order.
- **Prop check.** Lit candles beside flammable goods, drinks in lifestyle shots (Meta's alcohol policy counts depiction, help/1145883309641178), and anything implying an uncertified safety claim.
- **Keep evidence:** archive a screenshot of each ad and its landing page on the day it goes live. Ads stay in the public Ad Library.
- **Comments:** name a moderator before launch. Testimonials appearing under an ad still need care.

**Personas as briefs.** One brief per persona: who, what they want, the one idea, the proof, the format, the claims it may make. Three assets across formats, with distinct messaging. Never name a condition or a personal attribute of the viewer.

## 6. Decay: every fact is dated

Meta renamed a core feature between 5 and 31 October 2026 (help/2441336696279825). Assume more of this. **The screen wins.** State the read date beside any setting you quote, and re-read these before relying on them on a live plan:

| Page | Why |
|---|---|
| help/2441336696279825 | Sales campaign set-up with a catalogue: names change here first |
| help/397103717129942, help/1132465490107046 | Product media naming, and the older pages |
| help/599014736904594 | Product set minimums |
| help/906206294602874 | What turns Advantage+ on and off |
| help/572787736078838 | Hard custom audience limits |
| help/112167992830700, help/316478108955072 | Learning phase, significant edits |
| help/355670007911605 | Performance goals and the ten-times guide |
| help/1423851372208214 | Creative test |
| help/1517912029291741 | Value rules with audience labels |
| help/460276478298895 | Attribution models and settings |
| help/1238737454289085 | Location fees |
| help/511197658391698 | Data source restrictions |
| help/2220749868045706 | Special ad category limits and countries |
| [Festive guide](https://en-gb.facebook.com/business/f/4633021210253326?file_name=2026_Meta_Holiday_Playbook_ExperiencedAdvertisersEdition) | Peak rules, event match floors. Yearly |
| [Self-Serve Ad Terms](https://www.facebook.com/legal/self_service_ads_terms) | Updated terms announced for 20 Nov 2026 |
| [Triple Whale](https://www.triplewhale.com/blog/facebook-ads-benchmarks), [CTC](https://commonthreadco.com/pages/q1-2026-channel-mix-benchmark) | Benchmarks. Quarterly |

**Open questions as of 31 Oct 2026.** Read the screen for these and tell the owner what you found:
- Does Creative test appear on a Sales campaign with Advantage+ on?
- Can Product data be switched on later in a running campaign?
- Can a Sales campaign with Advantage+ on run with a special ad category?
- What is this account's default attribution setting?
- Does a new website audience pick up past visitors, given the developer docs' `prefill`?
- Does engagement accumulate across every ad using one post?
- How much worse do product media ads perform on an account with almost no purchases? We found no primary evidence.
- Which events does Meta block per restricted data-source category?

Legal re-check dates are in `gates-and-markets.md`.
