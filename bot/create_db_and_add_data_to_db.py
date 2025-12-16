# create_db_and_add_data_to_db.py

import json
import time
from pathlib import Path
import pandas as pd
from sqlalchemy import text
from engine import engine
from sqlalchemy.exc import OperationalError


def wait_for_db(timeout=5):
    for _ in range(timeout):
        try:
            with engine.connect() as conn:
                print("✅ База готова к работе!")
                return
        except OperationalError:
            print("⏳ Ждём готовности базы...")
            time.sleep(1)
    raise RuntimeError("❌ Не удалось подключиться к базе после ожидания")


def create_db_and_add_data_to_db():
    wait_for_db()
    json_path = "videos.json"

    create_tables_sql = """
    CREATE TABLE IF NOT EXISTS videos (
        id UUID PRIMARY KEY,
        creator_id UUID NOT NULL,
        video_created_at TIMESTAMP NOT NULL,
        views_count BIGINT NOT NULL,
        likes_count BIGINT NOT NULL,
        comments_count BIGINT NOT NULL,
        reports_count BIGINT NOT NULL,
        created_at TIMESTAMP,
        updated_at TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS video_snapshots (
        id UUID PRIMARY KEY,
        video_id UUID NOT NULL REFERENCES videos(id),
        views_count BIGINT NOT NULL,
        likes_count BIGINT NOT NULL,
        comments_count BIGINT NOT NULL,
        reports_count BIGINT NOT NULL,
        delta_views_count BIGINT NOT NULL,
        delta_likes_count BIGINT NOT NULL,
        delta_comments_count BIGINT NOT NULL,
        delta_reports_count BIGINT NOT NULL,
        created_at TIMESTAMP NOT NULL,
        updated_at TIMESTAMP
    );

    CREATE INDEX IF NOT EXISTS idx_videos_created_at
        ON videos(video_created_at);

    CREATE INDEX IF NOT EXISTS idx_snapshots_created_at
        ON video_snapshots(created_at);

    CREATE INDEX IF NOT EXISTS idx_snapshots_video_id
        ON video_snapshots(video_id);
    """

    with engine.begin() as conn:
        conn.execute(text(create_tables_sql))
        print("✅ Таблицы созданы (или уже существовали)")


    with open(json_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)


    data = raw_data["videos"]

    videos_list = []
    snapshots_list = []

    for video in data:
        videos_list.append({
            "id": video["id"],
            "creator_id": video["creator_id"],
            "video_created_at": video["video_created_at"],
            "views_count": video["views_count"],
            "likes_count": video["likes_count"],
            "comments_count": video["comments_count"],
            "reports_count": video["reports_count"],
            "created_at": video.get("created_at"),
            "updated_at": video.get("updated_at")
        })

        for snapshot in video.get("snapshots", []):
            snapshots_list.append({
                "id": snapshot["id"],
                "video_id": video["id"],
                "views_count": snapshot["views_count"],
                "likes_count": snapshot["likes_count"],
                "comments_count": snapshot["comments_count"],
                "reports_count": snapshot["reports_count"],
                "delta_views_count": snapshot["delta_views_count"],
                "delta_likes_count": snapshot["delta_likes_count"],
                "delta_comments_count": snapshot["delta_comments_count"],
                "delta_reports_count": snapshot["delta_reports_count"],
                "created_at": snapshot["created_at"],
                "updated_at": snapshot["updated_at"]
            })

    videos_df = pd.DataFrame(videos_list)
    snapshots_df = pd.DataFrame(snapshots_list)

    with engine.begin() as conn:
        existing_ids = set(conn.execute(text("SELECT id FROM videos")).scalars())
        videos_df = videos_df[~videos_df['id'].isin(existing_ids)]

        existing_snapshot_ids = set(conn.execute(text("SELECT id FROM video_snapshots")).scalars())
        snapshots_df = snapshots_df[~snapshots_df['id'].isin(existing_snapshot_ids)]

        videos_df.to_sql("videos", conn, if_exists="append", index=False)
        snapshots_df.to_sql("video_snapshots", conn, if_exists="append", index=False)



    print(f"✅ Данные загружены: {len(videos_df)} видео и {len(snapshots_df)} снапшотов")
