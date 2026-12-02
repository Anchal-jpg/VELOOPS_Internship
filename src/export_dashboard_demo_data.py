"""Export minimal, identifier-scrubbed tables for the public demo dashboard."""

from pathlib import Path

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
SOURCE_DIR = ROOT_DIR / "data" / "processed"
OUTPUT_DIR = ROOT_DIR / "dashboard_data"

TABLE_COLUMNS = {
    "dim_dates.csv": [
        "date_key",
        "calendar_date",
        "year",
        "quarter",
        "month_num",
        "month_name",
        "month_year",
        "day_of_month",
        "day_of_week",
        "day_of_week_num",
        "is_weekend",
    ],
    "dim_users.csv": [
        "user_id",
        "state",
        "registration_datetime",
        "acquisition_source",
        "account_status",
        "last_login_datetime",
        "xp_balance",
        "is_active_7d",
        "is_active_30d",
    ],
    "fct_sessions.csv": [
        "session_id",
        "user_id",
        "session_start",
        "session_duration_seconds",
    ],
    "fct_daily_activity.csv": ["user_id", "activity_date"],
    "fct_feature_events.csv": ["user_id", "event_datetime", "feature_name"],
    "fct_tasks.csv": [
        "activity_id",
        "user_id",
        "task_category",
        "task_status",
        "failure_reason",
        "task_date",
    ],
    "fct_wallet_ledger.csv": [
        "transaction_id",
        "user_id",
        "transaction_type",
        "points_amount",
        "direction",
        "status",
        "transaction_date",
    ],
    "fct_withdrawals.csv": [
        "withdrawal_id",
        "user_id",
        "cash_equivalent_inr",
        "payout_method",
        "status",
        "withdrawal_date",
        "turnaround_time_hours",
        "rejection_reason",
        "points_redeemed",
    ],
    "fct_referrals.csv": [
        "referral_id",
        "invitee_id",
        "share_channel",
        "referral_date",
        "status",
    ],
}


def _read_table(source_dir, filename, columns):
    path = Path(source_dir) / filename
    if not path.is_file():
        raise FileNotFoundError(
            f"Missing processed table: {path}. "
            "Run `python src/prepare_powerbi_data.py` first."
        )
    frame = pd.read_csv(path)
    missing_columns = sorted(set(columns) - set(frame.columns))
    if missing_columns:
        raise ValueError(
            f"{filename} is missing required columns: {', '.join(missing_columns)}"
        )
    return frame.loc[:, columns].copy()


def _identifier_map(values, prefix):
    unique_values = values.astype("string").dropna().drop_duplicates()
    return {
        value: f"{prefix}{index:06d}"
        for index, value in enumerate(unique_values, start=1)
    }


def _replace_identifiers(frame, column, mapping, filename):
    values = frame[column].astype("string")
    unknown = values.notna() & ~values.isin(mapping)
    if unknown.any():
        raise ValueError(f"{filename} contains {column} values with no user mapping.")
    frame[column] = values.map(mapping)


def export_dashboard_demo_data(source_dir=SOURCE_DIR, output_dir=OUTPUT_DIR):
    tables = {
        filename: _read_table(source_dir, filename, columns)
        for filename, columns in TABLE_COLUMNS.items()
    }

    user_ids = _identifier_map(tables["dim_users.csv"]["user_id"], "U")
    for filename, frame in tables.items():
        user_column = "invitee_id" if filename == "fct_referrals.csv" else "user_id"
        if user_column in frame.columns:
            _replace_identifiers(frame, user_column, user_ids, filename)
        if filename == "dim_users.csv":
            if frame["user_id"].isna().any() or frame["user_id"].duplicated().any():
                raise ValueError("dim_users.csv must have unique, non-null user IDs.")
        if filename == "fct_sessions.csv":
            frame["session_id"] = [
                f"S{index:07d}" for index in range(1, len(frame) + 1)
            ]
        elif filename == "fct_tasks.csv":
            frame["activity_id"] = [
                f"T{index:07d}" for index in range(1, len(frame) + 1)
            ]
        elif filename == "fct_wallet_ledger.csv":
            frame["transaction_id"] = [
                f"L{index:07d}" for index in range(1, len(frame) + 1)
            ]
        elif filename == "fct_withdrawals.csv":
            frame["withdrawal_id"] = [
                f"W{index:07d}" for index in range(1, len(frame) + 1)
            ]
        elif filename == "fct_referrals.csv":
            frame["referral_id"] = [
                f"R{index:07d}" for index in range(1, len(frame) + 1)
            ]

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for filename, frame in tables.items():
        frame.to_csv(output_dir / filename, index=False)
        print(f"Exported {filename}: {len(frame):,} rows")


if __name__ == "__main__":
    export_dashboard_demo_data()
