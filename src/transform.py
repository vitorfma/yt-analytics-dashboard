import re

import pandas as pd

from database import BASE_DIR, DB_PATH, get_connection

DEMO_DATA_PATH = BASE_DIR / "demo_data" / "videos.csv"


def parse_duration(iso_duration):
    match = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso_duration or "")
    if not match:
        return 0
    hours, minutes, seconds = (int(part) if part else 0 for part in match.groups())
    return hours * 3600 + minutes * 60 + seconds


def load_latest_stats():
    if not DB_PATH.exists():
        return pd.read_csv(DEMO_DATA_PATH)

    query = """
        SELECT v.video_id, v.title, v.published_at, v.duration,
               s.view_count, s.like_count, s.comment_count, s.collected_at
        FROM videos v
        JOIN video_stats s ON s.video_id = v.video_id
        WHERE s.collected_at = (
            SELECT MAX(collected_at) FROM video_stats WHERE video_id = v.video_id
        )
    """
    connection = get_connection()
    df = pd.read_sql_query(query, connection)
    connection.close()
    return df


def add_metrics(df):
    df = df.copy()
    df["published_at"] = pd.to_datetime(df["published_at"])
    published_local = df["published_at"].dt.tz_convert("America/Sao_Paulo")

    df["duration_seconds"] = df["duration"].apply(parse_duration)
    df["is_short"] = df["duration_seconds"] <= 180
    df["weekday"] = published_local.dt.day_name()
    df["hour"] = published_local.dt.hour

    views = df["view_count"].where(df["view_count"] > 0)
    df["engagement_rate"] = (df["like_count"] + df["comment_count"]) / views

    now = pd.Timestamp.now(tz="UTC")
    df["days_since_published"] = (now - df["published_at"]).dt.days.clip(lower=1)
    df["views_per_day"] = df["view_count"] / df["days_since_published"]
    return df


if __name__ == "__main__":
    df = add_metrics(load_latest_stats())
    df = df[df["duration_seconds"] > 0]

    columns = ["title", "duration_seconds", "view_count", "engagement_rate", "views_per_day"]
    print(df[columns].head(10))

    print()
    print("Median views by weekday:")
    print(df.groupby("weekday")["view_count"].median().sort_values(ascending=False))

    print()
    print("Median views per day, shorts vs long videos:")
    print(df.groupby("is_short")["views_per_day"].median().round(1))