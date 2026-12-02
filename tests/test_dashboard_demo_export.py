import sys
from pathlib import Path

import pandas as pd
import pytest

base_dir = Path(__file__).resolve().parent.parent
src_dir = base_dir / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from export_dashboard_demo_data import TABLE_COLUMNS, export_dashboard_demo_data


def _write_source_tables(source_dir):
    for filename, columns in TABLE_COLUMNS.items():
        values = {column: ["sample"] for column in columns}
        for column in ("user_id", "invitee_id"):
            if column in values:
                values[column] = ["original-user-key"]
        if filename == "dim_users.csv":
            values.update(
                {
                    "user_id": ["original-user-key"],
                    "full_name": ["Private Person"],
                    "email": ["private@example.invalid"],
                    "state": ["Test State"],
                    "registration_datetime": ["2026-01-01"],
                    "acquisition_source": ["Organic"],
                    "account_status": ["Active"],
                    "last_login_datetime": ["2026-01-02"],
                    "xp_balance": [100],
                    "is_active_7d": ["Yes"],
                    "is_active_30d": ["Yes"],
                }
            )
        if filename == "fct_sessions.csv":
            values.update(
                {
                    "session_id": ["original-session-key"],
                    "session_start": ["2026-01-02"],
                    "session_duration_seconds": [120],
                }
            )
        pd.DataFrame(values).to_csv(source_dir / filename, index=False)


def test_export_contains_only_allowlisted_columns_and_remaps_user_keys(tmp_path):
    source_dir = tmp_path / "source"
    output_dir = tmp_path / "dashboard_data"
    source_dir.mkdir()
    _write_source_tables(source_dir)

    export_dashboard_demo_data(source_dir, output_dir)

    users = pd.read_csv(output_dir / "dim_users.csv")
    dates = pd.read_csv(output_dir / "dim_dates.csv")
    sessions = pd.read_csv(output_dir / "fct_sessions.csv")
    referrals = pd.read_csv(output_dir / "fct_referrals.csv")

    assert list(dates.columns) == TABLE_COLUMNS["dim_dates.csv"]
    assert list(users.columns) == TABLE_COLUMNS["dim_users.csv"]
    assert "full_name" not in users.columns
    assert "email" not in users.columns
    assert users.loc[0, "user_id"] == "U000001"
    assert sessions.loc[0, "user_id"] == "U000001"
    assert sessions.loc[0, "session_id"] == "S0000001"
    assert referrals.loc[0, "invitee_id"] == "U000001"
    exported_text = "\n".join(
        path.read_text(encoding="utf-8") for path in output_dir.glob("*.csv")
    )
    assert "original-user-key" not in exported_text
    assert "Private Person" not in exported_text
    assert "private@example.invalid" not in exported_text


def test_export_rejects_unmapped_fact_user_key(tmp_path):
    source_dir = tmp_path / "source"
    output_dir = tmp_path / "dashboard_data"
    source_dir.mkdir()
    _write_source_tables(source_dir)
    tasks_path = source_dir / "fct_tasks.csv"
    tasks = pd.read_csv(tasks_path)
    tasks.loc[0, "user_id"] = "unknown-user-key"
    tasks.to_csv(tasks_path, index=False)

    with pytest.raises(ValueError, match="no user mapping"):
        export_dashboard_demo_data(source_dir, output_dir)
