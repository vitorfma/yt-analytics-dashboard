import sqlite3
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "youtube.db"
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"


def get_connection():
    DB_PATH.parent.mkdir(exist_ok=True)
    return sqlite3.connect(DB_PATH)


def create_tables(connection):
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    connection.executescript(schema)


def save_videos(connection, videos):
    collected_at = datetime.now(timezone.utc).isoformat()

    for video in videos:
        connection.execute(
            """
            INSERT INTO videos (video_id, title, published_at, duration)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(video_id) DO UPDATE SET title = excluded.title
            """,
            (video["video_id"], video["title"], video["published_at"], video["duration"]),
        )
        connection.execute(
            """
            INSERT INTO video_stats (video_id, collected_at, view_count, like_count, comment_count)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                video["video_id"],
                collected_at,
                video["view_count"],
                video["like_count"],
                video["comment_count"],
            ),
        )

    connection.commit()