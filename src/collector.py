import os

from dotenv import load_dotenv
from googleapiclient.discovery import build

load_dotenv()
API_KEY = os.getenv("YOUTUBE_API_KEY")

youtube = build("youtube", "v3", developerKey=API_KEY)

request = youtube.channels().list(
    part="snippet,statistics",
    forHandle="pitoexc",
)
response = request.execute()

channel = response["items"][0]
print("Channel:", channel["snippet"]["title"])
print("Subscribers:", channel["statistics"]["subscriberCount"])
print("Videos:", channel["statistics"]["videoCount"])
print("Total views:", channel["statistics"]["viewCount"])