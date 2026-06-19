import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Superstore Dashboard",
    page_icon="📊",
    layout="wide"
)


df = pd.read_csv(
    r"C:\Users\jazee\OneDrive\Project_4.1\Data\superstore_cleaned.csv"
)


df["order_date"] = pd.to_datetime(df["Order Date"])


with st.sidebar.form("filter_form"):

    st.header("Filters")

    region = st.multiselect(
        "Region",
        options=df["Region"].unique(),
        default=df["Region"].unique()
    )

    order_year = df["order_date"].dt.year

    years = st.multiselect(
        "Year",
        options=sorted(order_year.unique()),
        default=sorted(order_year.unique())
    )

    ship_mode = st.multiselect(
        "Ship Mode",
        options=df["Ship Mode"].unique(),
        default=df["Ship Mode"].unique()
    )

    segment = st.multiselect(
        "Segment",
        options=df["Segment"].unique(),
        default=df["Segment"].unique()
    )

    apply_filters = st.form_submit_button("Apply Filters")


if apply_filters:
    filtered = df[
        (df["Region"].isin(region)) &
        (order_year.isin(years)) &
        (df["Ship Mode"].isin(ship_mode)) &
        (df["Segment"].isin(segment))
    ]
else:
    filtered = df



st.title("Superstore Dashboard")


col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Sales",
        f"{filtered['Sales'].sum():,.0f}"
    )

with col2:
    st.metric(
        "Total Profit",
        f"{filtered['Profit'].sum():,.0f}"
    )

with col3:
    
    st.metric(
        "Average Discount",
        f"{filtered['Discount'].mean() * 100:.1f}%"
        
    )

with col4:
    st.metric(
        "Orders",
        filtered["Order ID"].nunique()
    )

tab1, tab2, tab3, tab4 = st.tabs(
    ["Overview", "By Category", "By Region", "Quality Alert"]
)


with tab1:
      with st.expander("show row datas"):
          st.write(df.head(10))

      

      filtered["Order Year"] = filtered["order_date"].dt.year
      filtered["month"] = filtered["order_date"].dt.to_period("M").astype(str)

      monthly_yr = filtered.groupby(
        ["month", "Order Year"]
    )["Sales"].sum().reset_index()

      monthly_yr_fig = px.line(
        monthly_yr,
        x="month",
        y="Sales",
        color="Order Year"
    )

      st.plotly_chart(monthly_yr_fig)

with tab2:
      st.subheader("Sub Category Sales Analysis")

    
      subcategory_sales = filtered.groupby("Sub-Category")["Sales"].sum().reset_index()

      bar_chart = px.bar(
        subcategory_sales,
        x="Sales",
        y="Sub-Category",
        orientation="h"
    )

      st.plotly_chart(bar_chart)

   
      scatter_chart = px.scatter(
        filtered,
        x="Sales",
        y="Profit"
        
    )

      st.plotly_chart(scatter_chart)


with tab3:
     st.subheader("Profit Distribution by Region")

     region_profit = filtered.groupby("Region")["Profit"].sum().reset_index()

     donut_region = px.pie(
        region_profit,
        names="Region",
        values="Profit",
        hole=0.4
    )

     st.plotly_chart(donut_region)

     disc_arr = filtered["Discount"].values
     sales_arr = filtered["Sales"].values
     margin_arr = filtered["Profit"].values

     high_disc_pct = np.percentile(disc_arr, 75)
     high_disc_n = int(np.sum(disc_arr > high_disc_pct))
     z_scores = (
          (sales_arr - np.mean(sales_arr))
          / np.std(sales_arr)
     )

     outlier_n = int(np.sum(np.abs(z_scores) > 2))

     mean_margin = float(np.mean(margin_arr))

with tab4:


    st.subheader("Quality Alerts")
    profit_margin = (
        filtered['Profit'].sum() /
        filtered['Sales'].sum()
    ) * 100
    if profit_margin>20:
        st.success(f"Healthy profit margin {profit_margin}")
    elif profit_margin >10:
        st.warning(f"moderate profit margin{profit_margin}")
    else:
        st.error(f"low profit margin{profit_margin}")
    
    
    st.info(
           f" {high_disc_n} orders above the "
           f"75th-percentile discount"
)


    if outlier_n > 0:
        st.warning(
        f" {outlier_n} sales outliers "
        f"detected (|z| > 2)"
    )
    else:
        st.success("No major outliers detected")

    with st.expander("View Outlier Rows"):
        mask=np.abs(z_scores)>2

    st.dataframe(
        filtered[mask][
        [
            "Order ID",
            "Order Date",
            "Sales",
            "Profit",
            "Region"
        ]    
        ],
        use_container_width=True
    )
st.download_button(
    "Download Filtered Data",
    filtered.to_csv(index=False).encode("utf-8"),
    "filtered_data.csv",
    "text/csv"
)

    
    