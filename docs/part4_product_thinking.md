# Part 4: Product Thinking

## 1. Planner Search Scenario

**Query:** "Tamil news on CTV in Chennai, under ₹150 CPM"

"Under ₹150 CPM" is ambiguous unless SpendOptix defines whether the filter applies to floor CPM, average CPM, or the actual deal CPM. For this sample I interpret it as **floor CPM below ₹150**, because floor CPM is the minimum listed offer price. I would show average CPM beside it and warn when the average exceeds the budget. If the planner means average/expected CPM below ₹150, none of the News18 candidates qualifies.

### Results under the floor-CPM interpretation

| Rank | Inventory | Floor CPM | Average CPM | Decision |
|---|---|---:|---:|---|
| 1 | News18 Tamil Nadu (Row 6) | ₹130 | ₹165 | Best sample-data match: Tamil and Chennai are explicit; CTV delivery still requires publisher confirmation. Average CPM is above budget. |
| 2 | News18 TamilNadu (Row 7) | ₹135 | ₹170 | Conditional: Tamil and CTV are in the feed, but confirm that Tamil Nadu targeting includes Chennai, resolve the potential duplicate with row 6, and note average CPM is above budget. |
| 3 | Polimer News (Row 5) | ₹120 | ₹95 | Conditional review candidate, not bookable: public channel evidence identifies Polimer News as Tamil, but the feed says Telugu and floor CPM exceeds average CPM. Confirm language, price definitions and CTV delivery before showing as eligible. |

Polimer is not silently corrected in the source data. The suggested Tamil value belongs in a separate evidence-backed suggestion field. Its pricing contradiction means the row should remain blocked pending source confirmation.

### If the cap means average CPM

Neither News18 row qualifies: their average CPMs are ₹165 and ₹170. Polimer's listed average is ₹95, but its floor is ₹120 and the two values contradict the normal floor/average relationship. It must not be presented as a reliable under-₹150 offer until the source confirms both values.

Sun TV is excluded because its floor is exactly ₹150, not strictly below ₹150, and its linear-TV versus CTV classification is unresolved. Sun NXT is an OTT service, not explicitly confirmed as CTV inventory. aha (Row 14) is listed as OTT and its AP/Telangana targeting does not establish Chennai coverage. The search should not silently relax any condition.

### Missing fields required

- Standardised category and genre.
- Verified app, channel and inventory identifiers.
- Supported device types and CTV distribution details.
- City-level targeting and geographic inclusion rules.
- Verified language and content metadata.
- Availability, deal status and delivery evidence.
- CPM definition (floor, average, or deal), currency, time window and last-verified date.
- Sourced monthly impression estimates and measurement method.
- Authorised supply path, seller IDs and deal-level SSP details.

## 2. Questions for a New Curation Platform Partner

1. **Inventory identity:** Do you provide stable publisher, app, channel and package IDs? How are renamed or acquired properties handled?
2. **Inventory coverage:** Which item-level attributes are available, including platform, format, language, geography, device and audience?
3. **Data quality and freshness:** How frequently is the feed updated? How are impressions, floor CPM, average CPM and availability defined and measured?
4. **Commercial and activation workflow:** Which SSPs and exchanges facilitate the inventory? Can you provide deal IDs, supported DSPs, deal types, pricing and minimum spend?
5. **Authorisation and operations:** Can you share ads.txt/app-ads.txt evidence, sellers.json references, data provenance, change logs, API documentation and an escalation contact?

## 3. First Feature to Build

I would prioritise a **trustworthy inventory discovery and shortlist experience**. Search results should expose source, last-verified date, completeness, warnings, CPM basis and whether the result is verified, conditional or blocked. Planners can compare offers and shortlist them before requesting a deal.

### Success measures

- A planner can find and shortlist suitable inventory in under 2 minutes.
- At least 5 agency planners can use the console without a walkthrough.
- 100% of listed packages have complete, sourced mandatory fields.
- Fewer duplicate or incorrectly classified inventory items reach planners.

I would build reliable discovery before recommendation algorithms because recommendations based on unreliable inventory data would reduce planner trust rather than improve the experience.
