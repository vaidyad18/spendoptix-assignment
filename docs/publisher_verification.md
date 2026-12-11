# Public Publisher and Seller Verification

**Publishers selected:** ZEE5, Network18, Sun TV Network, and Swiggy.

## 1. Method and evidence standard

For each publisher I separate four questions:

1. Who owns or operates the app/channel?
2. What platform and content does the public evidence establish?
3. Which seller accounts are declared in the publisher's ads.txt/app-ads.txt, and are they DIRECT or RESELLER?
4. Can those seller IDs be matched to the seller's entry in sellers.json, and does the evidence apply to this exact inventory/deal?

A publisher or app-store listing can verify identity and supported devices, but it does not establish programmatic seller authorisation. An ads.txt/app-ads.txt declaration identifies a seller relationship for a domain/app; sellers.json helps identify the seller account. Neither alone proves that a particular package, geography, CTV device, deal ID, or campaign is available.

I added `scripts/verify_sellers.py` to fetch publisher ads.txt/app-ads.txt files and parse seller declarations. Its default mode is collection-only. The optional `--validate-sellers-json` flag checks seller IDs against sellers.json, fetching each distinct ad-system domain once. Run it from the repository root:

```bash
python scripts/verify_sellers.py

# Optional seller-ID cross-check (may take longer)
python scripts/verify_sellers.py --validate-sellers-json --timeout 5
```

It writes fetch results and parsed seller declarations under `data/publisher_verification/`. The crawler is a reproducible collection aid, not an authorisation certification. Google uses its published sellers.json storage endpoint; for other ad-system domains the crawler tries the standard /sellers.json path. Some providers may require a documented endpoint override. A 404, blocked request, or missing file is recorded as unavailable, not proof that the publisher has no authorised partners.

## 2. Publisher findings

### A. ZEE5

**Sample records:** Rows 12 and 13  
**Sample names:** ZEE5 / Zee5  
**Public identity evidence:** The Google Play listing and ZEE5 terms identify Z5X Global FZ-LLC as the app/service operator. ZEE5's help centre lists supported big-screen devices, including smart-TV platforms.

**What the sample may get wrong:** The source publisher field says Zee Entertainment, while the public app/legal operator is Z5X Global FZ-LLC. Store the operating entity and parent/group relationship separately rather than overwriting one with the other. Rows 12 and 13 are strong identity candidates because the names normalize to the same app name, but language coverage and source offers still need separate treatment.

**Seller authorisation:** The 11 December automated run returned HTTP 403 for both `zee5.com/ads.txt` and `zee5.com/app-ads.txt`. I attempted browser retrieval on the `www.zee5.com` host but could not obtain current file contents in this environment. The crawler is configured to retry the `www` host with a browser-like User-Agent, but that retry has not yet run. No current seller declaration is verified; the access block is not evidence that ZEE5 has no authorised sellers.

**Open questions:** Which seller accounts apply to ZEE5 mobile versus CTV; whether the sample offers are the same supply; and which languages are available for the exact ad product.

### B. Network18 / News18 Tamil Nadu

**Sample records:** Rows 6 and 7  
**Public identity evidence:** Network18's FY2024–25 annual report lists News18 Tamil Nadu among its regional television channels. Network18's Google Play developer listing identifies the publisher of its News18 news app.

**What the sample may get wrong:** Rows 6 and 7 use spelling variants and are candidate duplicates, not a confirmed merge. The annual report supports the existence of the regional TV channel, but it does not prove that the sample's inventory is a CTV app or connected-TV programmatic placement. A mobile News18 app and a linear regional channel must remain distinct inventory products.

**Domain-level ad-system declarations (News18.com):** The retrieved `news18.com` ads.txt and app-ads.txt contain 1,612 declarations: 456 DIRECT and 1,156 RESELLER. The most frequent declared ad systems are:

| Ad system domain | DIRECT | RESELLER | Total declarations |
|---|---:|---:|---:|
| Google (`google.com`) | 68 | 73 | 141 |
| PubMatic (`pubmatic.com`) | 27 | 109 | 136 |
| Rubicon Project / Magnite (`rubiconproject.com`) | 20 | 96 | 116 |
| Smart AdServer (`smartadserver.com`) | 9 | 64 | 73 |
| OpenX (`openx.com`) | 10 | 50 | 60 |

These are seller relationships declared for the `news18.com` domain, aggregated across ads.txt and app-ads.txt. DIRECT means the publisher declares a direct relationship with that seller account; RESELLER means the seller is authorised through another entity. This does **not** prove that these paths apply to the News18 Tamil Nadu CTV channel, its exact app/device, or any specific deal. The sample provides no seller ID or deal evidence to make that connection.

**Seller authorisation:** I could not establish a current, primary-source seller declaration specific to the News18 Tamil Nadu CTV inventory. These declarations identify the ad systems present in the News18.com domain files, but must not be assumed to cover every Network18 app, channel, or deal.

**Open questions:** Exact app/channel identifier, CTV distribution partner, official seller-file URL, seller IDs and deal-level supply path.

### C. Sun TV Network / Sun NXT

**Sample records:** Rows 3 and 4  
**Public identity evidence:** The Sun NXT Google Play listing identifies Sun TV Network Limited as developer and describes a multilingual OTT service with connected-TV support. Sun TV's official website separately presents the Sun TV channel.

**What the sample may get wrong:** Sun TV and Sun NXT are different products under the same publisher. They should not share one inventory ID merely because the parent is the same. Sun TV's sample CTV label needs clarification: a linear channel is not automatically programmatic CTV app inventory. Sun NXT's support for connected-TV devices does not, by itself, prove that the sample's OTT offer is available as CTV advertising.

**Seller authorisation:** The 11 December automated run returned HTTP 403 for both `sunnxt.com/ads.txt` and `sunnxt.com/app-ads.txt`. I attempted browser retrieval on the `www.sunnxt.com` host but could not obtain current file contents in this environment. The crawler is configured to retry the `www` host with a browser-like User-Agent, but that retry has not yet run. No current seller declaration is verified; the access block is not evidence that Sun NXT has no authorised sellers.

**Open questions:** Separate seller relationships for Sun NXT mobile and CTV, and whether row 3 describes linear TV or a programmatic CTV product.

### D. Swiggy

**Sample record:** Row 8  
**Public identity evidence:** The Google Play listing identifies Swiggy Limited as the developer of the Swiggy mobile application. The crawler directly retrieved `https://www.swiggy.com/app-ads.txt` with HTTP 200. The file contains:

```
OWNERDOMAIN=swiggy.com
google.com, pub-2814910563621907, DIRECT, f08c47fec0942fa0
```

This is primary publisher-file evidence of a Google DIRECT declaration on the retrieved domain. The optional validation run matched this seller ID to a sellers.json entry identifying Swiggy Limited (`swiggy.com`). This strengthens the domain-level identity evidence, but the declaration still does not prove that it applies to row 8's exact inventory or CTV label.

**What the sample may get wrong:** The sample labels Swiggy as CTV. The app-store listing supports the existence of a mobile app, so the row should be held for clarification and a provisional in-app suggestion can be recorded separately. This does not prove that Swiggy has no separate CTV product. Geography is missing.

**Seller authorisation:** The directly retrieved app-ads.txt declares Google as DIRECT. The optional validation run matched the seller ID to a sellers.json entry identifying Swiggy Limited (`swiggy.com`). This is a domain-level seller identity match, not proof of row 8's exact inventory-level authorisation. No RESELLER relationship was established by the Swiggy file reviewed.

**Open questions:** Does the declared Google seller account apply to the exact inventory in row 8? Is there a separate CTV product? What geo and delivery environment does the offer cover?

## 3. Verification summary

| Publisher | Public identity / product finding | Seller-file evidence | Status |
|---|---|---|---|
| ZEE5 | App operator identified as Z5X Global FZ-LLC; smart-TV support listed | No primary seller declaration validated | Partially verified identity; seller path unverified |
| Network18 | News18 Tamil Nadu identified as a regional TV channel | No seller declaration validated for this CTV inventory | Partially verified identity; CTV/seller path unverified |
| Sun TV Network | Sun TV channel and Sun NXT OTT app are distinct products | No primary seller declaration validated | Partially verified identity; seller path unverified |
| Swiggy | Swiggy Limited identified as mobile-app developer | Google DIRECT declaration in app-ads.txt matched to a sellers.json entry for Swiggy Limited (`swiggy.com`) | Domain-level seller identity matched; row 8 inventory/deal remains unverified |

**Important:** This review does not establish a definitive authorised SSP list for any of the four sample offers. It would be misleading to invent seller names or label an unverified seller relationship as DIRECT/RESELLER. The crawler makes the retrieval and validation step reproducible; its generated results must be inspected before making stronger claims.

## 4. Sources

- [ZEE5 Google Play listing](https://play.google.com/store/apps/details?id=com.graymatrix.did)
- [ZEE5 Terms of Use](https://www.zee5.com/termsofuse)
- [ZEE5 supported devices](https://helpcenter.zee5.com/portal/en/kb/articles/what-are-the-supported-devices-and-system-requirements)
- [Network18 Google Play developer listing](https://play.google.com/store/apps/developer?hl=en_IN&id=Network18)
- [Network18 Annual Report 2024–25](https://nsearchives.nseindia.com/annual_reports/AR_26541_NETWORK18_2024_2025_A_11062025193548.pdf)
- [Sun NXT Google Play listing](https://play.google.com/store/apps/details?id=com.suntv.sunnxt)
- [Sun TV Network official website](https://www.sunnetwork.in/)
- [Sun NXT official website](https://www.sunnxt.com/)
- [Swiggy Google Play listing](https://play.google.com/store/apps/details?id=in.swiggy.android)
- [Swiggy app-ads.txt](https://swiggy.com/app-ads.txt) — retrieved directly by the crawler; contains a Google DIRECT declaration.
- [Polimer News official About page](https://www.polimernews.com/about-us) — identifies Polimer News as a Tamil news channel.
- [TRAI FTA channel list (31 March 2026)](https://www.trai.gov.in/sites/default/files/2026-04/List%20of%20FTA%20channels%20%28Other%20than%20pay%20channel%20reported%20to%20TRAI%20by%20broadcasters%29%20as%20on%2031.03.2026.pdf) — lists Polimer News as Tamil.
- [Google ads.txt/app-ads.txt guidance](https://support.google.com/admanager/answer/7441288)
- [Google DIRECT and RESELLER definitions](https://support.google.com/adsense/answer/9785052)
- [Google sellers.json guidance](https://support.google.com/admanager/answer/9761171)
- [IAB Tech Lab ads.txt](https://iabtechlab.com/ads.txt/)

## 5. Limitations and next steps

A failed or unavailable seller-file request is not proof that inventory is unauthorised. Seller-file evidence must be connected to the exact app/domain, inventory product, seller account, and deal. For each publisher, the next step is to obtain the official file location and a sample deal ID from ad operations, then validate every seller account against its ad system's sellers.json and confirm the supply path.


## 6. Reproducible crawler run (11 December 2026)

The automated run checked eight configured publisher-file URLs. Network18/News18 and Swiggy ads.txt/app-ads.txt returned HTTP 200; ZEE5 and Sun NXT returned HTTP 403 on both configured endpoints. Browser retrieval attempts against the `www` hosts did not expose current file contents in this environment. The crawler configuration now uses `www.zee5.com` and `www.sunnxt.com` with a browser-like User-Agent for a repeat attempt, but that network retry has not yet been executed. The current checked-in fetch report therefore retains the confirmed 403 results. This access limitation is inconclusive and does not imply that no authorised sellers exist.

The four retrieved files yielded 1,614 declarations: 1,612 from Network18 and two from Swiggy. Network18's declarations comprise 456 DIRECT and 1,156 RESELLER relationships. The top domain-level ad systems are listed in section 2B. The 1,614 rows are declarations, not unique sellers, and repeated entries can occur across ads.txt and app-ads.txt.

The sellers.json validation checked 239 distinct ad-system domains. After correcting the Bidscube row, results are 1,332 seller-ID matches, 216 IDs not found, 21 HTTP 403 fetch failures and 45 other fetch/lookup errors. The Bidscube endpoint returned a parseable sellers.json with zero seller records, so seller ID `1605` is now explicitly classified as not found rather than left as a misleading “Loaded sellers.json” status. These are declaration-level lookup outcomes, not an authorisation success rate. A seller-ID match establishes only that the account appears in that ad system's sellers.json; it does not establish that the publisher declaration covers a particular package, app, device, geography, CTV placement or deal.

The Swiggy declaration `google.com, pub-2814910563621907, DIRECT, f08c47fec0942fa0` matched a sellers.json entry identifying Swiggy Limited (`swiggy.com`). This is domain-level seller identity evidence only. Network18's declarations likewise cannot be mapped to rows 6–7 without an exact seller ID and deal/supply-path evidence.
