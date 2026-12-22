from database import BASE_DIR
from transform import load_latest_stats

OUTPUT_PATH = BASE_DIR / "demo_data" / "videos.csv"

if __name__ == "__main__":
    OUTPUT_PATH.parent.mkdir(exist_ok=True)
    df = load_latest_stats()
    df.to_csv(OUTPUT_PATH, index=False)
    print("Saved", len(df), "videos to", OUTPUT_PATH)