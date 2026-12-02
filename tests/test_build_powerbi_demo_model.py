import csv
import sys
from pathlib import Path

base_dir = Path(__file__).resolve().parent.parent
src_dir = base_dir / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

import build_powerbi_demo_model as model_builder


def test_date_dimension_partition_is_local_and_covers_demo_calendar(tmp_path, monkeypatch):
    demo_dir = tmp_path / "dashboard_data"
    model_dir = tmp_path / "definition"
    demo_dir.mkdir()
    for table, columns in model_builder.TABLES.items():
        path = demo_dir / f"{table}.csv"
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow([column[0] for column in columns])
            if table == "dim_dates":
                for calendar_date in ("2026-01-02", "2026-01-04"):
                    row = [""] * len(columns)
                    row[[column[0] for column in columns].index("calendar_date")] = calendar_date
                    writer.writerow(row)

    monkeypatch.setattr(model_builder, "DEMO_DIR", demo_dir)
    monkeypatch.setattr(model_builder, "MODEL_DIR", model_dir)
    model_builder.build()

    date_table = (model_dir / "tables" / "dim_dates.tmdl").read_text(
        encoding="utf-8"
    )
    assert 'StartDate = #date(2026, 1, 2)' in date_table
    assert 'EndDate = #date(2026, 1, 4)' in date_table
    assert "List.Dates(StartDate" in date_table
    assert 'Date.ToText(Date.From([calendar_date]), "MMM yyyy", "en-US")' in date_table
    assert "Web.Contents(" not in date_table
