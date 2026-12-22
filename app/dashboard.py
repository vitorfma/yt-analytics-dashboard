import sys
from pathlib import Path

import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))

from database import DB_PATH
from transform import add_metrics, load_latest_stats

st.set_page_config(page_title="YouTube Analytics Dashboard", layout="wide")

WEEKDAY_LABELS = {
    "Monday": "1 Mon",
    "Tuesday": "2 Tue",
    "Wednesday": "3 Wed",
    "Thursday": "4 Thu",
    "Friday": "5 Fri",
    "Saturday": "6 Sat",
    "Sunday": "7 Sun",
}


@st.cache_data(ttl=600)
def load_data():
    df = add_metrics(load_latest_stats())
    return df[df["duration_seconds"] > 0]


df = load_data()

st.title("YouTube Analytics Dashboard")
st.caption("Channel: @pitoexc | Data collected with the YouTube Data API")

if not DB_PATH.exists():
    st.info("Showing a demo snapshot of the channel data.")

# Sidebar filters
st.sidebar.header("Filters")
video_type = st.sidebar.radio("Video type", ["All", "Shorts", "Long videos"])

min_date = df["published_at"].min().date()
max_date = df["published_at"].max().date()
date_range = st.sidebar.date_input(
    "Published between",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

filtered = df.copy()
if video_type == "Shorts":
    filtered = filtered[filtered["is_short"]]
elif video_type == "Long videos":
    filtered = filtered[~filtered["is_short"]]

if len(date_range) == 2:
    start, end = date_range
    dates = filtered["published_at"].dt.date
    filtered = filtered[(dates >= start) & (dates <= end)]

if filtered.empty:
    st.warning("No videos match the selected filters.")
    st.stop()

# KPIs
col1, col2, col3, col4 = st.columns(4)
col1.metric("Videos", f"{len(filtered):,}")
col2.metric("Total views", f"{filtered['view_count'].sum():,}")
col3.metric("Median views", f"{int(filtered['view_count'].median()):,}")
col4.metric("Median engagement", f"{filtered['engagement_rate'].median():.2%}")

# Charts
left, right = st.columns(2)

with left:
    st.subheader("Top 10 videos by views")
    top10 = filtered.nlargest(10, "view_count")
    st.bar_chart(top10, x="title", y="view_count")

with right:
    st.subheader("Median views by weekday")
    by_weekday = (
        filtered.assign(day=filtered["weekday"].map(WEEKDAY_LABELS))
        .groupby("day")["view_count"]
        .median()
    )
    st.bar_chart(by_weekday)

left, right = st.columns(2)

with left:
    st.subheader("Videos published per month")
    monthly = filtered.groupby(filtered["published_at"].dt.strftime("%Y-%m")).size()
    st.bar_chart(monthly)

with right:
    st.subheader("Duration vs views")
    st.scatter_chart(filtered, x="duration_seconds", y="view_count")

# Data table
st.subheader("All videos")
table_columns = [
    "title",
    "published_at",
    "duration_seconds",
    "view_count",
    "like_count",
    "comment_count",
    "engagement_rate",
]
st.dataframe(filtered[table_columns].sort_values("view_count", ascending=False))