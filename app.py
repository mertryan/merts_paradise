```python
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(layout="wide")
st.title("Provisional Natality Data Dashboard")
st.subheader("Birth Analysis by State and Gender")

try:
    df = pd.read_csv("Provisional_Natality_2025_CDC.csv")
except FileNotFoundError:
    st.error("Dataset file not found in repository.")
    st.stop()

df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

required_fields = ["state_of_residence", "month", "sex_of_infant", "births"]
missing = [f for f in required_fields if f not in df.columns]
if missing:
    st.error(f"Missing required fields: {missing}")
    st.write(df.columns)
    st.stop()

df["births"] = pd.to_numeric(df["births"], errors="coerce")
df = df.dropna(subset=["births"])

all_states = sorted(df["state_of_residence"].dropna().unique().tolist())
if "month_code" in df.columns:
    month_order = (
        df[["month", "month_code"]]
        .drop_duplicates()
        .sort_values("month_code")["month"]
        .tolist()
    )
else:
    month_order = sorted(df["month"].dropna().unique().tolist())
all_genders = sorted(df["sex_of_infant"].dropna().unique().tolist())

selected_states = st.sidebar.multiselect("State", options=["All"] + all_states, default=["All"])
selected_months = st.sidebar.multiselect("Month", options=["All"] + month_order, default=["All"])
selected_genders = st.sidebar.multiselect("Gender", options=["All"] + all_genders, default=["All"])

filtered = df.copy()
if "All" not in selected_states and selected_states:
    filtered = filtered[filtered["state_of_residence"].isin(selected_states)]
if "All" not in selected_months and selected_months:
    filtered = filtered[filtered["month"].isin(selected_months)]
if "All" not in selected_genders and selected_genders:
    filtered = filtered[filtered["sex_of_infant"].isin(selected_genders)]

if filtered.empty:
    st.warning("No data matches the selected filters.")
    st.stop()

agg = (
    filtered.groupby(["state_of_residence", "sex_of_infant"], as_index=False)["births"]
    .sum()
    .sort_values("state_of_residence")
)

fig = px.bar(
    agg,
    x="state_of_residence",
    y="births",
    color="sex_of_infant",
    title="Total Births by State and Gender",
    labels={
        "state_of_residence": "State",
        "births": "Total Births",
        "sex_of_infant": "Gender",
    },
    barmode="group",
)
fig.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    legend_title_text="Gender",
    xaxis_tickangle=-45,
    xaxis_title="State",
    yaxis_title="Total Births",
)
st.plotly_chart(fig, use_container_width=True)

st.dataframe(filtered.reset_index(drop=True))
```
