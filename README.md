# Open Earth Observations · 0.5.0 preview

See [release notes](RELEASE_v050.md) and [asset credits](ATTRIBUTIONS.md) for the latest changes. The older release documentation follows.

# Open Earth Observations · 0.3.0 release candidate

An independent public scientific data workspace. The site is not an official GLOBE or NASA service. Do not publish institutional branding or internal program evidence. The included data are public-API-derived aggregated counts; source rights and organizational permission should be reviewed before any external release.

## Start here

**Try the separate `Open_Earth_Observations_v0.3_Offline.html` file** first. No setup: download and open it in Firefox or another modern browser. It includes the validated baseline, all pages, local file import and analysis, charts, exports, and official source links. The offline edition cannot execute the hosted live proxy or fetch a newly published monthly table; import approved CSV/JSON files instead. Browser-local collection storage may be unavailable for file URLs: export manifests as a backup. Source files and transformed rows stay in memory until the tab is closed; export data before leaving. No tracking, upload or account is configured.

For development, install Node.js 22 LTS, open this extracted project folder and run `npm test`, then `npm run dev` (or double-click `run_windows.bat`). Open http://localhost:3000. No package installation or database is required. `npm run build:offline` creates the portable HTML. Do not directly open `public/index.html` as a local file; it uses ES modules and external JSON.

## What's new in v0.3

- All nine v0.2 pages retained, with new Data Designer, Measurement Visualizer, Research Collections and Live Retrieval pages (13 total).
- Explorer handoff to the Designer preserves the selected baseline rows and source filters.
- Data Designer imports local CSV and JSON, including the official API response shape. Supports text, numeric, date and missing-value filters; column selection/reordering; explicit exact deduplication; grouped sum/mean/min/max/row-count/distinct count; pivot; append with matching schemas; left lookup join with unique right key. Transformations create new datasets, preserving original rows and provenance. Import limits: 10 MB per file, 25,000 rows, 300 columns, 24 datasets per session. No Excel/ZIP import or external upload. Do not combine incompatible units or overlapping periods. Imported provenance is user-supplied, not independently verified.
- Measurement Visualizer supports grouped bar, scatter, ISO date line, histogram, latitude/longitude coordinate plot (no basemap), and data table. Explicit axes, units label, missing-value treatment, numeric descriptive statistics, accessible table and CSV/SVG/PNG/recipe exports. Plot caps: 15 groups, 5,000 points; preview tables show a subset. Scientific field selection and correct units remain the researcher's responsibility. No automatic conversion, geocoding, or interpolation.
- Live Retrieval queues up to four protocol queries in sequence and preserves each result separately. Shareable query URLs, query and response manifests, add valid results to Data Designer. Optional live proxy remains off by default. Live responses have not been tested against the real upstream service in this environment.
- Research Collections save query routes, local notes, source provenance and chart recipes; export/import JSON manifests. No raw observation rows are saved in collections. Nonbaseline research needs the original file or retrieved data and manual reapplication of transformations.
- Historical Archives includes five specific deactivated-protocol source pages (Surface Ozone, Seaweed Phenology, Soil Moisture Sensor, Salinity Titration, Mosquito Larvae) alongside the original collection links and a downloadable source directory. Published soil moisture file ranges are listed. Individual download integrity, geographic coverage and file-level completeness are not verified. The GLOBE source directory states historical CSV coverage from 1995 to August 2025. Use local import to analyze downloaded archive files. No independent archive or file-level search engine has been created.
- Data Center provides country/dataset dimension CSVs, aggregate snapshot, baseline manifest, catalog, and optionally reviewed monthly counts. Monthly file checksum/row count is verified when loaded into the Designer. Separate fixed baseline and monthly table; never sum overlapping windows. Full multilingual localization, tiled geographic maps, complete archive inventory and assistive-technology review remain future work.

## Data provenance

The embedded public snapshot represents 20,521,485 API records; 104 identifiable contributor country codes; 54 dataset identifiers; 1,372 positive country–dataset pairs. Measured dates: 2025-12-01 through 2026-11-30. Ten records have unknown country. These are aggregate counts, not distinct participants, sites or events across datasets. Country means contributor affiliation, not necessarily physical measurement location. 54 identifiers are from the earlier API inventory; the snapshot is not a live census or an independent historical archive. No internal surveys, Help Desk records, research inventories, coordination or transition classifications are shipped. Primary sources: https://www.globe.gov/globe-data/globe-api ; https://www.globe.gov/en/globe-data/globe-downloadable-.csv-data ; https://www.globe.gov/do-globe/globe-protocols/deactivated-protocols . Source terms: https://www.globe.gov/about/privacy/terms-of-use .

## Deploy to Vercel

1. Create a private GitHub repository (suggested `open-earth-observations`). Clone using GitHub Desktop, or use Git on the command line. Copy this project's **contents** into the repository root, including `public/`, `api/`, `scripts/`, `tests/`, `.github/`, `package.json` and `vercel.json`. Do not commit secrets or internal data. Use the new release rather than uploading the old v0.2 files alongside it.
2. Review hosting terms and organizational authorization first. Vercel Hobby is intended for personal, noncommercial use; professional organizational use may need Pro or an approved alternative. A private GitHub repo does not imply a private Vercel URL. Configure deployment protection before exposing preview content; no site-level authentication is included in the application.
3. Go to https://vercel.com/new and import the repository. Framework preset **Other**; root repository directory; build command `npm run test`; output directory `public`; Node.js 22.x. The included `vercel.json` sets these deployment settings except the Node version, set in package.json. There are no required environment variables or external database dependencies. Do not enable the live proxy during the first deploy.
4. Verify Overview, Explorer, Designer import, catalog, charts, downloads, share links, mobile layout, dark mode and Data Center in a protected preview. Check that `GET /api/globe` is disabled. Source and browser tests passed locally; Vercel has not been deployed or verified here.
5. Only after review of upstream terms, privacy, rate limits, spend and hosting permission: add `ENABLE_LIVE_API=true` to the selected Vercel environment, redeploy, and test a single protocol for a single day. Compare the returned count and fields against the official link. Run a complete query under the 500-record cap; compare count and date/country filters. Then test the multi-dataset queue. The existing proxy is deliberately limited to one query per request (max 31 days, 500 records, 3 MB upstream body, 12 seconds per upstream request); its process-local rate limiter is **not distributed abuse protection**. Add platform access controls, WAF/rate limits, monitoring, and a spending limit before unrestricted live public access. Do not treat absence, failures or incomplete samples as zero observations. Public measurement records may include identifying fields and precise locations; review privacy and redistribution before enabling measurement retrieval.
6. Once review passes, promote the approved release; future GitHub pushes trigger deployments. Use a branch and preview for changes. No need for paid Power BI or Fabric to run this application.

## Optional monthly refresh and publication (off by default)

The Python collector makes bounded sampled count queries, does not save raw observation rows, and writes versioned `monthly_counts.csv` plus a `refresh_manifest.json` with a checksum, expected/successful queries and errors. This is a selected-scope pilot, not global coverage. Review source count semantics and validate against original source before production.

```sh
python scripts/collect_monthly.py
# Dry run only: prints the exact configured requests.
python scripts/collect_monthly.py --execute
# Run only after approval and with a reviewed refresh-config.json.
```

Default example configuration: USA and THA, sky_conditions, water_temperatures and snowpacks, previous complete month. Up to 48 queries per run. It pauses between calls and stops on authorization/rate-limit/service restrictions. Failed or unattempted counts are blank, not zero. No bulk historical extraction or automatically published refresh.

For scheduled use, after approval set GitHub repository Actions variable `ENABLE_DATA_REFRESH=true`. The included workflow runs weekly or by manual dispatch, publishing **review artifacts only**, not modifying the site. Inspect the workflow artifact and review coverage, error log, counts and scope. Download/extract the review artifact, then:

```sh
python scripts/publish_monthly.py path/to/reviewed/version-directory --approve-reviewed
```

This validates the manifest/hash, date ranges, explicit query results, allowed public fields, country/dataset/date keys and upstream source URLs. The script merges newer rows by the same country/dataset/month key rather than double-counting earlier refreshes. It updates `public/data/monthly-counts.csv` and `public/data/monthly-manifest.json`. Review the Git diff and commit/push only approved public aggregates. Vercel redeploys the static feed. Data Center then displays the reviewed scope, and Designer can load and verify the published file. Import baseline and monthly tables into BI separately, connecting shared country/dataset dimensions. The pipeline is tested with simulated responses only; no new monthly counts are included or scheduled by us.

## QA and limitations

- Automated Node tests: baseline reconciliation, safe CSV output, query limits, simulated upstream errors and country/date/count checks, CSV/JSON parsing, filters, pivot/aggregate, append/join, scientific chart data and statistics.
- Browser checks in Chromium using a portable in-memory document: all 13 routes, handoff of a filtered baseline, grouping, local CSV import/filter, six chart types, PNG export, batch URLs/offline behavior, collection manifest save/export, archive search, dimension exports and mobile navigation. Actual file/network navigation was restricted in this environment. No real upstream API or hosted Vercel browser smoke test was possible. Synthetic test measurements are not in the application data.
- Monthly collector and review publication exercised with simulated counts, checksum/review checks and idempotent merge. No refresh artifact was shipped.
- Standard labels, keyboard controls, focus indication and accessible chart data are included. This is not a complete WCAG/Section 508 audit. Full multilingual localization is not yet included. Full historical archiving and storage of all raw observations require additional source/organizational approval, infrastructure and verification.

This is a release candidate: complete the deployment smoke test and approvals before presenting it as a public production service.
