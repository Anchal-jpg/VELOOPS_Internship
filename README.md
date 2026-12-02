# VELOOP Rewards Product Analytics

## What this repository contains

This is an analytics prototype built from the simulated/test-pack workbooks supplied for the VELOOP Rewards assignment. It is **not connected to VELOOP production systems** and its figures are not actual company performance. Use it to review definitions, test reporting flows and identify the events and data contracts needed for production analytics.

**Live dashboard:** [Open the VELOOP Rewards Streamlit dashboard](https://bllya6mdmvhxd4vys6wfea.streamlit.app/)

The dashboard uses privacy-minimized simulated demo data; it is not connected to VELOOP production systems.

The project includes:

- A seven-section local **Streamlit** dashboard in [`app.py`](app.py) (Overview, Users, Engagement, Earnings, Wallet, Withdrawals, Referrals), separate from the Power BI report.
- Source inspection, data-quality rules and reproducible processed-table generation in [`src/`](src/).
- Automated tests in [`tests/`](tests/).
- Proposed event, KPI, data-model and operating specifications in [`documentation/`](documentation/).
- A Power BI project and seven existing Power BI captures in [`powerbi/`](powerbi/) and [`screenshots/`](screenshots/).

## Data provenance and limits

| Data | Classification | What it can support |
|---|---|---|
| `data/raw/VELoop_Rewards_Data_01.xlsx` | Supplied assignment data; simulated/test-pack profile data | User/account profile examples and XP snapshot analysis |
| `data/raw/VELOOP_Simulated_User_Behavior_1000.xlsx` | Explicitly simulated behaviour | Session, feature-event, task and milestone demonstration metrics |
| `data/processed/fct_wallet_ledger.csv` | Derived model: fixed task/milestone credit assumptions | Dashboard layout and ledger schema demonstration only; not a production ledger |
| `data/processed/fct_withdrawals.csv` | Randomly generated modeled benchmark rows | Status, method and latency visual prototypes only; not real requests or payouts |
| `data/processed/fct_referrals.csv` | Modeled referral edges and randomly assigned channels | Schema and activation-proxy demonstration only; not verified attribution or channel ROI |

The supplied source files do not contain a transactional wallet ledger, withdrawal history, payout gateway callbacks, refunds, or a relational referral graph. The generated wallet rows contain credits only. The withdrawal model has Completed/Rejected/Pending statuses but no explicit gateway failure, refund or status-history events. The referral channel is assigned during modeling; it must not be used to claim which channel performs best.

The user table includes personal fields. The dashboard displays aggregate measures and does not intentionally expose user names or email addresses. Do not publish raw records or upload these files to a public service.

The public dashboard uses the separate `dashboard_data/` export, not the source or full processed tables. It contains only fields required by the visuals, replaces user and record keys with synthetic IDs, and excludes names, email addresses, city, and other unused profile fields. These are still simulated assignment metrics, not VELOOP production data.

## Manager review status

| Review area | Current evidence | Status / remaining work |
|---|---|---|
| Data authenticity | The UI and report identify the assignment data as simulated or modeled; the app has no production connection. | **Documented.** Do not present these metrics as actual VELOOP performance. |
| Power BI report | The PBIP contains seven pages, 56 visuals, a TMDL model, measures, relationships and slicers. Desktop refresh loaded the 365-row date table; populated metrics were checked on the Earning & Reward page. | **Partially verified.** Manually inspect the other six pages and capture fresh screenshots of all seven pages. |
| Data validation | `python -m pytest tests/ -v` and `python src/validate_powerbi_project.py powerbi` are reproducible checks. | **36 tests passed; 10 Power BI structural checks passed.** These verify the listed assertions and project structure, not production data quality, DAX correctness or visual behavior. |
| Business insights | The dashboards show demo activity, task outcomes, user snapshots, wallet estimates, withdrawal scenarios and referral proxies. | **Prototype only.** Interpretations and decisions must be revalidated against live data before operational use. |
| Wallet and withdrawals | Wallet rows are modeled credits; withdrawal rows are generated scenarios. | **Production evidence missing:** transaction ledger, gateway lifecycle/failure events, refunds and reconciliation. |
| User and engagement | The app reports activity snapshots and a last-login inactivity proxy. | **Partial:** this is not cohort-based retention or verified live inactive-user analysis. |
| Referrals | The app shows modeled referrals and activation proxies by assigned channel. | **Production evidence missing:** click-to-activation attribution and verified channel value; do not rank channels from this model. |
| Technical handoff | Local setup, repository link and Power BI project instructions are included below. | **Documented.** Production access, definitions and security approval must come from VELOOP's data owner. |
| Timeline | The README records a 25-day original execution scope; the manager's review also refers to a 12-day task structure. | **Disclosed:** these scopes differ and should be reconciled with the manager during final evaluation; duration alone does not prove production integration or validation. |

## Run locally

Use Python 3.10 or later. From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The app reads the curated CSVs from `dashboard_data/`. To rebuild those files from the local processed tables, first run:

```powershell
python src/prepare_powerbi_data.py
python src/export_dashboard_demo_data.py
```

Use the sidebar to filter account status, state, acquisition source and activity date. Date filters apply to activity/fact tables; user profile snapshot metrics are not recalculated for the selected activity dates. The source workbooks and full processed tables are local inputs and are not required to run a clean clone because the sanitized demo tables are included.

## Live dashboard hosting

The live app is hosted on [Streamlit Community Cloud](https://share.streamlit.io/) from the public [VELOOPS_Internship repository](https://github.com/Anchal-jpg/VELOOPS_Internship), branch `main`, with `app.py` as the entrypoint. Community Cloud redeploys when changes are pushed to the connected branch. The checked-in `dashboard_data/` files are minimized simulated demo data with synthetic keys; never add source workbooks or full processed tables to a public commit.

## Data validation evidence

Run the automated suite from the repository root:

```powershell
python -m pytest tests/ -v
python src/build_powerbi_demo_model.py
python src/validate_powerbi_project.py powerbi
```

Verified in this workspace on 2026-12-03 with Python 3.13.5 and pytest 9.1.1: **36 passed in 25.71s**. The suite includes positive checks on clean source data, expected detection of injected defects in the messy audit sheet, relational checks, referral-model regression checks, and the privacy-minimized dashboard export. Passing tests mean the tested assertions passed for these files; they do not prove that all data are 100% accurate or production-ready.

The app also shows six lightweight data-contract checks under **Overview → Dashboard data checks and evidence**. Those checks are distinct from pytest.

## Dashboard evidence

**Current-report screenshot evidence is not complete.** The files below are older Power BI captures; they are retained for historical reference only and do not demonstrate the repaired PBIP report. Capture fresh screenshots from Power BI Desktop after manually checking all seven current pages. The live link above opens the separate Streamlit demo, not the Power BI report.

| Historical page | Older capture (not current-report evidence) |
|---|---|
| Executive Overview | [Executive.png](screenshots/Executive.png) |
| User Analytics | [UserAnalytics.png](screenshots/UserAnalytics.png) |
| Engagement Analytics | [EngagementAnalytics.png](screenshots/EngagementAnalytics.png) |
| Earning & Reward Analytics | [EarningandReward.png](screenshots/EarningandReward.png) |
| Wallet Analytics | [Wallet.png](screenshots/Wallet.png) |
| Withdrawal Analytics | [Withdrawal.png](screenshots/Withdrawal.png) |
| Referral Analytics | [Referral.png](screenshots/Referral.png) |

## Connecting actual VELOOP data

No live database/API credentials, production schema or access authorization were supplied, so this repository cannot connect to real VELOOP data on its own. For an operational deployment, VELOOP's data owner and engineering team must provide an approved read-only source or governed warehouse view, stable entity keys, event definitions, timezone/currency conventions, refresh expectations, access controls and a non-production validation environment. Replace the local CSV loading layer only after those contracts are confirmed. Keep credentials outside the repository in an approved secret manager.

Before production sign-off, reconcile live wallet balances to immutable debit/credit ledger entries, load withdrawal lifecycle and refund events, and capture referral click-to-qualified-activation events with trusted channel attribution. Until then, financial and referral panels remain labeled modeled examples.

## Power BI project and screenshots

The current PBIP in [`powerbi/`](powerbi/) uses the enhanced PBIR report format and a TMDL semantic model with seven pages, 56 visuals, DAX measures, relationships, and page-level slicers. It reads only the minimized simulated CSVs in `dashboard_data/` from public GitHub raw URLs, so a fresh clone needs internet access and a Power BI Desktop refresh before showing data. It contains no local workstation paths or production credentials. All pages explicitly identify their metrics as simulated, not live VELOOP performance.

The PBIP has been opened in Power BI Desktop without the prior canvas-deserialization failure. A Desktop refresh was verified on 2026-12-02: `dim_dates` loaded 365 rows across 11 columns, and the Earning & Reward page showed populated task metrics. The other six pages still need a manual visual review; pytest and static PBIR checks do not prove all DAX or visuals. See [`powerbi/README_PowerBI.md`](powerbi/README_PowerBI.md) for setup and validation steps. The existing screenshots are from an older report, and the `.pbit` is a legacy template; use the PBIP for the current project.

## Timeline and assignment scope

The project records its original execution scope as 25 days. The manager's review also refers to a 12-day task structure. These descriptions differ; confirm how the 25-day scope maps to the reviewed task structure during the final evaluation rather than treating the duration as evidence of completed production integrations.
## Repository links

Canonical repository: [github.com/Anchal-jpg/VELOOPS_Internship](https://github.com/Anchal-jpg/VELOOPS_Internship).