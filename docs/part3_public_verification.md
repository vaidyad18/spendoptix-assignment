# Part 3: Public Publisher Verification

**Research date:** 10 December 2026  
**Publishers selected:** ZEE5, Network18, Sun TV Network, and Swiggy.

## 1. Verification Method

I used the following process to check publisher and inventory information:

1. Identify the official publisher, app, or channel using the publisher website and app-store listing.
2. Check the app developer and ownership information.
3. Locate the relevant `ads.txt` or `app-ads.txt` file using the developer website or publisher domain.
4. Parse the seller declarations: advertising system domain, seller account ID, relationship type (`DIRECT` or `RESELLER`), and certification authority ID, where available.
5. Cross-check seller IDs against the relevant exchange's `sellers.json`.
6. Compare verified information with the sample dataset and record unresolved questions.

**Important distinction:** `ads.txt` and `app-ads.txt` declare authorised seller relationships. `sellers.json` helps identify the seller behind an account. Neither alone proves that a specific package, geography, device type, or deal is available. Inventory-level confirmation is still required.

## 2. Publisher Findings

### A. ZEE5

**Sample records:** Rows 12 and 13  
**Sample publisher:** Zee Entertainment  
**Sample inventory:** ZEE5 / Zee5  
**Sample platform:** OTT

**Public verification**

- The Google Play listing identifies the app developer as **Z5X Global FZ-LLC**.
- ZEE5's terms of use identify Z5X Global FZ LLC as the owner of the ZEE5 website and application.
- The official help centre lists supported big-screen devices, including Android/Google TV, Samsung Smart TVs, LG Smart TVs, Apple TV, and Amazon Fire Stick.

**What the sample may be getting wrong**

- Rows 12 and 13 use different spellings of the same app name. They are strong duplicate candidates, but should be matched using the app identifier and source-level evidence before merging.
- The sample uses Zee Entertainment as the publisher. The legal operator named in the current app listing and terms is Z5X Global FZ-LLC. The canonical model should distinguish the operating entity from the parent or associated media group.
- The two rows have conflicting language coverage. The app is presented as a multilingual service, but the exact language availability of each advertising package still needs confirmation.

**Authorised ad systems and SSPs**

I could not establish a current, directly accessible official ZEE5 `app-ads.txt` declaration or validate its seller accounts against exchange `sellers.json` during this review.

Therefore, I am not listing any SSP as verified for ZEE5 inventory.

**What remains unknown**

- Current authorised direct and reseller accounts.
- Whether the declared sellers apply to mobile, OTT, and CTV inventory.
- Whether both sample offers represent the same inventory and commercial supply path.

**How I would close the gap:** Obtain the official app-ads.txt URL from ZEE5's ad-operations team, validate each seller ID against the exchange's sellers.json, and request a sample deal ID and supply-chain evidence.

### B. Network18 / News18 Tamil Nadu

**Sample records:** Rows 6 and 7  
**Sample publisher:** Network18  
**Sample inventory:** News18 Tamil Nadu / News18 TamilNadu  
**Sample platform:** CTV

**Public verification**

- Network18's FY2024–25 annual report lists News18 Tamil Nadu among its regional television channels.
- Network18's Google Play developer listing identifies Network18 as the developer of its News18 news application.

**What the sample may be getting wrong**

- Rows 6 and 7 use different spellings of News18 Tamil Nadu and are likely duplicate candidates. The Chennai versus Tamil Nadu geography difference must be preserved until the actual targeting coverage is confirmed.
- The annual report confirms the regional television channel's identity, but it does not establish that the sample's CTV inventory is delivered through a specific connected-TV app or device environment.
- The News18 mobile app and News18 Tamil Nadu television channel should not be treated as the same inventory product.

**Authorised ad systems and SSPs**

I could not independently retrieve and validate a current official News18 Tamil Nadu-specific ads.txt or app-ads.txt seller declaration in this review.

I therefore cannot confidently name an authorised SSP or classify any seller as DIRECT or RESELLER for this specific CTV inventory.

**What remains unknown**

- Whether the domain-level seller declarations apply to News18 Tamil Nadu's CTV inventory.
- Which SSPs or exchanges can sell the specific channel or app inventory.
- Whether the sample's CTV classification refers to a TV channel, a connected-TV app, or another distribution arrangement.

**How I would close the gap:** Request the exact inventory domain or app identifier, official seller file, CTV distribution details, and a sample deal ID. Validate the seller IDs against the relevant exchange's sellers.json.

### C. Sun TV Network / Sun NXT

**Sample records:** Rows 3 and 4  
**Sample publisher:** Sun TV Network  
**Sample inventory:** Sun TV / Sun NXT

**Public verification**

- The Sun NXT Google Play listing identifies **Sun TV Network Limited** as its developer.
- The listing describes Sun NXT as a service offering movies, shows, and live television channels in multiple languages, including Tamil and Telugu.
- The listing explicitly mentions support across phones, tablets, and connected TVs.
- Sun TV's official website presents Sun TV as a television channel.

**What the sample may be getting wrong**

- Rows 3 and 4 should not be merged simply because they share the same parent publisher.
- Sun TV is a television channel, whereas Sun NXT is an OTT application. They are different inventory products.
- The sample classifies Sun TV as CTV. This needs clarification because a linear television channel is not automatically equivalent to programmatic CTV app inventory.
- Sun NXT supports connected-TV devices, but the sample's OTT classification and specific advertising availability still need source confirmation.

**Authorised ad systems and SSPs**

I could not independently verify a current official Sun NXT app-ads.txt seller list or a seller declaration specific to Sun TV's CTV inventory.

No SSP is therefore marked as verified.

**What remains unknown**

- Whether Sun NXT has separate authorised seller relationships for mobile and CTV.
- Which exchanges or SSPs can sell its connected-TV inventory.
- Whether the sample's Sun TV offer is linear television inventory or programmatic CTV inventory.

**How I would close the gap:** Ask Sun TV Network for the official app-ads.txt and ads.txt locations, supported inventory environments, seller IDs, and confirmation of whether the two products have separate deal and supply paths.

### D. Swiggy

**Sample record:** Row 8  
**Sample publisher:** Swiggy  
**Sample inventory:** Swiggy  
**Sample platform:** CTV

**Public verification**

- Swiggy's Google Play listing identifies Swiggy Limited as the app developer.
- AppRankTrends, a third-party app-ads.txt monitoring service, reports one seller account for `swiggy.com/app-ads.txt`, identified as Google AdMob / Ad Manager.
- The reported declaration is:

  `google.com, pub-2814910563621907, DIRECT`

- The AppRankTrends page displays the file check date as **12/6/2026** (6 December 2026). This is a secondary crawl result, not an independently validated publisher confirmation.

**What the sample may be getting wrong**

- The sample classifies Swiggy as CTV. The app-store evidence identifies a mobile application, but this alone does not prove that Swiggy has no separate CTV advertising offering.
- The geography field is missing.
- The inventory's exact advertising environment, supported devices, and delivery mechanism are not supplied.

**Authorised ad systems and SSPs**

The third-party crawl reports Google AdMob / Ad Manager as a DIRECT seller account.

No RESELLER relationship was established from the evidence reviewed. I also did not independently validate the reported seller ID against Google's sellers.json.

This should be treated as a reported declaration requiring primary-source confirmation, not a complete list of Swiggy's authorised advertising partners.

**What remains unknown**

- Whether the reported account applies to the same inventory represented in the sample.
- Whether Swiggy has any separate CTV inventory.
- Whether other seller accounts or SSP relationships exist.
- The campaign geography and actual delivery environment.

**How I would close the gap:** Confirm the current app-ads.txt directly with Swiggy, validate the seller ID against Google's sellers.json, and request the exact inventory product and device-level delivery details.

## 3. Summary of Verification

| Publisher | Identity / ownership finding | Seller verification | Main sample concern |
|---|---|---|---|
| ZEE5 | App operator identified as Z5X Global FZ-LLC | Not independently verified | Duplicate naming, ownership representation, language conflict |
| Network18 | News18 Tamil Nadu confirmed as a regional TV channel | Not independently verified | Duplicate naming and unproven CTV delivery |
| Sun TV Network | Sun NXT developer confirmed as Sun TV Network Limited | Not independently verified | Linear TV channel and OTT app are different products |
| Swiggy | App developer identified as Swiggy Limited | Google DIRECT account reported by third-party crawl; seller ID not independently validated | CTV classification and missing geography |

## 4. What This Means for SpendOptix

Public verification should enrich the canonical inventory model, not overwrite source data blindly.

I would store the following evidence for every publisher and inventory item:

- Official publisher and operating entity.
- App or channel name and stable identifier.
- Official website and app-store listing.
- ads.txt / app-ads.txt URL.
- Advertising system domain and seller account ID.
- DIRECT or RESELLER relationship.
- sellers.json validation result.
- Evidence URL and retrieval timestamp.
- Verification status and reviewer notes.

I would use three verification states:

- **Verified:** Public evidence supports the identity or seller relationship and the relevant seller ID has been checked.
- **Partially verified:** Some publisher or app details are confirmed, but seller or inventory-level evidence is incomplete.
- **Unverified:** The required evidence could not be established.

A missing or inaccessible seller file should not automatically be treated as proof of unauthorised inventory. It should trigger a verification request and remain clearly flagged.

## 5. Sources

All sources below were reviewed on 10 December 2026 unless otherwise indicated.

### ZEE5
- [ZEE5 Google Play listing](https://play.google.com/store/apps/details?id=com.graymatrix.did)
- [ZEE5 Terms of Use](https://www.zee5.com/termsofuse)
- [ZEE5 supported devices and system requirements](https://helpcenter.zee5.com/portal/en/kb/articles/what-are-the-supported-devices-and-system-requirements)

### Network18
- [Network18 Google Play developer listing](https://play.google.com/store/apps/developer?hl=en_IN&id=Network18)
- [Network18 Annual Report 2024–25](https://nsearchives.nseindia.com/annual_reports/AR_26541_NETWORK18_2024_2025_A_11062025193548.pdf)

### Sun TV Network
- [Sun NXT Google Play listing](https://play.google.com/store/apps/details?id=com.suntv.sunnxt)
- [Sun TV Network official website](https://www.sunnetwork.in/)
- [Sun NXT official website](https://www.sunnxt.com/)

### Swiggy
- [Swiggy Google Play listing](https://play.google.com/store/apps/details?id=in.swiggy.android)
- [Swiggy app-ads.txt](https://swiggy.com/app-ads.txt)
- [Third-party AppRankTrends app-ads.txt monitoring result](https://appranktrends.com/en/app/android/in.swiggy.android?country=in) — page displays a check date of 12/6/2026 (6 December 2026).

### Industry standards
- [Google: ads.txt and app-ads.txt overview](https://support.google.com/admanager/answer/7441288)
- [Google: DIRECT and RESELLER definitions](https://support.google.com/adsense/answer/9785052)
- [Google: sellers.json explanation](https://support.google.com/admanager/answer/9761171)
- [IAB Tech Lab: ads.txt and app-ads.txt](https://iabtechlab.com/ads.txt/)

## 6. Limitations

This review establishes public identity and product evidence where available. It does not establish a complete or definitive list of authorised SSPs for all four publishers.

For three publishers, I could not independently validate current seller declarations. For Swiggy, the seller information comes from a third-party crawl and still requires primary-source and sellers.json validation.

The next verification step should be direct confirmation from publisher ad-operations teams, supported by seller files, seller IDs, sample deal IDs, and supply-chain evidence.
