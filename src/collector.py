import os

from dotenv import load_dotenv
from googleapiclient.discovery import build

from database import create_tables, get_connection, save_videos

load_dotenv()
API_KEY = os.getenv("YOUTUBE_API_KEY")

youtube = build("youtube", "v3", developerKey=API_KEY)


def get_channel(handle):
    response = youtube.channels().list(
        part="snippet,statistics,contentDetails",
        forHandle=handle,
    ).execute()
    return response["items"][0]


def get_video_ids(uploads_playlist_id):
    video_ids = []
    next_page_token = None

    while True:
        response = youtube.playlistItems().list(
            part="contentDetails",
            playlistId=uploads_playlist_id,
            maxResults=50,
            pageToken=next_page_token,
        ).execute()

        for item in response["items"]:
            video_ids.append(item["contentDetails"]["videoId"])

        next_page_token = response.get("nextPageToken")
        if next_page_token is None:
            break

    return video_ids


def get_video_details(video_ids):
    videos = []

    for i in range(0, len(video_ids), 50):
        batch = video_ids[i:i + 50]
        response = youtube.videos().list(
            part="snippet,contentDetails,statistics",
            id=",".join(batch),
        ).execute()

        for item in response["items"]:
            stats = item["statistics"]
            videos.append({
                "video_id": item["id"],
                "title": item["snippet"]["title"],
                "published_at": item["snippet"]["publishedAt"],
                "duration": item["contentDetails"]["duration"],
                "view_count": int(stats.get("viewCount", 0)),
                "like_count": int(stats.get("likeCount", 0)),
                "comment_count": int(stats.get("commentCount", 0)),
            })

    return videos


if __name__ == "__main__":
    channel = get_channel("pitoexc")
    print("Channel:", channel["snippet"]["title"])

    uploads_id = channel["contentDetails"]["relatedPlaylists"]["uploads"]
    video_ids = get_video_ids(uploads_id)
    print("Videos found:", len(video_ids))

    videos = get_video_details(video_ids)

    connection = get_connection()
    create_tables(connection)
    save_videos(connection, videos)
    connection.close()

    print("Saved", len(videos), "videos to the database")