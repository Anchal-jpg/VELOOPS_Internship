import sys
from pathlib import Path

import pandas as pd
import pytest

base_dir = Path(__file__).resolve().parent.parent
src_dir = base_dir / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from prepare_powerbi_data import _is_user_active


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("Yes", True),
        ("No", False),
        (True, True),
        (False, False),
        (None, False),
    ],
)
def test_referral_activation_flag_uses_explicit_true_values(value, expected):
    assert _is_user_active(value) is expected


def test_referral_activation_output_matches_invitee_activity_proxy():
    users = pd.read_csv(base_dir / "data" / "processed" / "dim_users.csv")
    referrals = pd.read_csv(base_dir / "data" / "processed" / "fct_referrals.csv")
    activity = users.set_index("user_id")["is_active_7d"].astype(str).str.lower()
    expected = referrals["invitee_id"].map(activity).isin({"yes", "true", "1"})

    assert referrals["status"].eq("Activated").equals(expected)
    assert referrals["reward_points_awarded"].eq(expected.astype(int) * 100).all()
