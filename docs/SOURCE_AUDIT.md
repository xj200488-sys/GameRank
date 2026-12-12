# GameRank free-source audit (2026-12-13)

## Product scope

- US iPhone App Store Games / Top Free
- US iPhone App Store Games / Top Paid
- China mainland iPhone App Store Games / Top Free
- China mainland iPhone App Store Games / Top Paid

Do not manufacture missing dates. A source is not approved for bulk import merely because its pages are public or free to view.

## Candidate-source matrix

| Source | Price / access | Scope and observed coverage | Rights / constraints | Decision |
|---|---|---|---|---|
| Apple App Store RSS | Free, no key | Current Top Free / Top Paid, Games genre 6014, up to 100 rows for both `us` and `cn`. No date parameter or historical archive. | Keep source URL and timestamp. App metadata and trademarks remain with their owners. | Primary daily collection. |
| AppWinners | Free pages, no account | iOS iPhone category charts for 175 storefronts; Games Top Free / Top Paid up to 100 positions; one daily snapshot around 06:00 UTC. Four archive indexes checked. Each listed Dec 7–12, 2026 (6 of the 7 dates Dec 7–13); Dec 6 absent and Dec 13 not yet listed at audit time. | Terms welcome personal/professional page use, screenshots and quoting individual ranks with a link; prohibit overloading automated requests and reselling data as a bulk dataset. They do not clearly grant permission to mirror full 100-row charts in GameRank. | Link to original archive for verification. Do not bulk-ingest or republish full charts unless operator confirms permission in writing. |
| PastCharts | Free CSV/JSON, no key | App Store archive starts 2026-11-06; current published coverage lists 30 countries including US but not mainland China. Games rows are sparse on some recent dates. | Credit PastCharts. Underlying Apple rankings and app names remain subject to their owners' terms. | Existing US-only historical supplement where rows pass validation. Not a four-chart solution. |
| Appdex | Free static CSV/JSON, no key, attribution required | Daily Top Free / Top Paid snapshots for 20 storefronts, Top 100, retained for about 30 days. US is present; mainland China is not among its 20 storefronts. | Free use including commercial use with visible attribution link to Appdex. | Useful US cross-check; cannot supply China. |
| GameQuant open datasets | Free, CC BY 4.0 | 174 countries, Nov 10–Dec 7, 2026, Top 25 for selected charts including Top Free Games; no Top Paid Games chart in this sample. Separate US dataset covers Top Free and Top Paid only through Nov 17 and Top 25. | CC BY 4.0; cite GameQuant and link to gamequant.io. | Licensed partial cross-check only; not a complete Top 100 / four-chart solution. |
| ASO.dev / AppTweak / other ASO APIs | API key / credits or paid plans | Some provide daily historical charts, but no verified unlimited free tier for all four requested series. | Usage depends on credits, plan and API terms. | Excluded under the zero-budget constraint. |

## AppWinners archive links

- US Top Free: https://appwinners.eu/charts/ios/us/free/games/archive
- US Top Paid: https://appwinners.eu/charts/ios/us/paid/games/archive
- China Top Free: https://appwinners.eu/charts/ios/cn/free/games/archive
- China Top Paid: https://appwinners.eu/charts/ios/cn/paid/games/archive

The AppWinners archive exposes real daily dates and up to 100 chart positions. Its current terms do not clearly authorize bulk republication. GameRank therefore links to the original pages rather than copying those 100-row datasets.

## Seven-day coverage interpretation

For audit date 2026-12-13, the seven calendar dates are Dec 7–13 inclusive.

- AppWinners displayed Dec 7, 8, 9, 10, 11 and 12 for all four chart archives (6 of 7 dates); Dec 6 was absent and Dec 13 had not yet appeared in the archive.
- GameRank's own Apple RSS snapshot for Dec 13 is a separate observation and applies only to that exact date.
- Combining AppWinners' six archived dates (Dec 7–12) with GameRank's own Apple RSS snapshot on Dec 13 gives source-level observations for all seven calendar dates, for each of the four charts.
- This is not yet a seven-day series inside GameRank: its own stored data remains 2/7 for each chart. The six AppWinners snapshots are not mirrored into GameRank because bulk-reuse permission is not confirmed.
- Dec 6 is outside the requested Dec 7–13 window. GameQuant's open dataset ends Dec 7 and only includes Top Free Games at Top 25, so it does not add useful coverage to the current seven-day window.

## Implementation decision

1. Keep Apple RSS collection running daily for all four charts.
2. Keep PastCharts imports limited to validated US rows and preserve provenance.
3. Add direct links from GameRank to the four AppWinners archive indexes for manual source verification.
4. Do not copy AppWinners' full charts into GameRank until written bulk-reuse permission is obtained.
5. Re-audit source coverage and terms before enabling another importer.
