# VELOOP Rewards Product Analytics

## What this repository contains

This is an analytics prototype built from the simulated/test-pack workbooks supplied for the VELOOP Rewards assignment. It is **not connected to VELOOP production systems** and its figures are not actual company performance. Use it to review definitions, test reporting flows and identify the events and data contracts needed for production analytics.

The project includes:

- An interactive seven-section local dashboard in [`app.py`](app.py) (Overview, Users, Engagement, Earnings, Wallet, Withdrawals, Referrals).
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

## Deploy a public manager link

The GitHub repository is public, so the Community Cloud app and its checked-in demo data are publicly viewable. The included `dashboard_data/` files are minimized simulated demo data with synthetic keys; do not add source workbooks or full processed tables to a public commit.

1. Push the dashboard code and `dashboard_data/` files to the `main` branch of [VELOOPS_Internship](https://github.com/Anchal-jpg/VELOOPS_Internship).
2. Sign in at [Streamlit Community Cloud](https://share.streamlit.io/) with the GitHub account that has admin access to the repository.
3. Choose **Create app**, then select repository `Anchal-jpg/VELOOPS_Internship`, branch `main`, and entrypoint `app.py`.
4. Deploy. When the build completes, copy the generated `*.streamlit.app` URL and send it to your manager.

Community Cloud redeploys when the connected branch changes. The live app will show simulated analytics only; it is not connected to VELOOP systems.

## Data validation evidence

Run the automated suite from the repository root:

```powershell
python -m pytest tests/ -v
```

Verified in this workspace on 2026-12-02 with Python 3.13.5 and pytest 9.1.1: **35 passed in 29.70s**. The suite includes positive checks on clean source data, expected detection of injected defects in the messy audit sheet, relational checks, referral-model regression checks, and the privacy-minimized dashboard export. Passing tests mean the tested assertions passed for these files; they do not prove that all data are 100% accurate or production-ready.

The app also shows six lightweight data-contract checks under **Overview → Dashboard data checks and evidence**. Those checks are distinct from pytest.

## Dashboard evidence

These are the existing Power BI Desktop captures. They document the prior Power BI report, not the new local Streamlit interface; recapture them from the final report before presenting screenshots as evidence of its current state.

| Page | Screenshot |
|---|---|
| Executive Overview | ![Executive Overview](screenshots/Executive.png) |
| User Analytics | ![User Analytics](screenshots/UserAnalytics.png) |
| Engagement Analytics | ![Engagement Analytics](screenshots/EngagementAnalytics.png) |
| Earning & Reward Analytics | ![Earning and Reward Analytics](screenshots/EarningandReward.png) |
| Wallet Analytics | ![Wallet Analytics](screenshots/Wallet.png) |
| Withdrawal Analytics | ![Withdrawal Analytics](screenshots/Withdrawal.png) |
| Referral Analytics | ![Referral Analytics](screenshots/Referral.png) |

## Connecting actual VELOOP data

No live database/API credentials, production schema or access authorization were supplied, so this repository cannot connect to real VELOOP data on its own. For an operational deployment, VELOOP's data owner and engineering team must provide an approved read-only source or governed warehouse view, stable entity keys, event definitions, timezone/currency conventions, refresh expectations, access controls and a non-production validation environment. Replace the local CSV loading layer only after those contracts are confirmed. Keep credentials outside the repository in an approved secret manager.

Before production sign-off, reconcile live wallet balances to immutable debit/credit ledger entries, load withdrawal lifecycle and refund events, and capture referral click-to-qualified-activation events with trusted channel attribution. Until then, financial and referral panels remain labeled modeled examples.

## Power BI project and screenshots

The PBIP and PBIT files are included for inspection in [`powerbi/`](powerbi/). The PBIP currently contains local absolute CSV source paths, so it is **not portable as checked in**. Open it in Power BI Desktop only after reviewing/updating the Power Query source paths for the current machine and validating the model refresh, relationships, measures and all seven pages. A successful pytest run does not validate Power BI visuals or DAX.

## Timeline and assignment scope

The original assignment is organized as a 12-day task structure. The repository's 25-day wording refers to an extended work plan across the same deliverable areas, not evidence that the original brief required 25 separate task days or that every operational integration was completed. Days 13–25 should be treated as extension/documentation and prototype work unless contemporaneous records establish otherwise. The supplied data gaps and the local-only dashboard remain outstanding dependencies for production readiness.

## Repository links

Canonical repository: [github.com/Anchal-jpg/VELOOPS_Internship](https://github.com/Anchal-jpg/VELOOPS_Internship). Use this HTTPS repository URL when sharing the project; local drive paths and `file:///` links are not shareable.
