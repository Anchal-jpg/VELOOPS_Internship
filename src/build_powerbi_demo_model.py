"""Build the portable Power BI semantic model for the public demo CSVs."""

from __future__ import annotations

import csv
import json
from datetime import date
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5


ROOT = Path(__file__).resolve().parents[1]
DEMO_DIR = ROOT / "dashboard_data"
MODEL_DIR = ROOT / "powerbi" / "VELOP_Complete_Analytics.Dataset" / "definition"
RAW_URL_ROOT = (
    "https://raw.githubusercontent.com/Anchal-jpg/VELOOPS_Internship/main/"
    "dashboard_data"
)

TABLES = {
    "dim_dates": [
        ("date_key", "int64", "Int64.Type", True),
        ("calendar_date", "dateTime", "type datetime", False),
        ("year", "int64", "Int64.Type", False),
        ("quarter", "string", "type text", False),
        ("month_num", "int64", "Int64.Type", False),
        ("month_name", "string", "type text", False),
        ("month_year", "string", "type text", False),
        ("day_of_month", "int64", "Int64.Type", False),
        ("day_of_week", "string", "type text", False),
        ("day_of_week_num", "int64", "Int64.Type", False),
        ("is_weekend", "boolean", "type logical", False),
    ],
    "dim_users": [
        ("user_id", "string", "type text", True),
        ("state", "string", "type text", False),
        ("registration_datetime", "dateTime", "type datetime", False),
        ("acquisition_source", "string", "type text", False),
        ("account_status", "string", "type text", False),
        ("last_login_datetime", "dateTime", "type datetime", False),
        ("xp_balance", "int64", "Int64.Type", False),
        ("is_active_7d", "string", "type text", False),
        ("is_active_30d", "string", "type text", False),
    ],
    "fct_daily_activity": [
        ("user_id", "string", "type text", False),
        ("activity_date", "dateTime", "type datetime", False),
    ],
    "fct_feature_events": [
        ("user_id", "string", "type text", False),
        ("event_datetime", "dateTime", "type datetime", False),
        ("feature_name", "string", "type text", False),
    ],
    "fct_referrals": [
        ("referral_id", "string", "type text", True),
        ("invitee_id", "string", "type text", False),
        ("share_channel", "string", "type text", False),
        ("referral_date", "dateTime", "type datetime", False),
        ("status", "string", "type text", False),
    ],
    "fct_sessions": [
        ("session_id", "string", "type text", True),
        ("user_id", "string", "type text", False),
        ("session_start", "dateTime", "type datetime", False),
        ("session_duration_seconds", "int64", "Int64.Type", False),
    ],
    "fct_tasks": [
        ("activity_id", "string", "type text", True),
        ("user_id", "string", "type text", False),
        ("task_category", "string", "type text", False),
        ("task_status", "string", "type text", False),
        ("failure_reason", "string", "type text", False),
        ("task_date", "dateTime", "type datetime", False),
    ],
    "fct_wallet_ledger": [
        ("transaction_id", "string", "type text", True),
        ("user_id", "string", "type text", False),
        ("transaction_type", "string", "type text", False),
        ("points_amount", "int64", "Int64.Type", False),
        ("direction", "string", "type text", False),
        ("status", "string", "type text", False),
        ("transaction_date", "dateTime", "type datetime", False),
    ],
    "fct_withdrawals": [
        ("withdrawal_id", "string", "type text", True),
        ("user_id", "string", "type text", False),
        ("cash_equivalent_inr", "double", "type number", False),
        ("payout_method", "string", "type text", False),
        ("status", "string", "type text", False),
        ("withdrawal_date", "dateTime", "type datetime", False),
        ("turnaround_time_hours", "double", "type number", False),
        ("rejection_reason", "string", "type text", False),
        ("points_redeemed", "int64", "Int64.Type", False),
    ],
}

MEASURES = {
    "dim_users": [
        ("Total Registered Users", "DISTINCTCOUNT(dim_users[user_id])", None),
        (
            "Active Users 7D",
            'CALCULATE([Total Registered Users], dim_users[is_active_7d] = "Yes")',
            None,
        ),
        (
            "Active Users 30D",
            'CALCULATE([Total Registered Users], dim_users[is_active_30d] = "Yes")',
            None,
        ),
        (
            "Suspended Accounts",
            'CALCULATE([Total Registered Users], dim_users[account_status] = "Suspended")',
            None,
        ),
        ("Average XP Balance", "AVERAGE(dim_users[xp_balance])", None),
        ("Circulating XP", "SUM(dim_users[xp_balance])", None),
        (
            "Referred Signups",
            "DISTINCTCOUNT(fct_referrals[invitee_id])",
            None,
        ),
    ],
    "fct_sessions": [
        ("Total Recorded Sessions", "COUNTROWS(fct_sessions)", None),
        (
            "Average Session Duration Seconds",
            "AVERAGE(fct_sessions[session_duration_seconds])",
            None,
        ),
        (
            "Average Session Duration Minutes",
            "DIVIDE([Average Session Duration Seconds], 60)",
            None,
        ),
        ("Distinct Session Users", "DISTINCTCOUNT(fct_sessions[user_id])", None),
    ],
    "fct_tasks": [
        ("Total Task Attempts", "COUNTROWS(fct_tasks)", None),
        (
            "Completed Tasks",
            'CALCULATE(COUNTROWS(fct_tasks), fct_tasks[task_status] = "Completed")',
            None,
        ),
        (
            "Failed Tasks",
            'CALCULATE(COUNTROWS(fct_tasks), fct_tasks[task_status] = "Failed")',
            None,
        ),
        (
            "Abandoned Tasks",
            'CALCULATE(COUNTROWS(fct_tasks), fct_tasks[task_status] = "Abandoned")',
            None,
        ),
        (
            "Task Completion Rate",
            "DIVIDE([Completed Tasks], [Total Task Attempts])",
            "0.0%",
        ),
    ],
    "fct_feature_events": [
        ("Total Feature Events", "COUNTROWS(fct_feature_events)", None),
    ],
    "fct_wallet_ledger": [
        ("Ledger Transaction Count", "COUNTROWS(fct_wallet_ledger)", None),
        (
            "Gross Credited Points",
            'CALCULATE(SUM(fct_wallet_ledger[points_amount]), fct_wallet_ledger[direction] = "CREDIT")',
            None,
        ),
        ("Distinct Wallet Users", "DISTINCTCOUNT(fct_wallet_ledger[user_id])", None),
    ],
    "fct_withdrawals": [
        ("Total Withdrawal Requests", "COUNTROWS(fct_withdrawals)", None),
        (
            "Completed Withdrawals",
            'CALCULATE(COUNTROWS(fct_withdrawals), fct_withdrawals[status] = "Completed")',
            None,
        ),
        (
            "Rejected Withdrawals",
            'CALCULATE(COUNTROWS(fct_withdrawals), fct_withdrawals[status] = "Rejected")',
            None,
        ),
        (
            "Withdrawal Fulfillment Rate",
            "DIVIDE([Completed Withdrawals], [Total Withdrawal Requests])",
            "0.0%",
        ),
        (
            "Average Turnaround Hours",
            "AVERAGE(fct_withdrawals[turnaround_time_hours])",
            None,
        ),
        ("Total Redeemed Points", "SUM(fct_withdrawals[points_redeemed])", None),
    ],
    "fct_referrals": [
        ("Referral Records", "COUNTROWS(fct_referrals)", None),
        (
            "Activated Referral Records",
            'CALCULATE(COUNTROWS(fct_referrals), fct_referrals[status] = "Activated")',
            None,
        ),
        (
            "Activated Referral Rate",
            "DIVIDE([Activated Referral Records], [Referral Records])",
            "0.0%",
        ),
    ],
}


def _tag(name: str) -> str:
    return str(uuid5(NAMESPACE_URL, f"veloops-powerbi:{name}"))


def _measure_block(table: str, name: str, expression: str, fmt: str | None) -> list[str]:
    lines = [f"\tmeasure '{name}' = {expression}"]
    if fmt:
        lines.append(f"\t\tformatString: {fmt}")
    lines.append(f"\t\tlineageTag: {_tag(f'{table}.{name}')}")
    return lines


def _date_dimension_range() -> tuple[date, date]:
    path = DEMO_DIR / "dim_dates.csv"
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or "calendar_date" not in reader.fieldnames:
            raise ValueError(f"{path.name} must contain a calendar_date column.")
        dates = []
        for row_number, row in enumerate(reader, start=2):
            value = (row.get("calendar_date") or "").strip()
            if not value:
                continue
            try:
                dates.append(date.fromisoformat(value[:10]))
            except ValueError as exc:
                raise ValueError(
                    f"{path.name} has an invalid calendar_date on row {row_number}."
                ) from exc
    if not dates:
        raise ValueError(f"{path.name} must contain at least one calendar_date.")
    return min(dates), max(dates)


def _calendar_partition(start_date: date, end_date: date) -> list[str]:
    return [
        "\tpartition dim_dates-Partition = m",
        "\t\tmode: import",
        "\t\tsource =",
        "\t\t\t\tlet",
        f"\t\t\t\t    StartDate = #date({start_date.year}, {start_date.month}, {start_date.day}),",
        f"\t\t\t\t    EndDate = #date({end_date.year}, {end_date.month}, {end_date.day}),",
        "\t\t\t\t    DateList = List.Dates(StartDate, Duration.Days(EndDate - StartDate) + 1, #duration(1, 0, 0, 0)),",
        '\t\t\t\t    DateTable = Table.FromList(DateList, Splitter.SplitByNothing(), {"calendar_date"}, null, ExtraValues.Error),',
        '\t\t\t\t    TypedCalendarDate = Table.TransformColumnTypes(DateTable, {{"calendar_date", type datetime}}, "en-US"),',
        '\t\t\t\t    AddedDateKey = Table.AddColumn(TypedCalendarDate, "date_key", each Date.Year([calendar_date]) * 10000 + Date.Month([calendar_date]) * 100 + Date.Day([calendar_date]), Int64.Type),',
        '\t\t\t\t    AddedYear = Table.AddColumn(AddedDateKey, "year", each Date.Year([calendar_date]), Int64.Type),',
        '\t\t\t\t    AddedQuarter = Table.AddColumn(AddedYear, "quarter", each "Q" & Text.From(Date.QuarterOfYear([calendar_date])), type text),',
        '\t\t\t\t    AddedMonthNumber = Table.AddColumn(AddedQuarter, "month_num", each Date.Month([calendar_date]), Int64.Type),',
        '\t\t\t\t    AddedMonthName = Table.AddColumn(AddedMonthNumber, "month_name", each Date.MonthName([calendar_date], "en-US"), type text),',
        '\t\t\t\t    AddedMonthYear = Table.AddColumn(AddedMonthName, "month_year", each Date.ToText(Date.From([calendar_date]), "MMM yyyy", "en-US"), type text),',
        '\t\t\t\t    AddedDayOfMonth = Table.AddColumn(AddedMonthYear, "day_of_month", each Date.Day([calendar_date]), Int64.Type),',
        '\t\t\t\t    AddedDayOfWeek = Table.AddColumn(AddedDayOfMonth, "day_of_week", each Date.DayOfWeekName([calendar_date], "en-US"), type text),',
        '\t\t\t\t    AddedDayOfWeekNumber = Table.AddColumn(AddedDayOfWeek, "day_of_week_num", each Date.DayOfWeek([calendar_date], Day.Monday) + 1, Int64.Type),',
        '\t\t\t\t    AddedWeekend = Table.AddColumn(AddedDayOfWeekNumber, "is_weekend", each [day_of_week_num] >= 6, type logical),',
        '\t\t\t\t    ReorderedColumns = Table.ReorderColumns(AddedWeekend, {"date_key", "calendar_date", "year", "quarter", "month_num", "month_name", "month_year", "day_of_month", "day_of_week", "day_of_week_num", "is_weekend"})',
        "\t\t\t\tin",
        "\t\t\t\t    ReorderedColumns",
        "",
    ]


def _table_text(
    table: str,
    columns: list[tuple],
    measures: list[tuple],
    calendar_range: tuple[date, date] | None = None,
) -> str:
    lines = [f"table {table}", f"\tlineageTag: {_tag(table)}", ""]
    for name, expression, fmt in measures:
        lines.extend(_measure_block(table, name, expression, fmt))
        lines.append("")

    for name, data_type, m_type, is_key in columns:
        lines.extend(
            [
                f"\tcolumn {name}",
                f"\t\tdataType: {data_type}",
                *([ "\t\tisKey"] if is_key else []),
                f"\t\tlineageTag: {_tag(f'{table}.{name}')}",
                f"\t\tsummarizeBy: {'sum' if data_type in ('int64', 'double') and name not in ('year', 'month_num', 'day_of_month', 'day_of_week_num') else 'none'}",
                f"\t\tsourceColumn: {name}",
                "",
                "\t\tannotation SummarizationSetBy = Automatic",
                "",
            ]
        )

    if table == "dim_dates":
        if calendar_range is None:
            raise ValueError("A date range is required to build dim_dates.")
        lines.extend(_calendar_partition(*calendar_range))
    else:
        filename = f"{table}.csv"
        url = f"{RAW_URL_ROOT}/{filename}"
        type_pairs = ", ".join(
            f'{{"{name}", {m_type}}}' for name, _, m_type, _ in columns
        )
        lines.extend(
            [
                f"\tpartition {table}-Partition = m",
                "\t\tmode: import",
                "\t\tsource =",
                "\t\t\t\tlet",
                f'\t\t\t\t    Source = Csv.Document(Web.Contents("{url}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
                "\t\t\t\t    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
                f'\t\t\t\t    TypedColumns = Table.TransformColumnTypes(PromotedHeaders, {{{type_pairs}}}, "en-US")',
                "\t\t\t\tin",
                "\t\t\t\t    TypedColumns",
                "",
            ]
        )
    return "\n".join(lines)


def _relationships_text() -> str:
    relationships = []
    user_facts = [
        ("fct_sessions", "user_id"),
        ("fct_tasks", "user_id"),
        ("fct_daily_activity", "user_id"),
        ("fct_feature_events", "user_id"),
        ("fct_wallet_ledger", "user_id"),
        ("fct_withdrawals", "user_id"),
        ("fct_referrals", "invitee_id"),
    ]
    for table, column in user_facts:
        name = "rel_users_" + table.removeprefix("fct_")
        relationships.append(
            f"relationship {name}\n"
            f"\tfromColumn: {table}.{column}\n"
            "\ttoColumn: dim_users.user_id"
        )

    date_facts = [
        ("fct_sessions", "session_start"),
        ("fct_tasks", "task_date"),
        ("fct_daily_activity", "activity_date"),
        ("fct_feature_events", "event_datetime"),
        ("fct_wallet_ledger", "transaction_date"),
        ("fct_withdrawals", "withdrawal_date"),
        ("fct_referrals", "referral_date"),
    ]
    for table, column in date_facts:
        name = "rel_dates_" + table.removeprefix("fct_")
        relationships.append(
            f"relationship {name}\n"
            "\tjoinOnDateBehavior: datePartOnly\n"
            f"\tfromColumn: {table}.{column}\n"
            "\ttoColumn: dim_dates.calendar_date"
        )
    return "\n\n".join(relationships) + "\n"


def build() -> None:
    for table, columns in TABLES.items():
        path = DEMO_DIR / f"{table}.csv"
        if not path.is_file():
            raise FileNotFoundError(f"Missing demo table: {path}")
        with path.open(encoding="utf-8-sig", newline="") as file:
            actual_columns = next(csv.reader(file), [])
        expected_columns = [column[0] for column in columns]
        if actual_columns != expected_columns:
            raise ValueError(f"{path.name} columns do not match the model schema.")

    calendar_range = _date_dimension_range()
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    model_lines = [
        "model Model",
        "\tculture: en-US",
        "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tdiscourageImplicitMeasures",
        "\tsourceQueryCulture: en-US",
        "\tdataAccessOptions",
        "\t\tlegacyRedirects",
        "\t\treturnErrorValuesAsNull",
        "",
        'annotation PBI_ProTooling = ["DevMode"]',
        "",
        f"annotation PBI_QueryOrder = {json.dumps(list(TABLES), separators=(',', ':'))}",
        "",
        *[f"ref table {table}" for table in TABLES],
        "",
    ]
    (MODEL_DIR / "model.tmdl").write_text("\n".join(model_lines), encoding="utf-8")
    (MODEL_DIR / "relationships.tmdl").write_text(
        _relationships_text(), encoding="utf-8"
    )
    tables_dir = MODEL_DIR / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)
    for table, columns in TABLES.items():
        (tables_dir / f"{table}.tmdl").write_text(
            _table_text(
                table,
                columns,
                MEASURES.get(table, []),
                calendar_range=calendar_range,
            ),
            encoding="utf-8",
        )


if __name__ == "__main__":
    build()
