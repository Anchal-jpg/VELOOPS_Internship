# Dashboard validation and data evidence

## Status

This report distinguishes validation that can be reproduced from this repository from Power BI Desktop checks that remain outstanding. The Streamlit dashboard reads local processed CSV files and labels simulated or modeled metrics. It does not connect to VELOOP production systems.

## Reproduce the checks

From the repository root:

```powershell
python -m pytest tests/ -v
python src/prepare_powerbi_data.py
```

The test command checks source file schemas, clean-source assertions, expected defects in the injected messy audit data, business invariants, and a referral-generation regression. Running the data preparation script rebuilds derived tables; it does not validate production records.

Recorded execution in the current workspace (2026-12-02, Python 3.13.5, pytest 9.1.1):

```text
collected 33 items
33 passed in 24.81s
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

`powerbi/VELOP_Complete_Analytics.Dataset/model.bim` references absolute CSV paths under one Windows workstation location. Refresh portability has not been demonstrated. The existing Power BI screenshots are previous captures; they should be recaptured only after the PBIP is opened, refreshed and checked in Power BI Desktop.

The Streamlit dashboard provides a reproducible local interactive view of the processed tables. It is not a substitute for approving a production data connection or validating the Power BI model.

## Production validation required

Before using any business KPI operationally, an authorized VELOOP data owner must approve a production source and definitions. Validate source-to-dashboard reconciliation, timestamps/timezones, currency and reward units, user/session relationships, withdrawal status transitions, refund accounting, referral attribution, row-level permissions and refresh monitoring in a non-production environment.
