# Power BI project notes

The repository includes a PBIP project, a PBIT template, a DAX register and prior Power BI screenshots. These files are retained as deliverables, but the project has not been validated in Power BI Desktop during this update.

## Portability and refresh

The current dataset model embeds absolute CSV paths from the original development workstation. The PBIP is therefore machine-specific and will not refresh on another computer without updating its Power Query `File.Contents` paths. After opening the project in Power BI Desktop:

1. Update every source path in the model to the local repository's `data/processed` folder.
2. Refresh and resolve any schema/type issues reported by Power BI.
3. Verify model relationships, DAX measures, date filtering and cross-filter behaviour in Desktop.
4. Capture fresh screenshots of all seven pages after validation.

The screenshot files in `screenshots/` are existing captures of the prior report; they are not proof that the checked-in PBIP currently refreshes or that the new Streamlit prototype matches those pages. The local interactive prototype is started from the repository root with `python -m streamlit run app.py`.

## Data source caveats

The supplied Excel workbooks are simulated/test-pack data. Wallet credits, withdrawals and referral relationships in processed CSVs are modeled derivatives. They are not verified company transactions, real payouts, refunds or referral-channel attribution. Do not describe the dashboard values as VELOOP live performance.

## Available files

- `VELOP_Complete_Analytics.pbip` — Power BI Desktop project.
- `VELOP_Complete_Analytics_Dashboard.pbit` — Power BI template.
- `PowerBI_DAX_Measures.xlsx` — existing measures catalogue; verify against the refreshed model before use.
- `Dashboard_Blueprint.xlsx` — page design reference.
- `../screenshots/` — seven previous Power BI screen captures.
