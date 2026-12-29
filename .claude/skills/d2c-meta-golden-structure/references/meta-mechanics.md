# Meta mechanics

`help/<id>` means `https://www.facebook.com/business/help/<id>`. Read 31 Oct 2026 unless marked otherwise. "Festive guide" means [Meta's 2026 Festive Season Guide, experienced advertisers](https://en-gb.facebook.com/business/f/4633021210253326?file_name=2026_Meta_Holiday_Playbook_ExperiencedAdvertisersEdition), read 31 Oct 2026. Meta rolls features out gradually and renamed a core feature in October 2026: **the screen in Ads Manager beats this page**. Nothing here is a Meta guarantee of how an account will behave.

## Contents

1. Catalogue engine
2. Personas and when to split
3. Campaign budget behaviour
4. Learning, budget steps and duplication
5. Creative test, refresh and fatigue
6. Retargeting and audiences
7. Existing posts
8. Attribution and reporting
9. Defaults and enhancements to review
10. Hard controls and account safety

---

## 1. Catalogue engine

### How it is built today

| Level | Current name and setting | Source |
|---|---|---|
| Campaign | Objective **Sales**, **Advantage+** on. **Product data** on, the default if you have a catalogue. The catalogue can only be chosen here, one per campaign, on new campaigns. **Budget strategy: Campaign budget** | help/2441336696279825, help/1602924913861363 |
| Ad set | Conversion location **Website**. A **dataset** is chosen per ad set. Performance goal **Maximise number of conversions** | help/2441336696279825, help/355670007911605 |
| Ad | **Creative source: Product media** (or **Manual upload**). The **product set** is chosen here, per ad | help/2441336696279825, help/397103717129942 |

- Product data on does not force catalogue creative: manual ads in the same campaign can use product data for optimisation.
- help/1132465490107046 and help/947391254197807 still describe an older switch and a Promoted products field, and offer one-ad use. The change page says those are gone for new campaigns. Expect either screen. Plan as if the catalogue is a campaign-level decision.
- Whether Product data can be switched on later in a running campaign is unverified.

### What it requires

| Requirement | Meta's position | Source |
|---|---|---|
| Catalogue | In a business portfolio, connected to the pixel or SDK | help/232493917827200 |
| Events | ViewContent, AddToCart and Purchase with `content_ids` or `contents` matching catalogue IDs | help/606577526529702 |
| Match rate | Above 75%, ideally above 90%; the festive guide says 90% or more | help/1183006658734497, help/120193522268735 |
| Product set minimum | At least 2 valid unique products for carousel, 4 for collection. Variants and duplicate images count once, and out of stock does not count. Below the minimum, ads may pause | help/599014736904594 |
| Product set recommended | 50 or more per set for optimisation | Festive guide |
| Purchase history | No minimum stated on any Meta page read | help/232493917827200 |

### Thin accounts

Meta says products are chosen using pixel events, app events or on-platform signals (help/397103717129942), and that broad catalogue ads can reach people who never visited your site (help/338460790267195). So it will deliver. **We found no public evidence of how well it works on an account with almost no purchases.** Meta's one figure, 16.4% lower cost per action against static ads, is its own causal study of 108,000 accounts with product sets, June to July 2024, and is not about new accounts. Treat it as a test.

### Why reported catalogue ROAS flatters

- Meta advises against excluding website visitors from broad catalogue ads (help/338460790267195), so it also harvests warm people.
- The festive guide says standard reporting cannot separate demand you created from demand you would have captured anyway.
- At a modest budget it is often the only cell with enough money to leave learning, which alone makes it look best.
- On average, [Haus's 640 tests](https://www.haus.io/blog/the-meta-report-lessons-from-640-haus-incrementality-experiments) did not show an incremental edge for Advantage+, though 42% of brands went the other way, so it depends on the account.

### Curate when claims differ

Meta's tips favour the largest set, **Add recommended products** on and **Include other products from catalogue** on (help/120193522268735). Add recommended products pulls in bestsellers or products with conversions in the last 14 days, even outside your filters (help/620275848114281). So:

- Never advertise an "All products" set when a range carries different claims, a different origin, or a different legal status. Build a curated set and switch both options off (help/947391254197807).
- A set of 5 heroes gives product media little to choose between, so it behaves much like a manual carousel (our inference). If a clean manual carousel already exists, prefer it until the feed is fixed.
- Catalogue ads show product names and prices by default (help/540926669756571). Audit titles for length, spelling for the market, retired claims, and compare-at prices before the first ad.
- With Product data on, the **Products ad source** can pull catalogue images, titles, descriptions and prices into manual ads. Opting out applies to all future ads on the account (help/3787607341463348).
- Meta's retargeting format is product media with a catalogue audience, not posts (help/274706343234703).
- Language or country feeds localise product media (help/2720085414702598, help/2144286692311411, help/2150227595279510).

## 2. Personas and when to split

- Under Advantage+ audience, age, gender, detailed targeting and custom audience inclusions are suggestions (help/938372127764391).
- For conversion, value, link click and landing page view goals, Advantage+ detailed targeting applies (help/440167386536513). The page also describes unticking after Further limit: check the screen, but expect interests not to hold.
- Meta's fragmentation page describes three interest-split ad sets with the same objective and creative, says the split could decrease performance, and recommends one broadened ad set with breakdowns for reporting (help/2419480091640105).
- Overlapping audiences: only the highest-value ad from one advertiser enters an auction, which can stop an ad set spending or leaving learning (help/537699989762051).
- Meta asks for at least three asset types (static, video, Reels) with distinct messaging (festive guide). "Creative is the new targeting" is not a Meta statement we could find. Blog creative counts disagree, and we found no rule.

**Reasonable reasons to split (our summary):** a real hard limit such as retargeting; different bid strategies or budget schedules (help/1602924913861363); a capped existing-customer ad set (help/1142614290190459, read 5 Oct 2026); different optimisation events, since a highest-volume campaign budget needs the same event across ad sets (help/343242619559352); a proper comparison through **A/B test**, since Meta warns against informal tests by toggling ad sets (help/1738164643098669).

## 3. Campaign budget behaviour

- It concentrates: it may not spend equally and may spend most on one ad set. **Judge at campaign level** (help/153514848493595). A starved persona ad set is neither tested nor killed.
- Redistribution, adding an ad set or editing a sibling does not reset learning. Changing the campaign budget or bid strategy can (help/316478108955072).
- Ad set spending limits can force spend. Meta recommends as few as possible, a minimum is a target and not a guarantee, and edits take up to 15 minutes (help/454681230514942).
- All ad sets need the same budget type, bid strategy and standard delivery, and the same event under highest volume (help/343242619559352). A purchase ad set and a ThruPlay ad set cannot share one.
- One ad set under campaign budget behaves the same as an ad set budget (help/1602924913861363). Several ad sets without campaign budget shows Advantage+ off (help/906206294602874).
- **Overspend:** up to 175% in a day, and 7 × daily in a Sunday to Saturday week (help/190490051321426). A daily budget is not a cap. For a hard ceiling use an ad account spending limit (help/998181913623584, read 5 Oct 2026). The owner sets it.
- Minimum budgets vary with optimisation and settings (help/203183363050448).

## 4. Learning, budget steps and duplication

- Exit needs about 50 results in the week after the last significant edit (help/112167992830700). Shops ads have their own learning figures on that page: read it if the account uses them.
- A daily budget of at least 10 × the cost of the goal (help/355670007911605).
- Learning limited is not a penalty, but it does mean budget is not spent effectively (help/269269737396981). Its remedies include optimising for an earlier event and combining ad sets.
- Significant edits restart learning, including adding an ad. Budget change is magnitude-dependent: USD 100 to 101 unlikely, USD 100 to 1,000 possibly (help/316478108955072).
- **Budget percentage.** The Help Centre gives no number. The festive guide (p.7) lists "Budget shifts >20%" among resets, in a rule about peak sales days. Its learning page advises against frequent budget changes (help/112167992830700).
- **We found no Meta source for "every 3 days".** +20% every 3 days compounds to 53% a week, 3.58 × in 21 days and 6.19 × in 30 days. Independent data: CAC rose about 5.1% after +20%, and similarly at other sizes, across 511 increases on 10 brands, with about 10 days suggested between changes ([Sweat Pants, Jul 2026](https://sweatpantsagency.com/reports/meta-ads-benchmarks), self-selected). So weekly is the default here. That is our heuristic: we found no Meta cadence for it either.
- **Duplication** is reuse, not scaling. A duplicate is a new ad set, so it enters learning (help/112167992830700), and help/519856662172206, on campaigns with more than 70 ad sets, says duplicating to change locked settings may re-enter it. Overlap with the original is our inference from help/537699989762051. Meta's own scale recommendation is raising budgets on stable campaigns (help/2086509315182746). When duplicating to change one variable, **Show existing reactions, comments and shares on new ads** keeps proof (help/209669919072999).
- **Budget scheduling** for peaks: daily budgets only, up to 50 periods, each at least 3 hours, total up to 8 × the daily budget. Meta says it does not trigger learning (help/633318028866693, help/6841863339264387, help/328076209682620). Using it as a permanent ramp is untested.
- **Value optimisation** needs at least 100 events with 5 distinct values in 14 days (help/571188993373447, read 5 Oct 2026). The festive guide says 30 or more a day per ad set.
- **Cost goals:** judge weekly and wait at least 7 days after an adjustment (help/272336376749096).

## 5. Creative test, refresh and fatigue

**Creative test:** ad level › **Creative test** › **Set up test**. 2 to 7 copies whose creative you then change, in an existing campaign, on a **Highest volume** bid strategy only. Meta suggests no more than 20% of budget. No automatic winner change, no confidence level, and test ads keep running. Moving winners to another campaign would reset learnings (help/1423851372208214). The Marketing API version says it is not compatible with Advantage+ shopping campaigns (help/1376764284076031), and the Ads Manager page is silent, so **check it appears**. At low volume it shows cost per basket differences only, not a real winner.

**By tier.** T0 and T1: add the proven ad to the ad set and accept the restart, since an ad set that never exits has little to lose. T2 and up: Creative test if offered.

**Fatigue.** Meta compares against your own past cost per result: **Creative limited** when higher but under twice, **Creative fatigue** at twice or more. It recommends a materially different new ad and keeping the original active. The page says it applies to ad sets with one creative, so a multi-ad ad set may never show it (help/1346816142327858). Use rising frequency and cost per result at the week's end. Meta sets no figure.

**Volume.** We found no rule. Motion's tiers, read secondhand ([summary](https://sepia-lab.com/en/blog/ad-creative-volume-benchmarks)): 2.8 new creatives a week under $10K a month, 18.85 at $1M or more. Delivery concentrates by itself: top ads take most spend ([Motion](https://runneth.com/library/research/creative-benchmarks-2026/)).

**Early results.** The week-1 leader was the eventual top ad in only 1 of 6 cohorts ([Sweat Pants](https://sweatpantsagency.com/reports/meta-ads-benchmarks)). Do not crown winners early.

## 6. Retargeting and audiences

### Making it a hard limit

Audience section › **Further limit the reach of your ads** › choose the custom audience › untick **Use as a suggestion** (help/572787736078838). The section then shows **Advantage+ off** (help/906206294602874). Meta does not recommend Advantage+ audience for retargeting (help/273363992030035). Without those steps an included audience is only a suggestion.

### Audiences and defaults

| Audience | Meta type | Facts | Default |
|---|---|---|---|
| All visitors | Website | Retention 1 to 180 days ([developer docs](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/guides/website-custom-audiences)). Fills from creation, no backfill in Ads Manager (help/1474662202748341). The developer docs mention a `prefill` option: check the size after creating. Meta may add people using on-platform events (help/666509013483225) | 180 days |
| Add to basket | Website, from events | help/666509013483225 | 30 days |
| Purchasers | Website | Used as an exclusion. Exclusions are hard (help/938372127764391) | 180 days, exclude |
| Page engagers | Facebook Page | Up to 365 days in the Help Centre, 730 in developer docs (help/221146184973131, help/1090330204367211) | 365 days |
| Instagram engagers | Instagram account | Professional accounts only (help/214981095688584, read 8 Oct 2026) | 365 days |
| Viewers who did not buy | Catalogue audience | Needs Purchase events carrying content IDs (help/274706343234703) | |

Keep the longest retention while the pool is small and shorten it as the pool grows. Meta's tip is to extend retention to 30 or 90 days to grow a small audience (help/274706343234703).

**Video audiences:** videos used only in placement-customised ads may not build video audiences (help/288658087296355, read 8 Oct 2026), and an audience from a reused post can reflect post views, not ad views (help/1099865760056389).

### Floors, each with its own scope

| Figure | Scope | Source |
|---|---|---|
| Below 20 people: ads do not deliver | Catalogue audiences | [Developer FAQ](https://developers.facebook.com/documentation/ads-commerce/marketing-api/advantage-catalog-ads/faq) |
| Wait for several hundred | Website audiences | help/1523083297982009 |
| Under 1,000 may affect delivery | A warning on customer lists | help/572787736078838 |
| At least 100, recommended 1,000 to 5,000 | Lookalike source | help/465262276878947 |
| **1,000 warm pool to switch on an own ad set** | **Our heuristic, not Meta's** | |

### Sizing, and the thin-account alternative

Budget = pool × impressions a week × CPM ÷ 1000 ÷ 7 (heuristic, 3 impressions a week assumed). At INR 200 CPM, INR 700 a day needs about 8,200 people.

**Value rules with audience labels.** Assign an **Audience label** when creating a website audience (help/1474662202748341), then **Value rules** › **Create a rule set** › **Select criteria** › **Audience**. Meta's advice is to consolidate instead of splitting, and to start at ±20% to 30%. Supported: customer list, website and app audiences, on goals such as Maximise number of conversions (help/1517912029291741). Engagement audiences are not supported, and bids may raise overall cost (help/706325895111530, help/535014515741813, read 8 Oct 2026). It uses no extra budget, but it is not free. Check the option exists in the account.

### Customer lists

An uploaded list needs a lawful basis and a notice given at collection. Do not upload anyone who opted out, and remove anyone who opts out later ([Custom Audiences Terms](https://www.facebook.com/legal/terms/customaudience), read 5 Oct 2026). Customer lists may take a few weeks on a new account (help/170456843145568, read 5 Oct 2026). Never upload marketplace buyers.

### Special ad categories

Custom audience inclusions still appear available, but exclusions are limited and lookalikes are out (help/2220749868045706). Whether a Sales campaign with Advantage+ on is available with a special ad category is unconfirmed: check the screen.

## 7. Existing posts

- Ad level › **Ad setup** › **Use existing post** › **Ad creative** › **Select post** (help/374756690038600, help/335794480564358).
- Traps Meta names (same pages): editing on the ad can change the post; a post with another goal's call to action may not fit; only active stories qualify; avoid music stickers on stories turned into ads.
- Engagement: an ad from a Facebook post on an Instagram placement will not show the Instagram post's likes, so the two platforms' counts do not merge (help/335794480564358). Whether engagement accumulates across every ad using one post is implied, not stated.
- Boosted posts are opted into multi-advertiser ads by default (help/407108559393196, read 5 Oct 2026).
- **Before promoting any post, check:** claims against the allowed list; audio (original, Sound Collection or a written licence for paid ads); identifiable people have releases; the engagement is real. A small account may have none worth using yet, in which case proof has to be earned first.

## 8. Attribution and reporting

- Models are Standard, Incremental and Custom, set per ad set. Standard for website conversions: click-through 1 or 7 days, view-through 1 day, engage-through 1 day. Results across models are not comparable (help/460276478298895).
- **The default is not stated on the pages read.** Reported as 7-day click, 1-day engage-through, 1-day view (secondhand). Read it on the first ad set and write it down.
- **House window: Standard, 7-day click**, matching the CTC benchmark. View-through can credit people who never clicked (help/147965221941551).
- Incremental as a model cannot be changed after publishing (help/644554008179419). The free side read is under **Columns** › **Compare attribution models**, no data before 1 April 2025 (help/1271619100603114).
- Web purchases are reported at conversion time since 10 June 2025. Insights refresh every 15 minutes and stop changing after 28 days ([developer docs, updated 5 May 2026](https://developers.facebook.com/documentation/ads-commerce/marketing-api/insights/best-practices)). So spend and purchases on any day refer to different people.
- Catalogue match rate has a 48-hour delay and counts matched events only (help/644889989181423).
- UK and European data from people who refuse consent is discarded unless it arrives through the Conversions API and matches on contact information, and Meta models the gaps (help/171174698192658). Modelling also distributes conversions across levels (help/311705270326952), so a small ad set count may be partly an allocation.
- Do not change attribution or budget in the peak week (festive guide).

## 9. Defaults and enhancements to review

All read 5 Oct 2026. Check each on the first draft, because some are on by default and can print things you have not approved.

- **Review defaults** sits next to advanced preview and lists default-on features by category (help/4321026574777213).
- Some enhancements can only be turned off in **Advanced preview** › Advantage+ creative, which also has an **All optimisations** toggle (help/1082295769403815, help/673914082460621).
- **Ad sources:** Website summaries pulls text from your site; Website highlights pulls images and links; Products pulls catalogue images, titles, descriptions and prices. An opt-out applies to all future ads in that account (help/3787607341463348).
- Enhancements to check: Show spotlights, Reveal details over time, Add product tags, Add details to ad layout, Highlight carousel card, Profile end card, Store locations, Text improvements, Add overlays, Visual touch-ups, Relevant comments, Add music and animation (help/297506218282224).
- **Enhance CTA** may add personalised information such as "X% off" or "Free delivery" (help/297506218282224). Turn it off unless true for every shopper.
- **Related media** can recommend assets from other ad sets and from the website (help/678690351695202). **Personalised destinations** can send people elsewhere (help/1842103166667481).
- **Test new creative features:** Advertising settings › Creating ads › Creative features (help/2084198785720343).
- Never leave primary text blank, since text may be pulled from the website.
- Multi-language: up to 48 languages on single image or video, not with partnership ads or Advantage+ sales campaigns using Advantage+ creative (help/594069204359830, read 31 Oct 2026). Meta advises using only one of that and AI translations, whose text cannot be edited (help/1498029841494157). Some AI tools may be missing for regulated advertisers (help/1941893870083841). Reviewable copy matters: machine-translated claims cannot be checked.

## 10. Hard controls and account safety

**Hard:** location (unless "Reach more people" is ticked), minimum age, language, excluded custom audiences (help/938372127764391). **Suggestions:** age range above the minimum, gender, interests, included custom audiences.

**What turns Advantage+ off** (help/906206294602874): a hard custom audience limit, a hard gender limit, placement exclusions in the ad set, mobile-only or desktop-only. **Minimum age can rise to 25 without turning it off.** Placement exclusions therefore mean a plan is not really running the Advantage+ audience experience: say so plainly.

**Account checks, all read 5 Oct 2026; the owner acts on them:**
- A second person with full control, since an account whose only user is restricted can be disabled (help/975570072950669).
- Two-factor authentication is required for portfolios 90 days or older (help/216940652189296).
- Business verification with exact legal details (help/2058515294227817).
- Domain verification (help/321167023127050).
- Daily spending limits for new accounts rise with history (help/563129151097553).
- Ad review: most within 24 hours, sometimes longer (help/204798856225114), so a trend-chasing hook has a built-in lag.
- Every advertiser needs a Page (help/975570072950669).
- New accounts may lack features (help/571188993373447).
