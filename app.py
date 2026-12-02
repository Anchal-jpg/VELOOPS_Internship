from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "dashboard_data"
TABLE_FILES = {
    "users": "dim_users.csv",
    "sessions": "fct_sessions.csv",
    "daily": "fct_daily_activity.csv",
    "events": "fct_feature_events.csv",
    "tasks": "fct_tasks.csv",
    "ledger": "fct_wallet_ledger.csv",
    "withdrawals": "fct_withdrawals.csv",
    "referrals": "fct_referrals.csv",
}

st.set_page_config(
    page_title="VELOOP | Product Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root { --ink:#14213d; --muted:#64748b; --teal:#13b8a6; --blue:#4169e1; }
    html, body, [class*="css"] { font-family: 'Segoe UI', sans-serif; }
    .stApp { background: #f5f7fb; }
    [data-testid="stSidebar"] { background: #101b35; }
    [data-testid="stSidebar"] * { color: #eef4ff; }
    [data-testid="stSidebar"] [data-baseweb="select"] * { color: #14213d; }
    .hero {
      padding: 1.35rem 1.6rem; border-radius: 18px; color: white;
      background: linear-gradient(115deg,#101b35 0%,#173968 62%,#087e83 100%);
      margin: .2rem 0 1.1rem 0;
    }
    .hero h1 { font-family: 'Segoe UI', sans-serif; font-size: 1.75rem; margin: 0 0 .25rem 0; }
    .hero p { color: #d3e2f6; margin: 0; }
    [data-testid="stTabs"] [role="tablist"] {
      display: flex;
      flex-wrap: wrap !important;
      gap: 6px;
      overflow: visible !important;
      padding: 6px;
      background: #e8edf5;
      border: 0 !important;
      border-radius: 12px;
    }
    [data-testid="stTabs"] [role="tab"] {
      flex: 0 1 auto;
      min-height: 40px;
      padding: .5rem .85rem;
      color: #14213d !important;
      background: transparent !important;
      border: 1px solid transparent !important;
      border-radius: 8px !important;
      white-space: normal !important;
      font-weight: 600;
    }
    [data-testid="stTabs"] [role="tab"] p {
      color: inherit !important;
    }
    [data-testid="stTabs"] [role="tab"]:hover {
      color: #14213d !important;
      background: #d7e2f0 !important;
    }
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] {
      color: #ffffff !important;
      background: #14213d !important;
      border-color: #14213d !important;
    }
    [data-testid="stTabs"] [data-baseweb="tab-highlight"] {
      display: none !important;
    }
    h1, h2, h3 { font-family: 'Segoe UI', sans-serif; color: var(--ink); }
    [data-testid="stMetric"] {
      background: white; border: 1px solid #e8edf5; border-radius: 14px;
      padding: 15px 17px; box-shadow: 0 2px 8px rgba(20,33,61,.035);
    }
    [data-testid="stMetricLabel"] { color: #64748b; }
    [data-testid="stMetricValue"] { color: #14213d; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Loading the local analytical tables...")
def load_tables():
    tables = {}
    for name, filename in TABLE_FILES.items():
        path = DATA_DIR / filename
        if not path.is_file():
            raise FileNotFoundError(
                f"Required dashboard data is missing: {path}. "
                "Run `python src/export_dashboard_demo_data.py` from the project root."
            )
        tables[name] = pd.read_csv(path)
    return tables


def _date_filter(frame, column, start, end):
    if frame.empty or column not in frame.columns:
        return frame.copy()
    dates = pd.to_datetime(frame[column], errors="coerce")
    return frame.loc[dates.dt.date.between(start, end)].copy()


def _metric_rate(numerator, denominator):
    return numerator / denominator if denominator else 0.0


def _active_user_count(users, column):
    return users[column].astype(str).str.strip().str.lower().isin(
        {"yes", "true", "1"}
    ).sum()


def _chart(fig, key):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="white",
        font_color="#334155",
        margin=dict(l=12, r=12, t=55, b=12),
        title_font=dict(size=16, color="#14213d"),
        legend=dict(font=dict(color="#334155")),
        legend_title_text="",
    )
    fig.update_xaxes(
        tickfont=dict(color="#334155"),
        title_font=dict(color="#334155"),
    )
    fig.update_yaxes(
        tickfont=dict(color="#334155"),
        title_font=dict(color="#334155"),
    )
    st.plotly_chart(fig, width="stretch", key=key)


def _show_data_checks(tables):
    users = tables["users"]
    tasks = tables["tasks"]
    sessions = tables["sessions"]
    referrals = tables["referrals"]
    referral_users = users.set_index("user_id")["is_active_7d"].astype(str).str.lower()
    expected_referral_status = referrals["invitee_id"].map(referral_users).isin(
        {"yes", "true", "1"}
    )
    actual_referral_status = referrals["status"].eq("Activated")
    checks = [
        ("Unique user keys", users["user_id"].is_unique),
        ("Unique session keys", sessions["session_id"].is_unique),
        ("Unique task activity keys", tasks["activity_id"].is_unique),
        (
            "Task user keys map to users",
            tasks["user_id"].isin(users["user_id"]).all(),
        ),
        (
            "Session user keys map to users",
            sessions["user_id"].isin(users["user_id"]).all(),
        ),
        (
            "Referral activation matches invitee 7-day activity proxy",
            expected_referral_status.equals(actual_referral_status),
        ),
    ]
    for label, passed in checks:
        st.write(f"{'✅' if passed else '❌'} {label}: {'PASS' if passed else 'FAIL'}")
    st.caption(
        "These are dashboard data-contract checks, not the full pytest suite or a "
        "certification of live data quality."
    )


try:
    data = load_tables()
except (FileNotFoundError, pd.errors.EmptyDataError) as error:
    st.error(str(error))
    st.stop()

users_all = data["users"].copy()
users_all["registration_datetime"] = pd.to_datetime(
    users_all["registration_datetime"], errors="coerce"
)
users_all["last_login_datetime"] = pd.to_datetime(
    users_all["last_login_datetime"], errors="coerce"
)
for table, date_column in (
    ("sessions", "session_start"),
    ("daily", "activity_date"),
    ("events", "event_datetime"),
    ("tasks", "task_date"),
    ("ledger", "transaction_date"),
    ("withdrawals", "withdrawal_date"),
    ("referrals", "referral_date"),
):
    data[table][date_column] = pd.to_datetime(
        data[table][date_column], errors="coerce"
    )

date_values = pd.concat(
    [
        data["sessions"]["session_start"],
        data["daily"]["activity_date"],
        data["events"]["event_datetime"],
        data["tasks"]["task_date"],
        data["ledger"]["transaction_date"],
        data["withdrawals"]["withdrawal_date"],
        data["referrals"]["referral_date"],
    ]
).dropna()
if date_values.empty:
    st.error("No valid activity dates were found in the processed tables.")
    st.stop()
date_min, date_max = date_values.min().date(), date_values.max().date()

with st.sidebar:
    st.markdown("## VELOOP")
    st.caption("Product analytics • Local demo")
    st.markdown("---")
    st.markdown("### Global filters")
    selected_dates = st.date_input(
        "Activity date range",
        value=(date_min, date_max),
        min_value=date_min,
        max_value=date_max,
        help="Filters event and transaction activity dates. Profile counts are not date-filtered.",
    )
    if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
        start_date, end_date = selected_dates
    elif isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 1:
        start_date = end_date = selected_dates[0]
    else:
        start_date = end_date = selected_dates
    selected_statuses = st.multiselect(
        "Account status",
        sorted(users_all["account_status"].dropna().unique()),
        default=sorted(users_all["account_status"].dropna().unique()),
    )
    selected_states = st.multiselect(
        "State / region",
        sorted(users_all["state"].dropna().unique()),
        default=[],
        help="Leave empty to include all regions.",
    )
    selected_sources = st.multiselect(
        "Acquisition source",
        sorted(users_all["acquisition_source"].dropna().unique()),
        default=[],
        help="Leave empty to include all acquisition sources.",
    )
    st.markdown("---")
    st.caption("Simulated demo data • No production connection configured")

users = users_all.loc[users_all["account_status"].isin(selected_statuses)].copy()
if selected_states:
    users = users.loc[users["state"].isin(selected_states)]
if selected_sources:
    users = users.loc[users["acquisition_source"].isin(selected_sources)]
user_ids = set(users["user_id"])

filtered = {}
for name, date_column in (
    ("sessions", "session_start"),
    ("daily", "activity_date"),
    ("events", "event_datetime"),
    ("tasks", "task_date"),
    ("ledger", "transaction_date"),
    ("withdrawals", "withdrawal_date"),
    ("referrals", "referral_date"),
):
    frame = data[name]
    related_user_column = {
        "referrals": "invitee_id",
    }.get(name, "user_id")
    frame = frame.loc[frame[related_user_column].isin(user_ids)]
    filtered[name] = _date_filter(frame, date_column, start_date, end_date)

sessions = filtered["sessions"]
daily = filtered["daily"]
events = filtered["events"]
tasks = filtered["tasks"]
ledger = filtered["ledger"]
withdrawals = filtered["withdrawals"]
referrals = filtered["referrals"]

st.markdown(
    """
    <div class="hero">
      <h1>Rewards, viewed with evidence.</h1>
      <p>Simulated product analytics • Local demo • No live VELOOP connection</p>
    </div>
    """,
    unsafe_allow_html=True,
)

overview_tab, user_tab, engagement_tab, earning_tab, wallet_tab, withdrawal_tab, referral_tab = st.tabs(
    [
        "Overview",
        "Users",
        "Engagement",
        "Earnings",
        "Wallet",
        "Withdrawals",
        "Referrals",
    ]
)

with overview_tab:
    st.subheader("Executive overview")
    active_7d = int(_active_user_count(users, "is_active_7d"))
    completed_tasks = int(tasks["task_status"].eq("Completed").sum())
    task_rate = _metric_rate(completed_tasks, len(tasks))
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Users in selected segments", f"{len(users):,}")
    col2.metric("Active in last 7 days*", f"{active_7d:,}", f"{_metric_rate(active_7d, len(users)):.1%}")
    col3.metric("Task completion", f"{task_rate:.1%}", f"{completed_tasks:,} completed")
    col4.metric("Sessions in date range", f"{len(sessions):,}")
    st.caption("*User activity flags are supplied snapshot fields; they are not recalculated from the selected date range.")

    left, right = st.columns(2)
    with left:
        monthly_signups = users.dropna(subset=["registration_datetime"]).assign(
            month=lambda frame: frame["registration_datetime"].dt.to_period("M").astype(str)
        ).groupby("month", as_index=False).size()
        _chart(
            px.bar(monthly_signups, x="month", y="size", title="Registered users by cohort month", labels={"size": "Users", "month": "Registration month"}, color_discrete_sequence=["#4169e1"]),
            "overview_signups",
        )
    with right:
        task_status = tasks["task_status"].value_counts().rename_axis("Status").reset_index(name="Attempts")
        _chart(
            px.pie(task_status, names="Status", values="Attempts", hole=.58, title="Task outcomes in selected period", color_discrete_sequence=["#13b8a6", "#4169e1", "#f0a43c", "#e76f51"]),
            "overview_tasks",
        )
    with st.expander("Dashboard data checks and evidence"):
        _show_data_checks(data)
        st.code("python -m pytest tests/ -v", language="powershell")
        st.caption("The test suite was executed in the project environment; see README for the recorded output.")

with user_tab:
    st.subheader("User lifecycle")
    users_7d = int(_active_user_count(users, "is_active_7d"))
    users_30d = int(_active_user_count(users, "is_active_30d"))
    logged_in = int(users["last_login_datetime"].notna().sum())
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Selected users", f"{len(users):,}")
    col2.metric("Active in 7-day snapshot", f"{users_7d:,}", f"{_metric_rate(users_7d, len(users)):.1%}")
    col3.metric("Active in 30-day snapshot", f"{users_30d:,}", f"{_metric_rate(users_30d, len(users)):.1%}")
    col4.metric("Never logged in (missing last-login)", f"{len(users) - logged_in:,}")
    left, right = st.columns(2)
    with left:
        status_data = users["account_status"].value_counts().rename_axis("Account status").reset_index(name="Users")
        _chart(px.bar(status_data, x="Account status", y="Users", color="Account status", title="Account status mix", color_discrete_sequence=["#4169e1", "#13b8a6", "#f0a43c", "#e76f51"]), "users_status")
    with right:
        state_data = users["state"].value_counts().head(10).sort_values().rename_axis("State").reset_index(name="Users")
        _chart(px.bar(state_data, x="Users", y="State", orientation="h", title="Top states by user count", color_discrete_sequence=["#13b8a6"]), "users_states")
    as_of = sessions["session_start"].max()
    if pd.notna(as_of):
        cutoff = as_of - pd.Timedelta(days=30)
        inactive_30d = users["last_login_datetime"].isna() | (users["last_login_datetime"] < cutoff)
        st.metric("No login in 30+ days at latest session date", f"{int(inactive_30d.sum()):,}")
        st.caption(f"Reference date: {as_of.date()}. This is a last-login proxy, not a cohort retention calculation.")

with engagement_tab:
    st.subheader("Engagement & feature use")
    if daily.empty:
        st.info("No daily activity records match the selected filters.")
    else:
        dau = daily.groupby("activity_date", as_index=False)["user_id"].nunique().rename(columns={"user_id": "Active users"})
        mean_dau = dau["Active users"].mean()
        active_dates = daily["activity_date"].nunique()
        active_users_period = daily["user_id"].nunique()
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Mean DAU in range", f"{mean_dau:,.0f}")
        col2.metric("Unique active users", f"{active_users_period:,}")
        col3.metric("Active days", f"{active_dates:,}")
        col4.metric("DAU / unique active users", f"{_metric_rate(mean_dau, active_users_period):.1%}")
        left, right = st.columns(2)
        with left:
            _chart(px.line(dau, x="activity_date", y="Active users", title="Daily active users", markers=True, color_discrete_sequence=["#13b8a6"]), "engagement_dau")
        with right:
            duration = sessions["session_duration_seconds"].dropna() / 60
            if not duration.empty:
                _chart(px.histogram(x=duration, nbins=25, title="Session duration distribution", labels={"x": "Minutes", "count": "Sessions"}, color_discrete_sequence=["#4169e1"]), "engagement_duration")
    feature_use = events.groupby("feature_name", as_index=False).size().sort_values("size", ascending=False).head(12)
    if not feature_use.empty:
        feature_use = feature_use.sort_values("size")
        _chart(px.bar(feature_use, x="size", y="feature_name", orientation="h", title="Most-recorded feature events", labels={"size": "Events", "feature_name": "Feature"}, color_discrete_sequence=["#4169e1"]), "engagement_features")

with earning_tab:
    st.subheader("Earning & task outcomes")
    completed = int(tasks["task_status"].eq("Completed").sum())
    failed = int(tasks["task_status"].eq("Failed").sum())
    pending = int(tasks["task_status"].eq("Pending").sum())
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Task attempts", f"{len(tasks):,}")
    col2.metric("Completed", f"{completed:,}", f"{_metric_rate(completed, len(tasks)):.1%}")
    col3.metric("Failed", f"{failed:,}", f"{_metric_rate(failed, len(tasks)):.1%}")
    col4.metric("Pending", f"{pending:,}")
    left, right = st.columns(2)
    with left:
        category = pd.crosstab(tasks["task_category"], tasks["task_status"]).reset_index()
        _chart(px.bar(category, x="task_category", y=[c for c in category.columns if c != "task_category"], title="Task outcomes by category", barmode="stack", labels={"task_category": "Task category", "value": "Attempts"}, color_discrete_sequence=["#13b8a6", "#4169e1", "#e76f51", "#f0a43c"]), "earning_categories")
    with right:
        reasons = tasks.loc[tasks["task_status"].eq("Failed"), "failure_reason"].fillna("Not recorded").value_counts().rename_axis("Failure reason").reset_index(name="Failed attempts")
        if reasons.empty:
            st.info("No failed attempts in the selected range.")
        else:
            _chart(px.bar(reasons.sort_values("Failed attempts"), x="Failed attempts", y="Failure reason", orientation="h", title="Failure reasons (failed attempts only)", color_discrete_sequence=["#e76f51"]), "earning_failures")

with wallet_tab:
    st.subheader("Wallet snapshot & modeled credits")
    xp_total = pd.to_numeric(users["xp_balance"], errors="coerce").fillna(0).sum()
    modeled_credits = pd.to_numeric(ledger["points_amount"], errors="coerce").fillna(0).sum()
    col1, col2, col3 = st.columns(3)
    col1.metric("XP snapshot total", f"{xp_total:,.0f} XP")
    col2.metric("Modeled credit rows", f"{len(ledger):,}")
    col3.metric("Gross modeled credits", f"{modeled_credits:,.0f} XP")
    left, right = st.columns(2)
    with left:
        balance_bins = pd.cut(users["xp_balance"], bins=[-1, 0, 100, 500, 1000, float("inf")], labels=["0", "1–100", "101–500", "501–1,000", "1,000+"])
        balance_data = balance_bins.value_counts(sort=False).rename_axis("XP balance").reset_index(name="Users")
        _chart(px.bar(balance_data, x="XP balance", y="Users", title="User XP snapshot distribution", color_discrete_sequence=["#13b8a6"]), "wallet_balances")
    with right:
        ledger_data = ledger.groupby("transaction_type", as_index=False)["points_amount"].sum()
        if not ledger_data.empty:
            _chart(px.bar(ledger_data, x="transaction_type", y="points_amount", title="Modeled gross credits by type", color_discrete_sequence=["#4169e1"]), "wallet_credits")
    st.dataframe(
        ledger.groupby(["transaction_type", "direction", "status"], as_index=False).agg(
            transactions=("transaction_id", "count"),
            points=("points_amount", "sum"),
        ),
        width="stretch",
        hide_index=True,
    )

with withdrawal_tab:
    st.subheader("Withdrawal scenario analysis")
    status_counts = withdrawals["status"].value_counts()
    complete_count = int(status_counts.get("Completed", 0))
    rejected_count = int(status_counts.get("Rejected", 0))
    pending_count = int(status_counts.get("Pending", 0))
    pending_value = pd.to_numeric(
        withdrawals.loc[withdrawals["status"].eq("Pending"), "cash_equivalent_inr"],
        errors="coerce",
    ).fillna(0).sum()
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Modeled requests", f"{len(withdrawals):,}")
    col2.metric("Completed share", f"{_metric_rate(complete_count, len(withdrawals)):.1%}")
    col3.metric("Rejected", f"{rejected_count:,}")
    col4.metric("Pending modeled value", f"INR {pending_value:,.0f}", f"{pending_count:,} requests")
    left, right = st.columns(2)
    with left:
        status_data = status_counts.rename_axis("Status").reset_index(name="Requests")
        _chart(px.bar(status_data, x="Status", y="Requests", color="Status", title="Modeled request outcomes", color_discrete_sequence=["#13b8a6", "#e76f51", "#f0a43c"]), "withdrawal_status")
    with right:
        method_data = withdrawals.groupby("payout_method", as_index=False).agg(requests=("withdrawal_id", "count"), modeled_value_inr=("cash_equivalent_inr", "sum"))
        _chart(px.bar(method_data, x="payout_method", y="requests", title="Requests by modeled payout method", color_discrete_sequence=["#4169e1"]), "withdrawal_method")
    completed_rows = withdrawals.loc[withdrawals["status"].eq("Completed"), "turnaround_time_hours"].dropna()
    if not completed_rows.empty:
        col1, col2 = st.columns(2)
        col1.metric("Mean modeled turnaround", f"{completed_rows.mean():.1f} h")
        col2.metric("Median modeled turnaround", f"{completed_rows.median():.1f} h")
    status_value = withdrawals.groupby("status", as_index=False).agg(
        requests=("withdrawal_id", "count"),
        points=("points_redeemed", "sum"),
        modeled_value_inr=("cash_equivalent_inr", "sum"),
    )
    st.dataframe(
        status_value,
        width="stretch",
        hide_index=True,
        column_config={
            "modeled_value_inr": st.column_config.NumberColumn(
                "Modeled value (INR)", format="INR %.2f"
            )
        },
    )
    reasons = withdrawals.loc[withdrawals["status"].eq("Rejected"), "rejection_reason"].fillna("Not recorded").value_counts().rename_axis("Rejection reason").reset_index(name="Requests")
    if not reasons.empty:
        _chart(px.bar(reasons, x="Requests", y="Rejection reason", orientation="h", title="Modeled rejection reasons", color_discrete_sequence=["#e76f51"]), "withdrawal_reasons")

with referral_tab:
    st.subheader("Referral activation & channel mix")
    activated_count = int(referrals["status"].eq("Activated").sum())
    activation_rate = _metric_rate(activated_count, len(referrals))
    col1, col2, col3 = st.columns(3)
    col1.metric("Modeled attributed referrals", f"{len(referrals):,}")
    col2.metric("Activated by 7-day proxy", f"{activated_count:,}")
    col3.metric("Activation within this sample", f"{activation_rate:.1%}")
    left, right = st.columns(2)
    with left:
        status_data = referrals["status"].value_counts().rename_axis("Status").reset_index(name="Referrals")
        _chart(px.pie(status_data, names="Status", values="Referrals", hole=.58, title="Attributed referral status", color_discrete_sequence=["#13b8a6", "#f0a43c", "#e76f51"]), "referral_status")
    with right:
        channel_data = referrals.groupby("share_channel", as_index=False).agg(
            referrals=("referral_id", "count"),
            activated=("status", lambda values: values.eq("Activated").sum()),
        ).sort_values("referrals", ascending=False)
        channel_chart = channel_data.melt(
            id_vars="share_channel",
            value_vars=["activated", "referrals"],
            var_name="Measure",
            value_name="Count",
        )
        _chart(px.bar(channel_chart, x="share_channel", y="Count", color="Measure", title="Modeled activity by assigned share channel", barmode="group", labels={"share_channel": "Assigned channel"}, color_discrete_sequence=["#13b8a6", "#4169e1"]), "referral_channels")
