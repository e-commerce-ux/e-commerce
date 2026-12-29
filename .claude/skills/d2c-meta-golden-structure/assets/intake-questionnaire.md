# Intake questionnaire

Ask only what is still missing, in one batch. Prefer real figures over guesses, and label any guess as an assumption in the plan. Questions marked **blocker** can produce a "do not advertise yet" verdict on their own.

## A. Identity

| # | Question | Verify with | Changes |
|---|---|---|---|
| 1 | Which business, store domain, ad account, Page, Instagram account, dataset and catalogue is this? | Connector read-back, or the owner's screenshot | Everything. A connector can point at the wrong client |
| 2 | New account or existing? If existing, what is running? | Ads Manager, read-only | Existing accounts take the audit path first |

## B. Category and market

| # | Question | Verify with | Changes |
|---|---|---|---|
| 3 | What exactly do you sell? Any food, health, supplements, finance, housing or repairs, jobs, alcohol, adult, blades, children's goods, cause messaging? **Blocker** | Product list | Category gate. May stop the plan |
| 4 | Has the dataset been assigned a restricted category? **Blocker** | Events Manager | Can remove lower-funnel events |
| 5 | Which countries do you sell to, and which will you target? **Blocker if outside UK, EU, US, India** | Delivery settings | Market law, location fee, age, regional |
| 6 | Where is the business based, and in what currency is the account? | Ad account | Scales every number. US-based advertisers carry category limits (help/2220749868045706) |
| 7 | Minimum age of buyers? | Owner | Default 18 |

## C. Economics

| # | Question | Verify with | Changes |
|---|---|---|---|
| 8 | Average order value, by basket type? | Store orders, online store channel only, no marketplace imports | Break-even per basket |
| 9 | Does Meta's reported value include VAT or GST, and delivery? What rate? | Events Manager, test order | Break-even basis |
| 10 | COGS per order, percent of net or an amount? **Blocker** | Invoices, not guesses | Break-even |
| 11 | Delivery cost net of what the customer pays, packaging, payment fee (percent and fixed), any COD fee? | Invoices | Break-even |
| 12 | Return or RTO rate, and cost per return? COD share? Is RTO measured on COD orders or on all orders? | Store and carrier reports | Break-even, often by 1x in India |
| 13 | Repeat rate and months to second order? | Cohort report | Whether any credit beyond the first order is justified |
| 14 | Daily budget, and **maximum acceptable loss**? **Blocker** | Owner's decision | Readable test, verdict, spending limit |
| 15 | Is this test meant to limit a loss, or to buy a read? | Owner | What each cell is for |

## D. Signal

| # | Question | Verify with | Changes |
|---|---|---|---|
| 16 | Verified own-store purchases in the last 30 days and last 14 days? | Store analytics | Tier, optimisation event |
| 17 | Adds to basket, sessions and checkouts a month? | Store analytics | Basket-to-purchase rate, pre-purchase read |
| 18 | Any actual CPA or cost per basket from past ads? On what attribution setting? | Ads Manager | Tier can only go lower for it. Cost per result |
| 19 | Pixel and Conversions API state, event match quality, catalogue match rate? | Events Manager, read-only | Whether the catalogue engine and retargeting can run |
| 20 | Existing audiences and sizes, and the consent basis for any customer list? | Audiences tab, read-only | Retargeting timing |

## E. Product and stock

| # | Question | Verify with | Changes |
|---|---|---|---|
| 21 | How many unique products with unique images, and how many in stock? **Blocker for the catalogue pillar** | Commerce Manager | Catalogue yes or no; carousel or collection |
| 22 | Units in stock per hero, and restock date? **Blocker if none** | A real count, not a placeholder | Stock cap, availability wording, scale |
| 23 | Do ranges carry different claims or origins? | Listings | Whether "All products" is ever safe |
| 24 | Top products by sales and margin, if over about 100 orders? Otherwise best on margin, stock, photography, claim safety? | Reports | Heroes |
| 25 | Is overselling off on advertised variants? | Store settings | Whether sold-out items keep advertising |
| 26 | Seasonal? When does it end? Carrier cut-offs? | Calendar, carrier | Ramp, end date, gift framing |

## F. Legal and creative

| # | Question | Verify with | Changes |
|---|---|---|---|
| 27 | Is the landing page ready? **Blocker** | Checklist in `references/operations.md` | Verdict |
| 28 | Cookie banner, privacy notice and a tested decline, per region? **Blocker** | Live site, fresh session, right country | Whether it is lawful to start, pool size |
| 29 | Price history for 30 days or more? Any compare-at prices? | Store price log | Whether any sale wording or strikethrough is allowed |
| 30 | Are offers real, with real end dates? | Discount settings | Urgency wording |
| 31 | Evidence for each claim? | A claim file | Allowed copy per market |
| 32 | Creative assets: who owns them, releases, music licences, customer permissions? | Asset register | UGC, hooks, existing posts |
| 33 | Which languages do site, checkout and support run in? | Live site | Regional gate |
| 34 | Who approves ads, and who answers comments? | Named people | Refresh is impossible without this |
| 35 | Account health: restrictions, spending limit, verification, second admin? | Business settings, read-only | Start date |
| 36 | Do you also sell on Amazon, Flipkart or another marketplace? | Owner | MER filtering, halo, price parity |
| 37 | Which store platform? How is COD handled, and when does Purchase fire? | Platform, Events Manager | Preflight, COD basis |

## G. Inputs for `/profit`

```json
{
  "currency": "GBP",
  "market": "UK",
  "daily_budget": 20,
  "order_value": 85,
  "tax_rate": "20%",
  "value_includes_tax": true,
  "cogs_pct": "25%",
  "cogs_amount": null,
  "contribution_pct": null,
  "margin_assumed": false,
  "discount_pct": null,
  "delivery_cost": 6,
  "packaging": 1,
  "fee_pct": "2%",
  "fee_fixed": 0.2,
  "returns_rate": "5%",
  "return_cost": 6,
  "cod_share": null,
  "cod_rto": null,
  "location_fee": null,
  "cost_per_result": null,
  "result_event": null,
  "recent_purchases": 0,
  "actual_cpa": null,
  "sellable_units": 60,
  "unique_products": 15,
  "max_loss": 300,
  "basket_to_purchase": null,
  "cost_per_lpv": null,
  "warm_pool": null,
  "warm_cpm": null,
  "landing_page_ready": "unknown",
  "consent_ok": "unknown",
  "regional_gates_passed": "no",
  "hooks_gate_passed": "no",
  "literal_playbook": false
}
```

Figures above are placeholders, not advice. Rates accept `20%`, `20` or `0.2`, and a bare `1` means 1%. Blank means unknown, and `location_fee` then comes from the dated table by market. Set `margin_assumed` to true when costs are guesses: the verdict then stays do not advertise yet, and every line prints as an illustration. Set `discount_pct` to see break-even under an offer. `help/<id>` means `https://www.facebook.com/business/help/<id>`.
