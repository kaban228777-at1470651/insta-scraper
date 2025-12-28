from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import instaloader

app = FastAPI()

class Reel(BaseModel):
    id: str
    permalink: str
    caption: Optional[str]
    taken_at: datetime

@app.get("/reels", response_model=List[Reel])
def get_reels(username: str, limit: int = 10):
    """
    Пример запроса:
    /reels?username=lexa.sten&limit=5
    """
    L = instaloader.Instaloader(
        download_pictures=False,
        download_videos=False,
        download_video_thumbnails=False,
        download_geotags=False,
        save_metadata=False,
        compress_json=False,
    )

    try:
        profile = instaloader.Profile.from_username(L.context, username)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Cannot load profile: {e}")

    reels: List[Reel] = []

    for post in profile.get_posts():
        if not post.is_video:
            continue

        reels.append(
            Reel(
                id=post.shortcode,
                permalink=f"https://www.instagram.com/reel/{post.shortcode}/",
                caption=post.caption or "",
                taken_at=post.date_utc,
            )
        )

        if len(reels) >= limit:
            break

    return reels


