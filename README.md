# YouTube Analytics Dashboard

A data pipeline and dashboard that collects video data from the YouTube Data API, stores it in SQLite, and answers practical questions for content creators: which videos perform best, when to post, and whether Shorts or long videos work better.

I built it to analyze my own gaming channel (@pitoexc, 16K+ subscribers, 340+ videos).

![Dashboard overview](docs/images/dashboard.png)

## What it does

- Collects every video from a channel (title, publish date, duration, views, likes, comments)
- Stores each collection as a snapshot, so growth can be tracked over time
- Calculates metrics with pandas: engagement rate, views per day, Shorts vs. long videos
- Shows an interactive dashboard with filters by video type and publish date

![Shorts filter](docs/images/shorts-filter.png)

## Tech stack

- **Python** (pandas, google-api-python-client, python-dotenv)
- **SQLite** and SQL for storage and analysis
- **Streamlit** for the dashboard
- **pytest** for unit tests
- **Git/GitHub** for version control

## Project structure

```
├── app/dashboard.py        # Streamlit dashboard
├── src/
│   ├── collector.py        # YouTube API collection
│   ├── database.py         # SQLite connection and storage
│   ├── transform.py        # pandas cleaning and metrics
│   └── run_queries.py      # runs the SQL analysis queries
├── sql/
│   ├── schema.sql          # table definitions
│   └── queries.sql         # analysis queries
├── tests/                  # pytest unit tests
└── requirements.txt
```

## How it works

1. `collector.py` finds the channel's uploads playlist and reads it page by page
2. It fetches details for each video in batches of 50 (to save API quota)
3. `database.py` saves static data in `videos` and a new row in `video_stats` on every run
4. `transform.py` reads the latest snapshot and adds the metrics
5. `dashboard.py` displays everything with filters

## Getting started

1. Clone the repository

   ```
   git clone https://github.com/vitorfma/yt-analytics-dashboard.git
   cd yt-analytics-dashboard
   ```

2. Create and activate a virtual environment, then install dependencies

   ```
   python -m venv venv
   venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Create a YouTube Data API v3 key in the Google Cloud Console and save it in a `.env` file

   ```
   YOUTUBE_API_KEY=your-key-here
   ```

4. Collect the data and open the dashboard

   ```
   python src\collector.py
   streamlit run app\dashboard.py
   ```

To use another channel, change the handle in the `__main__` block of `src/collector.py`.

## Tests

```
python -m pytest
```

## What I learned

- Working with a paginated REST API and managing API quota
- Modeling data in SQL so history is kept (static data vs. snapshots)
- Why the median is better than the mean for skewed data such as video views
- Keeping secrets out of version control with `.env` and `.gitignore`
- Structuring a Python project into separate modules, with tests

## Next steps

- Public demo deployment
- YouTube Analytics API integration (retention and CTR)
- Scheduled automatic collection