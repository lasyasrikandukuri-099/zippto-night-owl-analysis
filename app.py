from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dashboard_data"

st.set_page_config(page_title="Zippto Night Owl | Analytics", page_icon="🦉", layout="wide")

# Clean, consistent dashboard styling
st.markdown("""
<style>
.block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {background: #111827; padding: 14px 16px; border-radius: 12px; border: 1px solid #263244;}
[data-testid="stMetricLabel"] {color: #cbd5e1 !important;}
[data-testid="stMetricValue"] {color: #f8fafc !important;}
.small-note {color: #64748b; font-size: 0.85rem;}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load():
    summary = json.loads((DATA / "analysis_summary.json").read_text(encoding="utf-8"))
    names = ["net_gmv_by_city", "night_city_unit_economics", "weekly_night_demand",
             "unit_economics_by_city_hour_band", "experiment_summary",
             "experiment_weekly_night_orders", "experiment_statistics",
             "refund_rates", "data_quality_summary", "daytime_behavior_by_night_cohort"]
    frames = {n: pd.read_csv(DATA / f"{n}.csv") for n in names}
    return summary, frames

s, d = load()
INR = lambda x: f"₹{x:,.2f}"

st.title("🦉 Zippto Night Owl")
st.caption("Business performance & unit economics dashboard · Historical analysis · INR · IST")

with st.sidebar:
    st.header("Dashboard navigation")
    page = st.radio("Select view", ["Executive overview", "City performance", "Night demand", "Unit economics", "Experiment analysis", "Data quality"])
    st.divider()
    st.caption("Analysis period: 3 Aug – 23 Nov 2026")
    st.caption("Night window: 00:00–03:59 IST")
    st.caption("Launch cut-off: 28 Sep 2026")

if page == "Executive overview":
    st.subheader("Executive overview")
    st.write("Night demand is meaningful and repeat-heavy, but current fully loaded night economics remain negative.")
    cols = st.columns(4)
    cols[0].metric("Delivered orders since launch", f"{s['clean_delivered_orders_since_launch']:,}")
    cols[1].metric("Night orders", f"{s['night_orders_since_launch']:,}")
    cols[2].metric("Night order share", f"{s['night_share_pct']:.2f}%")
    cols[3].metric("Night repeat rate", f"{s['night_repeat_rate_pct']:.2f}%")
    cols = st.columns(4)
    cols[0].metric("Night AOV", INR(s['aov_night']))
    cols[1].metric("Day AOV", INR(s['aov_day']))
    cols[2].metric("Night CM / order", INR(s['cm_night_per_order']), delta="Below break-even", delta_color="inverse")
    cols[3].metric("Day CM / order", INR(s['cm_day_per_order']))
    a, b = st.columns(2)
    city = d["net_gmv_by_city"].sort_values("net_gmv", ascending=True)
    a.plotly_chart(px.bar(city, x="net_gmv", y="city_clean", orientation="h", title="Net GMV by city", labels={"net_gmv":"Net GMV (₹)","city_clean":"City"}, text_auto=".2s"), use_container_width=True)
    wk = d["weekly_night_demand"].copy()
    wk["week"] = pd.to_datetime(wk["week"])
    b.plotly_chart(px.line(wk, x="week", y="night_orders", markers=True, title="Weekly night orders", labels={"week":"Week starting","night_orders":"Night orders"}), use_container_width=True)
    st.info("Decision signal: retain a controlled pilot; do not expand blanket free delivery until fully loaded city/store-night contribution margin reaches break-even.")

elif page == "City performance":
    st.subheader("City performance")
    gmv = d["net_gmv_by_city"].sort_values("net_gmv", ascending=False)
    cm = d["night_city_unit_economics"].sort_values("cm_per_order")
    a,b = st.columns(2)
    a.plotly_chart(px.bar(gmv, x="city_clean", y="net_gmv", title="Net GMV by city", labels={"city_clean":"City","net_gmv":"Net GMV (₹)"}, text_auto=".2s"), use_container_width=True)
    b.plotly_chart(px.bar(cm, x="city_clean", y="cm_per_order", title="Fully loaded night contribution margin / order", color="cm_per_order", color_continuous_scale="RdYlGn", labels={"city_clean":"City","cm_per_order":"CM / order (₹)"}, text_auto=".2f"), use_container_width=True)
    st.dataframe(cm.rename(columns={"city_clean":"City","orders":"Night orders","pre_store_cm":"Pre-store CM (₹)","store_cost":"Allocated store cost (₹)","cm_per_order":"Night CM / order (₹)"})[["City","Night orders","Pre-store CM (₹)","Allocated store cost (₹)","Night CM / order (₹)"]], hide_index=True, use_container_width=True)
    st.caption("Bengaluru is closest to break-even. Hyderabad and Gurugram have the weakest night contribution margin per order.")

elif page == "Night demand":
    st.subheader("Night demand trends")
    wk = d["weekly_night_demand"].copy(); wk["week"] = pd.to_datetime(wk["week"])
    st.plotly_chart(px.area(wk, x="week", y="night_orders", title="Night orders by week", markers=True, labels={"week":"Week starting","night_orders":"Orders"}), use_container_width=True)
    cols = st.columns(3)
    cols[0].metric("Night orders since launch", f"{s['night_orders_since_launch']:,}")
    cols[1].metric("Night share", f"{s['night_share_pct']:.2f}%")
    cols[2].metric("Repeat rate", f"{s['night_repeat_rate_pct']:.2f}%")
    refunds = d["refund_rates"].copy(); refunds["period"] = refunds["is_night"].map({True:"Night",False:"Day"})
    st.plotly_chart(px.bar(refunds, x="period", y="refund_rate_pct", color="period", title="Refund rate: night vs day", labels={"period":"Period","refund_rate_pct":"Refund rate (%)"}, text_auto=".2f"), use_container_width=True)
    st.caption("Night is defined as 00:00–03:59 IST. Weekly trend is descriptive and does not establish a forecast.")

elif page == "Unit economics":
    st.subheader("Unit economics")
    u = d["unit_economics_by_city_hour_band"].copy()
    a,b = st.columns(2)
    a.plotly_chart(px.bar(u, x="hour_band", y="cm_per_order", color="city_clean", barmode="group", title="Contribution margin / order by city and hour band", labels={"hour_band":"Hour band","cm_per_order":"CM / order (₹)","city_clean":"City"}), use_container_width=True)
    b.plotly_chart(px.scatter(u, x="orders", y="cm_per_order", color="city_clean", size="gmv", hover_name="hour_band", title="Order volume vs contribution margin", labels={"orders":"Orders","cm_per_order":"CM / order (₹)","city_clean":"City"}), use_container_width=True)
    cols = st.columns(3)
    cols[0].metric("Night CM / order", INR(s["cm_night_per_order"]))
    cols[1].metric("Day CM / order", INR(s["cm_day_per_order"]))
    cols[2].metric("Night-store fixed cost pool", INR(s["night_store_cost_total"]))
    st.caption("Night fixed costs include all enabled store-nights, including zero-order store-nights. City allocation follows the supplied analysis methodology.")
    st.dataframe(u, use_container_width=True, hide_index=True)

elif page == "Experiment analysis":
    st.subheader("Free-delivery experiment")
    ex = d["experiment_summary"].copy()
    treatment = ex.loc[ex.experiment_group.eq("free_delivery")].iloc[0]
    control = ex.loc[ex.experiment_group.eq("control")].iloc[0]
    lift = s["experiment_lift_pct"]
    ci = s["experiment_lift_ci95_pct"]
    cols = st.columns(4)
    cols[0].metric("Assigned users", f"{int(ex.assigned_users.sum()):,}")
    cols[1].metric("Night orders / user lift", f"+{lift:.2f}%")
    cols[2].metric("GMV / user difference", INR(treatment.gmv_per_user-control.gmv_per_user))
    cols[3].metric("CM / user difference", INR(treatment.margin_per_user-control.margin_per_user), delta="Treatment lower", delta_color="inverse")
    st.caption(f"Bootstrap 95% CI for relative night-order lift: +{ci[0]:.2f}% to +{ci[1]:.2f}%.")
    metrics = ["conversion","orders_per_user","night_orders_per_user","gmv_per_user","margin_per_user","aov"]
    labels = ["Conversion","Orders / user","Night orders / user","GMV / user (₹)","Contribution margin / user (₹)","AOV (₹)"]
    rows=[]
    for metric,label in zip(metrics,labels):
        r={"Metric":label}
        for _,row in ex.iterrows(): r[row.experiment_group.replace("_"," ").title()] = row[metric]
        rows.append(r)
    comp=pd.DataFrame(rows)
    st.plotly_chart(px.bar(comp.melt(id_vars="Metric",var_name="Group",value_name="Value"), x="Metric", y="Value", color="Group", barmode="group", title="Treatment vs control outcomes"), use_container_width=True)
    weekly = d["experiment_weekly_night_orders"].copy(); weekly["week"] = pd.to_datetime(weekly["week"])
    st.plotly_chart(px.line(weekly, x="week", y="night_orders_per_user", color="experiment_group", markers=True, title="Night orders per assigned user by week", labels={"week":"Week starting","night_orders_per_user":"Night orders / user","experiment_group":"Group"}), use_container_width=True)
    st.warning("Free delivery increased night orders and GMV per user, but reduced contribution margin per assigned user. Higher volume did not translate into profitable growth.")

elif page == "Data quality":
    st.subheader("Data quality and controls")
    cols = st.columns(4)
    cols[0].metric("Raw rows", f"{s['raw_rows']:,}")
    cols[1].metric("Unique order IDs", f"{s['unique_order_ids_after_dedup']:,}")
    cols[2].metric("Duplicate rows removed", f"{s['duplicate_rows_removed']:,}")
    cols[3].metric("Clean delivered orders", f"{s['clean_delivered_orders_all_weeks']:,}")
    q = d["data_quality_summary"]
    st.dataframe(q, use_container_width=True, hide_index=True)
    st.caption("The dashboard uses aggregate analysis outputs only. Raw customer/order-level records are not included in this deployment package.")

st.divider()
st.caption("Zippto Night Owl analytics · Historical case-study data · Values are based on supplied dataset and stated cost assumptions.")
