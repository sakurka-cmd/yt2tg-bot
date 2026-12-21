#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Backfill a list of YouTube IDs through the yt2tg pipeline (download + VideoHost upload).

Runs alongside the bot: uses a separate TMP dir and reserves each id in
processed_videos early so the scheduler does not download it again.

Usage:  ./venv/bin/python backfill_ids.py [id ...]
"""
import asyncio
import os
import sys

sys.path.insert(0, "/opt/yt2tg-bot")
os.chdir("/opt/yt2tg-bot")

from bot import database as db
from bot import downloader as dl
from bot import uploader as up
from bot.downloader import (get_video_info, download_video, download_subtitles,
                            probe_duration, cleanup_file, clean_handle)
from bot.uploader import upload_video, find_or_create_playlist, sort_playlist, video_exists

IDS_DEFAULT = [
    "xqI267dSOOo", "_8HILigkpn4", "D0mjxtHAXrs", "hT1hoXjb50o", "euUg8HL1lwo",
    "mStMKx7d1K4", "HUEOQaGNZPQ", "THkG9qZBbkA", "TG-ZdoK5_As", "xexNipq5Fn8",
    "UPOt1aT7eyE", "8F4yNy9qf9U", "zDuXpuY0SDM", "vqyJKUahMAE", "1qNRZscai0k",
    "ObUjTsO70Xg", "FwnBPOrWAaY", "ydY9GMfF2U0", "AwRMXPlSgDs",
]
QUALITY = "720"
TMP = "/tmp/yt2tg_backfill"
SENTINELS = ("TOO_LARGE", "PERMANENT_FAIL", "NO_SPACE", "AUTH_REQUIRED",
             "DUPLICATE", "CANCELLED", "AGE_RESTRICTED")


def log(*a):
    print(*a, flush=True)


async def process(i, ytid):
    try:
        existing = await db.get_processed_video(ytid)
        if existing and existing.get("videohost_id"):
            log(f"[{i}] {ytid}: уже загружено (vh={existing['videohost_id']}) — пропуск")
            return
        url = f"https://www.youtube.com/watch?v={ytid}"
        info = await get_video_info(url)
        if not info:
            log(f"[{i}] {ytid}: не удалось получить info — пропуск")
            return
        ls = (info.get("live_status") or "").lower()
        if info.get("is_live") or ls in ("is_live", "is_upcoming", "post_live"):
            log(f"[{i}] {ytid}: live/upcoming ({ls}) — пропуск")
            return
        title = info.get("title") or ytid
        ch_id = info.get("channel_id") or ""

        # reserve early so the scheduler doesn't pick the same id
        await db.mark_video_processed(ytid, None, title, QUALITY, "")

        playlist_id = ""
        sub = await db.find_subscription_by_youtube_channel_id(ch_id) if ch_id else None
        if sub:
            playlist_id = sub.get("playlist_id") or ""
        if not playlist_id:
            handle = (clean_handle(info.get("uploader_id")) or
                      clean_handle(info.get("uploader_url")) or
                      info.get("uploader") or "YouTube")
            pl = await find_or_create_playlist(handle)
            playlist_id = (pl or {}).get("id", "")

        log(f"[{i}] {ytid}: качаю '{title}' (playlist={playlist_id or '-'})")
        path = await download_video(url, QUALITY,
                                    meta={"title": title, "user_id": 0, "source": "backfill"})
        if not path or path in SENTINELS:
            log(f"[{i}] {ytid}: скачивание не удалось ({path})")
            await db.unmark_video_processed(ytid)
            return

        # bot may have finished the same id meanwhile — avoid duplicate upload
        again = await db.get_processed_video(ytid)
        if again and again.get("videohost_id"):
            log(f"[{i}] {ytid}: уже загружено ботом — пропуск")
            cleanup_file(path)
            return

        subtitles = await download_subtitles(url, ytid) if ytid else []
        dur = (info.get("duration") if info else None) or probe_duration(path)
        res = await upload_video(path, title, playlist_id or None,
                                 published_at=info.get("upload_date", "") or "",
                                 thumbnail_url=info.get("thumbnail", "") or "",
                                 youtube_id=ytid,
                                 subtitles=subtitles,
                                 duration=dur)
        cleanup_file(path)
        for _sub in subtitles:
            cleanup_file(_sub.get("path", ""))

        vh = (res or {}).get("id", "")
        if vh:
            if playlist_id:
                await sort_playlist(playlist_id)
            await db.mark_video_processed(ytid, None, title, QUALITY, vh)
            log(f"[{i}] {ytid}: загружено {vh}")
        else:
            log(f"[{i}] {ytid}: ошибка загрузки на VideoHost")
            await db.unmark_video_processed(ytid)
    except Exception as e:
        log(f"[{i}] {ytid}: ОШИБКА {e!r}")
        try:
            await db.unmark_video_processed(ytid)
        except Exception:
            pass


async def main():
    ids = sys.argv[1:] or IDS_DEFAULT
    os.makedirs(TMP, exist_ok=True)
    dl.TMP_DIR = TMP  # do not touch the running bot's /tmp/yt2tg
    await db.init_db()
    log(f"backfill: {len(ids)} ids")
    for i, ytid in enumerate(ids, 1):
        await process(i, ytid)
    log("BACKFILL DONE")


if __name__ == "__main__":
    asyncio.run(main())
