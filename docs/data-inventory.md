# Data inventory

Written 2026-12-13 as the data feasibility check, before any code. Decisions taken from it are in [decisions.md](decisions.md). Free-data-only scope (no Bloomberg, WRDS, I/B/E/S; no consensus).

Rules used: every claim carries a link; anything I could not confirm is marked **unverified** with what I tried. Missing stays missing. Nothing was logged into, nothing paid was downloaded. Where a number comes only from a news article or aggregator and not the filing, it is marked "secondary". Figures quoted are spot checks of the latest quarters, not a full history (the fundamentals CSVs build that).

Date of research: 2026-12-13 (data through 2026-12-11).

## 1. Summary of what blocks the project

1. **Freight index history is the real gate.** The only index I could confirm exists with 10+ weekly years (SCFI, CCFI) has no free, scriptable history from its publisher: the SSE site shows only current and previous values anonymously, and its per-date history lookup demands a login. Details in section 3. Nothing in this file proves a free 10+ year weekly series is obtainable by script. This is unresolved, not a pass.
2. Volume disclosure is confirmed from primary filings for Maersk, Hapag-Lloyd, ZIM, Matson (containers, not TEU) and, via secondary sources only, COSCO and HMM. It is **not found** for Evergreen, Yang Ming and Wan Hai.
3. ZIM is still listed but has a signed cash takeover by Hapag-Lloyd targeted to close Q1 2027.

## 2. Carriers

Currency amounts in local currency as filed. USD conversion is T2's job (section 5 recommends the FX source).

### 2.0 Quick table

| Carrier | Primary listing | Listed now? | Frequency | Volume unit (quarterly) | Liner/segment revenue line matches volume? | Monthly revenue | Rec. basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Maersk | Nasdaq Copenhagen, MAERSK B | yes | quarterly (Q1-Q3 interim + annual) | FFE loaded, Ocean | yes, Ocean segment | no | segment |
| Hapag-Lloyd | Xetra/Frankfurt, HLAG | yes | quarterly | TEU, Liner Shipping | yes, Liner Shipping | no | segment |
| ZIM | NYSE, ZIM | yes (merger pending) | quarterly | TEU carried, whole company | n/a, single segment | no | group |
| Matson | NYSE, MATX | yes | quarterly | containers (FEU) by service | partly, see 2.4 | no | segment (with caveat) |
| Evergreen | TWSE, 2603 | yes | quarterly (TWSE) | not found | not found | yes | unverified |
| Yang Ming | TWSE, 2609 | yes | quarterly | not found | not found | yes | unverified |
| Wan Hai | TWSE, 2615 | yes | quarterly | not found | not found | yes | unverified |
| HMM | KRX, 011200 | yes | quarterly | TEU (secondary source only) | unverified | no evidence found | unverified |
| COSCO Shipping Holdings | SSE 601919 and HKEX 1919 | yes (both) | quarterly | TEU, container shipping segment | yes, container shipping segment | no evidence found | segment |

### 2.1 Maersk (A.P. Moller - Maersk)

1. Listing: Nasdaq Copenhagen (MAERSK B; MAERSK A also listed). Still listed; investor pages live ([investor.maersk.com](https://investor.maersk.com/stock/major-shareholders)).
2. Frequency: quarterly interim reports (Q3 2025 report dated 6 Nov 2025). Quarter count and start of quarterly reporting: **unverified** (did not open the archive). Q3 2024 comparatives exist in the Q3 2025 report ([ESEF filing](https://filings.xbrl.org/549300D2K6PKKKXVNN73/2025-09-30/ESEF/DK/0/APMM-2025-09-30-en/reports/APMM-2025-09-30-en.xhtml)).
3. Volume: "Loaded volumes (FFE in '000)" for Ocean: Q3 2025 3,397; Q3 2024 3,175; 9M 2025 9,558; FY2024 12,338 (same ESEF filing). Since when: **unverified**.
4. Revenue basis: Ocean segment revenue Q3 2025 USD 9,177m (Q3 2024 11,107m); Logistics & Services 3,983m; Terminals 1,448m; eliminations -402m; group 14,206m (same filing). Ocean revenue and loaded FFE describe the same business (container liner), so Ocean is the match. Recommend **segment**: group adds Logistics & Services (about 28% of group) and Terminals, which do not move with spot rates.
5. Monthly revenue: none found (unverified; no monthly figures in the IR pages reached).
6. Currency USD. Timing: release 6 Nov 2025 ([report](https://investor.maersk.com/da/events/event-details/interim-report-3nd-quarter-2025)); this is about 37 days after quarter end. Time of day: **unverified** (page returned 403).
7. Free float: not published. Maersk's page shows A.P. Moller Holding 43.71% of capital / 52.01% of votes, two foundations 9.90% and 4.30%, treasury 5.03% (as of 5 Sep 2025) ([major shareholders](https://investor.maersk.com/stock/major-shareholders)). Free float and daily traded value: **unverified** (a sum of the above would be my arithmetic, not a published figure).
8. Spot exposure: Ocean is about 65% of Q3 2025 group revenue (9,177 / 14,206, my division of the filed figures). Share of Ocean that is spot vs contract: **unverified**.
9. Links: [Q3 2025 press release](https://www.maersk.com/news/articles/2025/11/06/maersk-reports-strong-q3-2025-results), [ESEF report](https://filings.xbrl.org/549300D2K6PKKKXVNN73/2025-09-30/ESEF/DK/0/APMM-2025-09-30-en/reports/APMM-2025-09-30-en.xhtml).
10. Prices: see 2.10.

### 2.2 Hapag-Lloyd

1. Listing: Frankfurt/Xetra, HLAG. Still listed (H1 2026 investor report exists: [HLAG_Investor_Report_H1_2026.pdf](https://www.hapag-lloyd.com/content/dam/website/downloads/ir/HLAG_Investor_Report_H1_2026.pdf)).
2. Frequency: quarterly (Q3 2025 investor report published 13 Nov 2025). Start of quarterly series and count: **unverified**. Prices start 2015-11-06 on Yahoo (see 2.10), which suggests a Nov 2015 IPO; reporting history itself unverified.
3. Volume: Liner Shipping "Transport volume TTEU": Q3 2025 3,425; Q3 2024 3,227; 9M 2025 10,170; plus freight rate USD/TEU 1,391 ([9M 2025 investor report](https://www.hapag-lloyd.com/content/dam/website/downloads/ir/HLAG_Investor_Report_9M_2025.pdf)). Since when: **unverified**.
4. Revenue basis: Liner Shipping revenue USD 5,357m (Q3 2025); Terminal & Infrastructure 131m; group 5,460m (same report). Terminal & Infrastructure is about 2.4% of group, so group and segment are close. Recommend **segment** because the volume figure is Liner Shipping only and the segment line is published.
5. Monthly revenue: none found.
6. Currency: consolidated statements in EUR; the investor report states it presents "calculated USD figures" (same report; EUR-reporting basis is from that disclaimer and a search summary, **unverified** against the statutory report). Timing: 13 Nov 2025 (about 44 days). Time of day unverified.
7. Free float: 3.6% at 30 June 2026 per Hapag-Lloyd's investor material as relayed by a search summary (CSAV 30.0%, Kuehne 30.0%, Hamburg 13.9%, QIA 12.3%, PIF 10.2%); I did not open the H1 2026 PDF to confirm, treat as **unverified**. Hamburg's stake corroborated by [hamburg.de](https://www.hamburg.de/politik-und-verwaltung/behoerden/finanzbehoerde/aktuelles/hamburg-haelt-am-erfolgreichen-staedtischen-engagement-bei-hapag-lloyd-fest-1162980). A float this small means thin trading. Daily traded value: **unverified**.
8. Spot exposure: Liner Shipping 98% of group revenue (5,357 / 5,460). Spot vs contract split: **unverified**.
9. Links: [9M 2025 investor report](https://www.hapag-lloyd.com/content/dam/website/downloads/ir/HLAG_Investor_Report_9M_2025.pdf), [Hapag-Lloyd ZIM merger release](https://www.hapag-lloyd.com/pt/company/press/releases/2026/02/hapag-lloyd-signs-merger-agreement-with-zim.html) (returned 403; content via ZIM's release).

### 2.3 ZIM

1. Listing: NYSE, ZIM. Still listed. Hapag-Lloyd agreed 16 Feb 2026 to buy ZIM for USD 35.00/share cash; ZIM holders approved 30 Apr 2026; Israeli "Golden Share" approval outstanding, Hapag plans to refile; target close Q1 2027; ZIM "operates in the ordinary course" and still reports ([Q3 2026 release](https://www.prnewswire.com/il/news-releases/zim-reports-industry-leading-third-quarter-2026-profitability-driven-by-favorable-market-conditions-and-focused-strategic-execution-302943732.html)). One article claims the deal already closed ([Maritime Gateway, 16 Feb 2026](https://www.maritimegateway.com/hapag-lloyd-integrates-zim-achieves-fourth-largest-carrier-status)); ZIM's own Nov 2026 release contradicts it, so I treat that article as wrong.
2. Frequency: quarterly. NYSE price history starts 2021-01-28 (Yahoo), so at most about 22 quarters through Q3 2026. First quarterly report date: **unverified**. The IR page I reached lists only proxy documents ([investors.zim.com](https://investors.zim.com/financials/quarterly-results/default.aspx)).
3. Volume: "Carried volume (K-TEUs)": Q3 2025 926; Q3 2024 970; Q3 2026 962; 9M 2026 2,750 ([Q3 2025 release](https://investors.zim.com/news/news-details/2025/ZIM-Reports-Financial-Results-for-the-Third-Quarter-of-2025/default.aspx), [Q3 2026 release](https://www.prnewswire.com/il/news-releases/zim-reports-industry-leading-third-quarter-2026-profitability-driven-by-favorable-market-conditions-and-focused-strategic-execution-302943732.html)).
4. Revenue basis: single reportable segment (release reports consolidated results only); revenue "income from voyages and related services" USD 1,777.2m Q3 2025, USD 2.71bn Q3 2026. Recommend **group** (equals liner).
5. Monthly revenue: none found.
6. Currency USD, IFRS. Q3 2025 released 20 Nov 2025 (51 days); Q3 2026 released 18 Nov 2026 at 14:00 IST, call 8:00 ET. Report 6-K vs 20-F form type: **unverified**.
7. Free float and daily traded value: **unverified**. Because of the pending cash deal, price will track USD 35.00 and be useless as an earnings-reaction signal for 2026 quarters (my inference from the deal terms, not a sourced fact).
8. Spot exposure: whole company is container liner; spot share **unverified**.
9. Links as above.

### 2.4 Matson

1. Listing: NYSE, MATX. Still listed (10-K for FY2025 filed: [SEC](https://www.sec.gov/Archives/edgar/data/3453/000110465926020944/matx-20251231x10k.htm)). 30,439,310 shares outstanding at 13 Feb 2026; non-affiliate market value USD 3.47bn at 30 Jun 2025 (same 10-K).
2. Frequency: quarterly 10-Q/8-K. Quarter count: **unverified** (US filer; EDGAR holds all, T2 to count). Prices go back to 1973 (Yahoo).
3. Volume: container counts in FEU by service: Q3 2025 Hawaii 36,300; Alaska 23,100; China 34,900; Guam 4,600; Other 4,600 ([Q3 2025 earnings release](https://www.sec.gov/Archives/edgar/data/3453/000110465925106277/matx-20251104xex99d1.htm)). Not a total TEU; the unit is FEU/containers. Since when: **unverified**.
4. Revenue basis: Ocean Transportation USD 718.3m, Logistics 161.8m, consolidated 880.1m (Q3 2025). Ocean Transportation includes Hawaii, Alaska, Guam/Micronesia, China service, Okinawa/South Pacific plus stevedoring and terminal services ([Q3 2025 10-Q](https://www.sec.gov/Archives/edgar/data/3453/000110465925106604/matx-20250930x10q.htm)). Volume covers the services inside Ocean Transportation, so use **segment** (Ocean Transportation), but note it is mostly domestic Jones Act trade.
5. Monthly revenue: none (US filer).
6. Currency USD. Q3 2025 released 4 Nov 2025 (35 days), call 4:30 pm ET; release time itself not stated.
7. Free float / daily traded value: **unverified**.
8. Spot exposure: Hawaii plus Alaska (Jones Act) were about 51% of Ocean Transportation revenue in 2025 (50% in 2024, 55% in 2023), per the 10-K. Guam is not in that figure. China service is the only trade tied to spot transpacific rates; its revenue share is **unverified** (the 10-K note that would give it was past the section I read). China volume was 34,900 of about 103,500 FEU in Q3 2025 (my sum of the table), which overstates revenue weight because Hawaii/Alaska ships carry more revenue per box (unverified).
9. Links as above.

### 2.5 Evergreen Marine

1. Listing: TWSE 2603, listed 1987-09-21, capital NT$21.65bn ([TWSE company page](https://www.twse.com.tw/pdf/en/2603_en.pdf)). Still listed.
2. Frequency: quarterly (Q3 2025 revenue NT$96.92bn, net profit NT$21.75bn, secondary: [uanalyze](https://uanalyze.com.tw/articles/7954138564)). TWSE page shows EPS by Q1/H1/9M/FY back to 2021. Primary filings (MOPS) not opened; count **unverified**.
3. Volume: no quarterly TEU figure found in primary or secondary sources. A secondary summary of an Oct 2026 investor deck mentions a "2026 lifting volume target 5m TEU" ([Quartr](https://quartr.com/events/evergreen-marine-corporation-taiwan-2603-investor-presentation_FG31PhqE)), so decks contain volume; I could not open the decks. **Unverified**.
4. Revenue basis: consolidated; segment line matching volume **not found**. Evergreen's consolidated group includes terminals and other subsidiaries (unverified). Basis: **unverified**.
5. Monthly revenue: **yes**. TWSE page lists monthly revenue, e.g. Nov 2026 NT$50.73bn, Oct 2026 NT$53.60bn, Sep 2026 NT$49.71bn, back to Dec 2021 on that page ([TWSE](https://www.twse.com.tw/pdf/en/2603_en.pdf)). Earlier start: unverified (page window only). Deadline: the 10th of the next month, from a Taipei City government table citing Securities and Exchange Act Art. 36 ([source](https://www.laws.taipei.gov.tw/lawatt/SLaw/138096/03110209090027-002.pdf)); I did not find the current statute text. Nov 2026 was already visible on 2026-12-11. Free machine-readable feed: TWSE OpenAPI `https://openapi.twse.com.tw/v1/opendata/t187ap05_L` returned the current month's revenue for all TWSE-listed firms without a key (tested, current month only).
6. Currency TWD. Q3 2025 report ~13 Nov 2025 (secondary: [Taipei Times](https://www.taipeitimes.com/News/biz/archives/2025/11/13/2003847149)). Time of day unverified.
7. Free float: unverified. Traded value: median of the last 30 sessions (2 Nov to 11 Dec 2026) about NT$3.0bn per day (price x volume from the TWSE page; mean NT$4.2bn). USD figure needs an FX rate (about NT$30 per USD is implied by one article's NT$35.027bn = USD 1.159bn conversion, so roughly USD 100m; approximate).
8. Spot exposure: unverified.
9. Links: above.

### 2.6 Yang Ming

1. TWSE 2609, listed 1992-04-20, capital NT$34.92bn ([TWSE](https://www.twse.com.tw/pdf/en/2609_en.pdf)). Still listed.
2. Quarterly. Q3 2025 revenue about NT$42.09bn (board approved 12 Nov 2025; secondary: [Baird](https://www.bairdmaritime.com/shipping/boxships/yang-ming-posts-nine-month-profit-of-455m-in-2025)). One outlet gave NT$35.03bn, which is Wan Hai's figure; I treat it as an error. Count **unverified**.
3. Volume: **not found**. A Lloyd's List snippet mentions "liftings" in TEU ([Lloyd's List](https://lloydslist.maritimeintelligence.informa.com/LL1127494/Yang-Ming-narrows-firstquarter-loss)), year unclear. Yang Ming's IR page 404'd at the URLs I tried. **Unverified**.
4. Revenue basis: unverified.
5. Monthly revenue: **yes**. Oct 2026 NT$21.04bn, Nov 2026 NT$21.17bn, Oct 2025 NT$11.53bn ([TWSE](https://www.twse.com.tw/pdf/en/2609_en.pdf)). Deadline same as 2.5.
6. TWD. Board approval 12 Nov 2025 (about 43 days).
7. Float unverified. Government holders: MOTC about 13.39% and National Development Fund 13.17% in one source, other sources differ ([Simply Wall St](https://simplywall.st/stocks/tw/transportation/twse-2609/yang-ming-marine-transport-shares/ownership)); treat as unverified. Median daily traded value over last 30 sessions about NT$0.88bn (TWSE page), roughly USD 30m.
8. Spot exposure unverified.

### 2.7 Wan Hai

1. TWSE 2615, listed 1996-05-16, capital NT$28.06bn ([TWSE](https://www.twse.com.tw/pdf/en/2615_en.pdf)). Still listed.
2. Quarterly. Q3 2025 revenue NT$35.03bn, 9M NT$106.97bn; consolidated report approved 11 Nov 2025 ([Baird](https://www.bairdmaritime.com/shipping/boxships/wan-hai-lines-posts-660m-nine-month-profit-in-2025)). Q3 2026 revenue NT$59.62bn (secondary: [chinatimes](https://wantrich.chinatimes.com/news/20261111900382-420101)). Count unverified.
3. Volume: **not found**. A 21 Oct 2025 investor call reported cargo share by region (Asia intra-regional 56% of volume, US and South America 20%), but no TEU total ([chinatimes](https://wantrich.chinatimes.com/news/20251111900658-420101) summary). Unverified.
4. Revenue basis unverified.
5. Monthly revenue: **yes**. Sep 2026 NT$21.78bn, Oct 2026 NT$23.44bn, Nov 2026 NT$23.13bn ([TWSE](https://www.twse.com.tw/pdf/en/2615_en.pdf)). Deadline as 2.5.
6. TWD; Q3 2025 on 11 Nov 2025 (42 days).
7. Float unverified. Median daily traded value about NT$1.6bn (30 sessions), roughly USD 50m.
8. Spot exposure: Asia intra-regional is about 37% of revenue and US plus South America 38% in H1 2025 (same call summary). Not a spot figure.

### 2.8 HMM

1. KRX 011200. Still listed (Q3 2026 results reported: [Seatrade](https://www.seatrade-maritime.com/containers/hmm-q3-profit-soars-405-)).
2. Quarterly. Q3 2025 revenue KRW 2,706bn; 9M KRW 8,184bn ([Shipping Telegraph](https://shippingtelegraph.com/container-news/hmm-maintains-profitability-market-conditions-to-remain-weak-in-q4/)). Count unverified; HMM IR pages not reached (hmm21.com timed out).
3. Volume: Q3 2025 2.93m TEU (+3.5% y/y), from one Korean-language secondary source relayed by a search summary; **unverified**. Earlier quarters: Q3 2017 1.05m TEU, Q3 2020 1.04m TEU ([FreightWaves](https://www.freightwaves.com/news/hmm-posts-loss-in-q3-2017)).
4. Revenue basis: unverified (HMM also has a bulk business; share unverified).
5. Monthly revenue: no evidence found.
6. KRW. Q3 2025 reported about 13 Nov 2025 ([Asiae](https://www.asiae.co.kr/en/article/2025111315263413403)).
7. Float: KDB and KOBC held 57.9% in early 2024 and "67%" after conversions per TradeWinds, dates unverified ([Korea Times](https://www.koreatimes.co.kr/amp/economy/20240521/kdb-kobc-stakes-in-hmm-to-increase-with-stock-conversion-rights)). Daily traded value unverified.
8. Spot exposure unverified.

### 2.9 COSCO Shipping Holdings

1. Listed on SSE (601919) and HKEX (1919). Still listed. Which listing to use was an open choice (the H share was picked, see decisions.md); the SSE A share is the larger float and CNY-quoted, the H share is HKD ([FreightWaves](https://www.freightwaves.com/news/cosco-profit-rockets-81-as-ocean-freight-revenue-climbs-in-q3) gives the ticker 601919.SS).
2. Quarterly (unaudited Q3 reports; Q3 2025 on 30 Oct 2025, Q3 2026 around 9 Nov 2026 per FreightWaves date). Count unverified. Prices: A share from 2007-06-25, H share from 2005-06-29 (Yahoo).
3. Volume: container shipping segment Q3 2026 7.21m TEU (+4.46%); 9M 2025 20.18m TEU (+6.01%) ([FreightWaves](https://www.freightwaves.com/news/cosco-profit-rockets-81-as-ocean-freight-revenue-climbs-in-q3), [Baird](https://www.bairdmaritime.com/shipping/boxships/cosco-shipping-holdings-reports-drop-in-q3-net-profit-as-freight-rates-fall)). Primary HKEX filing not opened; a Q3 2025 single-quarter TEU figure is **unverified**.
4. Revenue basis: Q3 2026 container segment about USD 10.98bn vs group about USD 11.34bn (FreightWaves), about 97%. Group Q3 2025 CNY 58.50bn. Group includes terminals (the Q3 2025 terminal line was CNY 3.31bn on 8.76m TEU; secondary) and other items. One search summary gave segment revenue above group revenue for Q3 2025, which cannot be right; segment-level figures for 2025 are unverified. Recommend **segment**.
5. Monthly revenue: no evidence found.
6. CNY reporting. Timing about 30-40 days after quarter end; time unverified.
7. Float: China COSCO Shipping Corp and concert parties 45.25% after a June 2025 H-share cancellation ([filing relayed by search](https://www.hkexnews.hk/listedco/listconews/sehk/2025/0922/2025092200376.pdf), unverified); remaining float and traded value unverified.
8. Spot exposure: international liner, with a large domestic and intra-Asia component; unverified.

### 2.10 Free daily adjusted prices

Findings from my own test calls on 2026-12-13:

| Source | Script download, no key? | Adjusted close | Redistribution |
| --- | --- | --- | --- |
| Stooq (`stooq.com/q/d/l/?s=...&i=d`) | **No.** Returns a JavaScript proof-of-work page, not CSV, to a plain HTTP client | unknown | not checked |
| Yahoo Finance chart endpoint (`query1.finance.yahoo.com/v8/finance/chart/<sym>?period1=0&period2=...&interval=1d&events=div,split`) | Yes, returned JSON with adjclose, no key | yes | Unofficial endpoint. I found no Yahoo Finance data licence; the only Yahoo terms I read are the Developer API terms, which bar sharing and commercial use of the APIs ([Yahoo API terms](https://legal.yahoo.com/us/en/yahoo/terms/product-atos/apiforydn/index.html)) and do not clearly cover this endpoint. Treat as **not redistributable**; `make data` can fetch it, never commit it. |
| TWSE `www.twse.com.tw/rwd/en/afterTrading/STOCK_DAY?...&stockNo=2603` | Yes, monthly JSON, no key, unadjusted OHLC. Pre-2010-01-04 queries are refused (tested). | no, unadjusted; adjusting needs dividends | terms **unverified** |

Yahoo history actually returned (daily, test call):

| Carrier | Symbol | First date | Daily rows | Currency |
| --- | --- | --- | --- | --- |
| Maersk B | MAERSK-B.CO | 2000-01-03 | 6,807 | DKK |
| Hapag-Lloyd | HLAG.DE | 2015-11-06 | 2,822 | EUR |
| ZIM | ZIM | 2021-01-28 | 1,475 | USD |
| Matson | MATX | 1973-05-03 | 13,516 | USD |
| Evergreen | 2603.TW | 2000-01-03 | 6,704 | TWD |
| Yang Ming | 2609.TW | 2000-01-03 | 6,704 | TWD |
| Wan Hai | 2615.TW | 2000-01-03 | 6,704 | TWD |
| HMM | 011200.KS | 2000-01-03 | 6,735 | KRW |
| COSCO | 1919.HK / 601919.SS | 2005-06-29 / 2007-06-25 | 5,294 / 4,732 | HKD / CNY |

Note: `range=max` silently returns monthly bars; daily needs explicit `period1`/`period2`. Whether Yahoo adjusts for every dividend and split correctly for these listings is **unverified** (T4 test). Row counts are not checked for gaps.

## 3. Freight indices

Key column is "free history by script + redistribution". Result: **no index in this table is confirmed to have free, scriptable, redistributable history.**

| Index | Frequency | Weekly history starts | Free long history by script? | Publication day/lag | Redistribution | Sources |
| --- | --- | --- | --- | --- | --- | --- |
| SCFI (Shanghai Shipping Exchange) | weekly, 15 routes ex-Shanghai | base 1,000 at 2009-10-16 (replaced an older 2005 index) | **No found.** SSE English page shows current and previous only; the date-lookup form calls `/islogin2` and alerts "please login" if not logged in; subscriptions via sales@sse.net.cn. Current and previous values come from `https://en.sse.net.cn/currentIndex?indexName=scfi` (JSON, no key, tested: current 2026-12-11 = 3,715.63, last 2026-12-04 = 3,606.44). I did not log in and stopped probing the history endpoint. | Friday, 15:00 Beijing time per a single exchange FAQ relayed by search; actual dates set by SSE (unverified from the SSE page itself, which states no time). Lag vs observation: none stated. | **No terms found**; page footer "(c) 2001-2026 Shanghai Shipping Exchange Institute (Prep.) All Rights Reserved". Assume not allowed. | [SSE SCFI](https://en.sse.net.cn/indices/scfinew.jsp), [DSV](https://www.dsv.com/en-nl/our-solutions/modes-of-transport/sea-freight/shanghai-containerized-freight-index), [Lloyd's List](https://lloydslist.maritimeintelligence.informa.com/LL1134494/Shanghai-Shipping-Exchange-launches-freight-index-to-spur-derivative-trading) |
| CCFI (SSE) | weekly | base 1,000 at 1998-01-01 (about 28 years nominal) | **Not found**, same site and subscription model; the CCFI page shows current/previous only. Did not test its endpoint. | weekly; weekday and time unverified | none found; same SSEI copyright footer | [SSE CCFI](https://en.sse.net.cn/indices/ccfinew.jsp), [Cbonds](https://cbonds.com/indexes/94232/) |
| Drewry WCI | weekly composite plus 8 routes | not stated by Drewry. Launch 2011 is my recollection, **unverified** | **Not confirmed.** Listed under "FREE Trackers and Indices" but behind free registration/login; no download link seen. Drewry's paid CFRI product limits historical downloads to a monthly port-pair cap | Thursday ("Thursday, 10 Dec 2026"); time not stated | Source credit "Source: Drewry World Container Index" shown; "All Rights Reserved", Terms page not read | [Drewry WCI](https://www.drewry.co.uk/supply-chain-advisors/supply-chain-expertise/world-container-index-assessed-by-drewry), [methodology](https://www.drewry.co.uk/logistics-executive-briefing/logistics-executive-briefing-articles/world-container-index-methodology), [CFRI](https://www.drewry.co.uk/cfri) |
| Freightos FBX (Baltic) | now daily; weekly from April 2018, daily from Feb 2021 (secondary); Baltic lists data from 2016 | 2016 per Baltic product page (secondary) | **Partly, unverified.** FBX page says "some FBX metrics are free", exports are paid, but also says "download csv files or png charts" and journalists can request CSV by email. Bulk script endpoint not found (my guess at `/api/lane/FBX01` returned the website HTML) | not stated | Not stated; Baltic's data policy says licensed use only, redistribution only as the tier allows | [Freightos FBX](https://www.freightos.com/enterprise/terminal/freightos-baltic-index-global-container-pricing-index/), [Baltic launch note](https://www.balticexchange.com/en/news-and-events/news/member-news/2018/freightos-balticglobalcontainerindexnowavailable.html), [Baltic data policy](https://www.balticexchange.com/en/site-services/data-policy.html) |
| Xeneta XSI | daily short-term index; monthly public long-term indices | public monthly reports from at least May 2019 | **No.** History on request (index@xeneta.com) or via registration | daily | "Xeneta Shipping Index by Compass" attribution requested; terms not read | [Xeneta XSI](https://www.xeneta.com/xsi), [public monthly report](https://www.xeneta.com/news/xeneta-unveils-xsi-public-indices-monthly-report) |

Not checked: Ningbo NCFI, Harpex, Trading Economics/Investing.com re-hosting of SCFI (their licences were not read). If the project needs a 10+ year free weekly series, the options are asking SSE for terms or building a short forward series; the project used the monthly BLS PPI instead (see decisions.md).

## 4. Monthly revenue disclosure

Taiwan: Evergreen, Yang Ming and Wan Hai publish monthly revenue on the TWSE page (section 2.5 to 2.7), with a 10th-of-next-month deadline per the [Taipei City table](https://www.laws.taipei.gov.tw/lawatt/SLaw/138096/03110209090027-002.pdf). Other six carriers: none found. TWSE's OpenAPI gives the current month for all listed firms ([endpoint](https://openapi.twse.com.tw/v1/opendata/t187ap05_L)); history must be taken from MOPS or the company pages, not tested.

## 5. FX source recommendation

Recommend **FRED daily H.10 series via the CSV endpoint** `https://fred.stlouisfed.org/graph/fredgraph.csv?id=<SERIES>` (tested without key, 2026-12-13):

| Currency | FRED id | First obs | Last obs seen |
| --- | --- | --- | --- |
| TWD | DEXTAUS | 1983-10-03 | 2026-12-04 |
| KRW | DEXKOUS | 1981-04-13 | 2026-12-04 |
| CNY | DEXCHUS | 1981-01-02 | 2026-12-04 |
| HKD | DEXHKUS | 1981-01-02 | 2026-12-04 |
| EUR | DEXUSEU | 1999-01-04 | 2026-12-04 |
| DKK | DEXDNUS | 1971-01-04 | 2026-12-04 |

Terms: the FRED API (which needs a key) forbids replicating FRED and requires a notice; third-party series marked "Copyright" need owner permission before use beyond personal use ([FRED terms](https://fred.stlouisfed.org/docs/api/terms_of_use.html)). These H.10 series come from the Federal Reserve Board; I did not read the series notes or Board reuse policy, so whether committing them is allowed is **unverified**. Do not commit; fetch in `make data`.

ECB reference rates are free in CSV (`data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A?format=csvdata`, tested) but cover **no TWD** (HKD, KRW, CNY and DKK are covered, per the [ECB page](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html)). TWD is missing, so ECB alone cannot convert Evergreen, Yang Ming, Wan Hai. ECB copyright page not read; reuse terms **unverified**. Use FRED as primary.

## 6. Preliminary pass/fail

| Check | Result | Evidence |
| --- | --- | --- |
| Freight index, weekly, 10+ years, **free** | **Not met / unresolved.** SCFI (2009) and CCFI (1998) exist long enough, but no free scriptable redistributable history found. Redistribution rights unknown. | section 3 |
| Carriers with quarterly revenue and volume (need 6) | **Confirmed 4 to 6, depends on definitions.** Confirmed from primary filings: Maersk, Hapag-Lloyd, ZIM, Matson (containers, not TEU). Secondary only: COSCO, HMM. None found: Evergreen, Yang Ming, Wan Hai. | section 2 |
| Prices, free daily adjusted, 6+ carriers | **Technically met, licence unclear.** Yahoo returned adjusted daily series for all nine (HLAG from 2015, ZIM from 2021). Stooq not scriptable. Redistribution not allowed or unverified, so prices stay gitignored. | section 2.10 |
| Sample 150 carrier-quarters | **Unverified.** 150 / 9 carriers is about 17 quarters each (Q3 2022 to Q3 2026 is 17). ZIM has at most about 22 quarters since its Jan 2021 listing. Real counts not taken. If only 4 to 6 carriers have volume, 150 is unlikely. | arithmetic only |

## 7. Cut candidates (facts only; decisions are in decisions.md)

- **ZIM**: signed cash takeover at USD 35.00/share, close targeted Q1 2027; pre-2021 history does not exist (NYSE listing 2021).
- **Evergreen, Yang Ming, Wan Hai**: no quarterly TEU or liner-segment revenue found; monthly revenue published by the 10th (section 4).
- **HMM**: volume only from a secondary source; IR page unreachable; state-lender-controlled holdings per 2024 reporting.
- **COSCO**: two listings, quarterly TEU only from secondary sources.
- **Hapag-Lloyd**: reported free float 3.6% (unverified), thin trading likely.
- **Matson**: volume in FEU by service, not TEU; about half of Ocean revenue is Jones Act domestic (51% Hawaii plus Alaska in 2025), so spot freight indices matter only to the China service.

## 8. Everything marked unverified

Quarterly-report start dates and quarter counts for all nine; volume start dates for all; Maersk report time of day and spot share; Hapag EUR reporting basis, free float and traded value; ZIM float, traded value, 6-K/20-F; Matson float, traded value, China revenue share; Evergreen/Yang Ming/Wan Hai volume disclosure, revenue basis, float, spot share, monthly-revenue start before Dec 2021; HMM volume (secondary), basis, float, monthly revenue; COSCO single-quarter TEU 2025, float, monthly revenue; SCFI Friday 15:00 schedule from SSE itself; CCFI weekday, history access; WCI start date, download access, terms; FBX free bulk download and terms; Xeneta terms; Yahoo redistribution terms and adjustment accuracy; TWSE price API terms; FRED/H.10 and ECB reuse terms; Taiwan 10th-of-month rule current statute text.
