from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).parent / "data" / "demo"
POLICIES = {
    "Balanced (1:1)": "1_1",
    "More costly shortages (2:1)": "2_1",
    "High shortage cost (3:1)": "3_1",
    "Very high shortage cost (5:1)": "5_1",
    "More costly leftovers (1:3)": "1_3",
}


@st.cache_data
def load_exports():
    return {
        name: pd.read_csv(DATA / f"inner_blend_{name}.csv")
        for name in ("incoming", "orders", "drivers", "review", "allocation")
    }


st.set_page_config(page_title="Zenith RT-04", layout="wide")
st.title("Zenith RT-04")
st.markdown("Estimate demand for a new product and see how the cost of running out or holding leftovers changes the order.")
st.caption("Research demo · Synthetic retail data · Team CatBoost and LightGBM blend")

exports = load_exports()
orders = exports["orders"].set_index("sku_id")
page = st.sidebar.radio("Explore", ["Buyer workspace", "Review queue", "About"])

if page == "About":
    st.header("About this prototype")
    st.write("A stock keeping unit (SKU) identifies one product. This prototype forecasts national demand across six store clusters for the first eight weeks after launch.")
    st.write("CatBoost and LightGBM each estimate weekly demand. Their estimates are averaged and calibrated using complete eight-week scenarios from earlier launches. Purchase quantities use the distribution of the scenario totals.")
    st.write("Coverage was 78.11% across 338 historical products. The target for the weekly interval is 80%. The data and the cost examples are synthetic.")
    st.link_button("GitHub repository", "https://github.com/sidnim12/rt04")
    st.stop()

if page == "Review queue":
    st.header("Ten products to review")
    st.write("These products have the widest eight-week demand ranges in units. Check the demand range and cost assumptions before finalizing each order.")
    st.dataframe(exports["review"][["sku_id", "name", "buy_1_1", "unseen", "reason"]].rename(
        columns={"sku_id": "SKU", "name": "Product", "buy_1_1": "Balanced buy", "unseen": "Unfamiliar attribute", "reason": "Why review"}
    ), hide_index=True)
    st.stop()

sku = st.selectbox("Product", orders.index, format_func=lambda key: f"{orders.at[key, 'name']} · {key}")
item = orders.loc[sku]
policy = st.selectbox("Cost of missing a sale vs holding a leftover unit", list(POLICIES))
suffix = POLICIES[policy]
quantity = int(item[f"buy_{suffix}"])
left, middle, right = st.columns(3)
left.metric("Recommended initial buy", f"{quantity:,} units")
middle.metric("Median eight-week demand", f"{item['median']:,.0f} units")
right.metric("Central eight-week range", f"{item['low']:,.0f}–{item['high']:,.0f} units")
st.caption(
    f"Expected loss under this policy is {item[f'expected_loss_{suffix}']:,.0f} illustrative cost units. "
    "Cost choices use five precomputed policies and leave the demand forecast fixed."
)
if item["unseen"]:
    st.warning("The product has a material or colour absent from the training catalogue.")

weekly = exports["incoming"].loc[lambda df: df.sku_id.eq(sku)].sort_values("week_number")
st.subheader("Weekly national demand")
st.write("P50 is the median estimate. P10 and P90 bracket the central 80% forecast range for each week.")
st.line_chart(weekly.set_index("week_number")[["p10", "p50", "p90"]], x_label="Week since launch", y_label="Units")
st.download_button("Download national forecast CSV", exports["incoming"].to_csv(index=False),
                   file_name="R4_predictions.csv", mime="text/csv")

with st.expander("What drove the forecast?"):
    st.write("The table shows the strongest signed input for each model before the blend is calibrated. A positive effect raises the component estimate relative to its model baseline.")
    drivers = exports["drivers"].loc[lambda df: df.sku_id.eq(sku)]
    cols = ["week_number", "catboost_top_field", "catboost_log_effect", "lightgbm_top_field", "lightgbm_log_effect"]
    st.dataframe(drivers[cols].rename(columns={
        "week_number": "Week", "catboost_top_field": "CatBoost input", "catboost_log_effect": "CatBoost effect (log scale)",
        "lightgbm_top_field": "LightGBM input", "lightgbm_log_effect": "LightGBM effect (log scale)"
    }), hide_index=True)

if suffix == "1_1":
    with st.expander("Regional allocation for the balanced buy"):
        st.write("The six quantities divide the national order using historical demand shares for this product type.")
        allocation = exports["allocation"].loc[lambda df: df.sku_id.eq(sku), ["cluster_id", "buy_qty"]]
        st.dataframe(allocation.rename(columns={"cluster_id": "Cluster", "buy_qty": "Units"}), hide_index=True)
