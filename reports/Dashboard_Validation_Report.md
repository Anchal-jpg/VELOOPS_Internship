# Dashboard validation and data evidence

## Status

This report distinguishes validation that can be reproduced from this repository from Power BI Desktop checks that remain outstanding. The Streamlit dashboard reads local processed CSV files and labels simulated or modeled metrics. It does not connect to VELOOP production systems.

## Reproduce the checks

From the repository root:

```powershell
python -m pytest -q
python src/build_powerbi_demo_model.py
python src/validate_powerbi_project.py powerbi
```

The test command checks source file schemas, clean-source assertions, expected defects in the injected messy audit data, business invariants, a referral-generation regression, and generation of a self-contained Power BI date dimension. The model builder verifies the demo CSV schemas and regenerates the TMDL model. The project validator checks the PBIP/PBIR structure, pages, visuals, model relationships, portable sources, and date range. None of these commands validates production records.

Recorded execution in the current workspace (2026-12-02):

```text
36 passed in 32.63s
Power BI project validator: 10 checks passed, 0 failures
```

The dashboard's **Overview → Dashboard data checks and evidence** section separately checks unique identifiers and selected user-key relationships. Those six checks do not replace pytest or a full data-quality audit.

## Provenance and dashboard interpretation

| Dashboard area | Evidence available | Limitation |
|---|---|---|
| Executive / Users | Supplied user profile snapshot; simulated task/session behaviour | Not a live user base or production activity feed |
| Engagement | Simulated sessions, daily activity and feature events | Event counts are not necessarily unique users or verified outcomes |
| Earnings | Simulated task records | Reward status is task metadata, not settled financial value |
| Wallet | User XP snapshot and derived credit-only modeled ledger | No production debits, refunds, exchange transactions or reconciled balance history |
| Withdrawals | Generated benchmark request rows | Not real payout requests; no gateway failure events, lifecycle history or refunds |
| Referrals | Modeled referral edges with assigned channels | No observed click denominator, verified channel attribution or channel ROI |

Consequently, a passing test result is evidence only for the assertions that ran against the included test-pack files. It does not establish 100% data quality, representativeness, live system reliability or production readiness.

## Power BI status

The current deliverable is `powerbi/VELOP_Complete_Analytics.pbip`, using PBIR and a TMDL semantic model. The seven-page report opened in Power BI Desktop after the legacy canvas-deserialization issue was repaired. A refresh investigation found that the model's `dim_dates.csv` GitHub URL returned HTTP 404, while the other eight public CSV URLs returned HTTP 200 and their headers matched the model schema. The model now generates its calendar table in Power Query from the local demo calendar's date range instead of requesting the missing remote file.

The earlier Desktop refresh showed 365 errors in `dim_dates`, caused by passing a datetime value to `Date.ToText`. The model builder now converts `calendar_date` with `Date.From` before formatting, and the regenerated TMDL passes the focused regression test and structural project validation. On 2026-12-02, a Desktop refresh of the repaired PBIP loaded `dim_dates` with 365 rows and 11 columns; the Earning & Reward page displayed populated task metrics.

The refresh and one page's populated visuals are verified. The remaining six pages still need a manual visual review, and the existing screenshots are older captures that should be replaced only after that review. If prompted for credentials on a fresh machine, choose Anonymous for `raw.githubusercontent.com`.

The Streamlit dashboard provides a reproducible local interactive view of the processed tables. It is not a substitute for approving a production data connection or validating the Power BI model.

## Production validation required

Before using any business KPI operationally, an authorized VELOOP data owner must approve a production source and definitions. Validate source-to-dashboard reconciliation, timestamps/timezones, currency and reward units, user/session relationships, withdrawal status transitions, refund accounting, referral attribution, row-level permissions and refresh monitoring in a non-production environment.
