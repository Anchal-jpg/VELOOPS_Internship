# Power BI project

## Open and refresh

Open [`VELOP_Complete_Analytics.pbip`](VELOP_Complete_Analytics.pbip) in Power BI Desktop. The report uses the enhanced PBIR format and a TMDL semantic model; the previous legacy report container that caused the canvas-deserialization error has been removed.

The semantic model reads the eight privacy-minimized fact and user CSVs through the repository's public GitHub raw URLs. It generates `dim_dates` in Power Query using the date range in the demo calendar CSV, so the report does not depend on a separate remote date CSV. A fresh clone needs an internet connection and a **Home > Refresh** before its visuals have data. If Power BI asks for a source credential, use Anonymous access for `raw.githubusercontent.com`; the demo files are public. No local workstation paths or production credentials are used.

The report contains seven pages: Executive Overview, User Analytics, Engagement Analytics, Earning & Reward Analytics, Wallet Analytics, Withdrawal Analytics, and Referral Analytics. It includes 56 visuals, DAX measures, user/date relationships, and page-level slicers. Every page labels its contents as simulated data, not live VELOOP performance.

## Rebuild and validate

After changing the checked-in demo CSV schemas, regenerate the semantic model from the repository root:

```powershell
python src/build_powerbi_demo_model.py
python src/validate_powerbi_project.py powerbi
```

The model builder verifies that each CSV header matches the allowlisted model schema and derives the generated calendar's start and end dates from `dashboard_data/dim_dates.csv` before writing TMDL. The validator checks PBIP/PBIR structure, page and visual bindings, model relationships, source URLs, and CSV schemas. These static checks do not replace refreshing and inspecting the report in Power BI Desktop.

To regenerate the minimized demo CSVs from local processed source tables, run `python src/export_dashboard_demo_data.py`. The processed input tables and source workbooks are not included in the public repository.

## Data authenticity and other deliverables

The workbooks and dashboard inputs are simulated assignment data. Wallet credits, withdrawal requests, and referral records are modeled examples; they are not production transactions, real payouts, refunds, or verified channel attribution. A production VELOOP connection requires an authorized data source and approved access, neither of which has been supplied.

The Desktop refresh was verified on 2026-12-02: `dim_dates` loaded 365 rows across 11 columns, and the Earning & Reward page displayed populated task metrics. Manually inspect the other six pages before treating the full report as visually validated. The seven files in `../screenshots/` are older captures and do not document the current PBIR report; replace them after the full review. The `.pbit` file is a legacy template; use the PBIP project above for the current model and report.
