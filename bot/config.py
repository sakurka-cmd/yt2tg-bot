"""Configuration from environment variables."""

import os
from dotenv import load_dotenv

load_dotenv()

# Telegram
TG_BOT_TOKEN: str = os.environ["TG_BOT_TOKEN"]
ADMIN_IDS: list[int] = [int(x) for x in os.environ.get("ADMIN_IDS", "").split(",") if x.strip()]

# VideoHost
VIDEOHOST_URL: str = os.environ.get("VIDEOHOST_URL", "http://127.0.0.1:3002")
VIDEOHOST_TOKEN: str = os.environ.get("VIDEOHOST_TOKEN", "")

# Database
DATABASE_URL: str = os.environ.get("DATABASE_URL", "data/yt2tg_bot.db")

# Downloader
CHECK_INTERVAL: int = int(os.environ.get("CHECK_INTERVAL", "3600"))
TMP_DIR: str = os.environ.get("TMP_DIR", "/tmp/yt2tg")
# Max file size for yt-dlp downloads. Accepts human-readable values like "2G",
# "500M", "100K", or a bare byte count. "0" = no limit.
# yt-dlp's --max-filesize aborts downloads that exceed this size, preventing
# the 10 GB VPS1 disk from filling up on long videos (e.g. a 7-hour 720p
# stream is ~6 GB — way too big for this VPS).
MAX_FILE_SIZE: str = os.environ.get("MAX_FILE_SIZE", "2G")
LOG_LEVEL: str = os.environ.get("LOG_LEVEL", "INFO")

# Timeouts (seconds)
DOWNLOAD_TIMEOUT: int = int(os.environ.get("DOWNLOAD_TIMEOUT", "3600"))  # 1 hour
UPLOAD_TIMEOUT: int = int(os.environ.get("UPLOAD_TIMEOUT", "1800"))      # 30 minutes
REQUEST_TIMEOUT: int = int(os.environ.get("REQUEST_TIMEOUT", "30"))        # 30 seconds
RSS_TIMEOUT: int = int(os.environ.get("RSS_TIMEOUT", "15"))               # 15 seconds

# Path to a Netscape-format cookies.txt exported from a logged-in YouTube
# account (see README section "Cookies / возрастные ограничения").
# Needed for age-restricted videos: YouTube replies
# "Sign in to confirm your age" without authentication no matter which
# player client yt-dlp uses. Empty = no cookies (age-restricted videos
# fail with the AGE_RESTRICTED sentinel and a clear message).
YTDLP_COOKIES: str = os.environ.get("YTDLP_COOKIES", "")
# Long videos (seconds) use cookies as a fallback if YTDLP_COOKIES is available.
# Shorter videos and default operation work without cookies.
LONG_VIDEO_COOKIES_THRESHOLD_SEC: int = int(os.environ.get("LONG_VIDEO_COOKIES_THRESHOLD_SEC", "7200"))
# Download in HTTP ranges/chunks so a stalled connection resumes from the last chunk.
HTTP_CHUNK_SIZE: str = os.environ.get("HTTP_CHUNK_SIZE", "10M")

DEFAULT_QUALITY = "720"

QUALITIES = {
    "480": "bestvideo[height<=480][ext=mp4][vcodec^=avc1]+bestaudio[ext=m4a]/bestvideo[height<=480][vcodec!=none]+bestaudio/best[height<=480][vcodec!=none]",
    "720": "bestvideo[height<=720][ext=mp4][vcodec^=avc1]+bestaudio[ext=m4a]/bestvideo[height<=720][vcodec!=none]+bestaudio/best[height<=720][vcodec!=none]",
    "1080": "bestvideo[height<=1080][ext=mp4][vcodec^=avc1]+bestaudio[ext=m4a]/bestvideo[height<=1080][vcodec!=none]+bestaudio/best[height<=1080][vcodec!=none]",
    "4k": "bestvideo[height<=2160][ext=mp4][vcodec^=avc1]+bestaudio[ext=m4a]/bestvideo[height<=2160][vcodec!=none]+bestaudio/best[height<=2160][vcodec!=none]",
}

QUALITY_LABELS = {"480": "480p", "720": "720p", "1080": "1080p", "4k": "4K"}
