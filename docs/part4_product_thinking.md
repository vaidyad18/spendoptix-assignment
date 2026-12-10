# Part 4: Product Thinking

## 1. Planner Search Scenario

**Query:** "Tamil news on CTV in Chennai, under ₹150 CPM"

The search should apply all five conditions: Tamil language, news category, CTV platform, Chennai geography, and floor CPM strictly below ₹150.

### Recommended Results

| Rank | Inventory | Floor CPM | Decision | Reason |
|---|---|---:|---|---|
| 1 | News18 Tamil Nadu (Row 6) | ₹130 | Sample-data match, subject to verification | Tamil language and Chennai geography match the query. The supplied CTV classification still requires publisher-side verification. |
| 2 | News18 TamilNadu (Row 7) | ₹135 | Conditional | Tamil language, CTV label and price match. Tamil Nadu targeting must be confirmed to include Chennai, and the potential duplicate with row 6 must be resolved. |

### Excluded Results

- **Polimer News:** Listed as Telugu, not Tamil, despite being a regional news property. Language needs publisher verification.
- **Sun TV:** Floor CPM is ₹150, which does not satisfy the strictly-below-₹150 condition. It is also listed as a linear TV channel rather than confirmed CTV inventory.
- **Sun NXT:** Listed as OTT, not explicitly CTV inventory.

The platform should never silently relax search conditions. It should clearly distinguish sample-data matches from verified inventory, conditional matches, and exclusions.

### Missing Fields Required

- Standardised content category and genre.
- Verified app, channel and inventory identifiers.
- Supported device types and CTV distribution details.
- City-level geographic targeting and coverage.
- Verified languages and content metadata.
- Inventory availability and deal status.
- CPM currency, pricing basis and last-verified date.
- Sourced monthly impression estimates.
- Authorised supply path and SSP details.

## 2. Questions for a New Curation Platform Partner

1. **Inventory identity:** Do you provide stable publisher, app, channel and package IDs? How are renamed or acquired properties handled?
2. **Inventory coverage:** Which item-level attributes are available, including platform, format, language, geography, device and audience?
3. **Data quality and freshness:** How frequently is the feed updated? How are impressions, floor CPM, average CPM and availability defined and measured?
4. **Commercial and activation workflow:** Which SSPs and exchanges facilitate the inventory? Can you provide deal IDs, supported DSPs, deal types, pricing and minimum spend?
5. **Authorisation and operations:** Can you share ads.txt/app-ads.txt evidence, sellers.json references, data provenance, change logs, API documentation and an escalation contact?

The objective is to establish whether the partner provides verified, actionable inventory rather than just a catalogue of publisher names and estimated impressions.

## 3. First Feature to Build

I would prioritise a **trustworthy inventory discovery and shortlist experience**.

Planners should be able to search and filter inventory by platform, format, language, geography, CPM range and estimated monthly impressions. Each result should display its source, last-verified date, data-completeness status and unresolved warnings.

Planners should also be able to compare inventory and shortlist packages before requesting a deal.

### Success Metrics

- A planner can find and shortlist suitable inventory in under 2 minutes.
- At least 5 agency planners can use the console without a walkthrough.
- 100% of listed packages have complete, sourced mandatory fields.
- Fewer duplicate or incorrectly classified inventory items reach planners.

I would build reliable discovery before recommendation algorithms because recommendations based on unreliable inventory data would reduce planner trust rather than improve the experience.
