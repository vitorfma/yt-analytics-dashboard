-- 1. Top 10 videos by views
SELECT v.title, s.view_count
FROM videos v
JOIN video_stats s ON s.video_id = v.video_id
WHERE s.collected_at = (
    SELECT MAX(collected_at) FROM video_stats WHERE video_id = v.video_id
)
ORDER BY s.view_count DESC
LIMIT 10;

-- 2. Videos published per month (last 12 months)
SELECT substr(published_at, 1, 7) AS month, COUNT(*) AS videos
FROM videos
GROUP BY month
ORDER BY month DESC
LIMIT 12;

-- 3. Best engagement rate (videos with at least 1000 views)
SELECT v.title,
       s.view_count,
       ROUND(1.0 * (s.like_count + s.comment_count) / s.view_count, 4) AS engagement_rate
FROM videos v
JOIN video_stats s ON s.video_id = v.video_id
WHERE s.collected_at = (
    SELECT MAX(collected_at) FROM video_stats WHERE video_id = v.video_id
)
AND s.view_count >= 1000
ORDER BY engagement_rate DESC
LIMIT 10;

-- 4. Total views per collection (growth over time)
SELECT collected_at, SUM(view_count) AS total_views
FROM video_stats
GROUP BY collected_at
ORDER BY collected_at;