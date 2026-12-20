"""
youtube_utils.py
-----------------
Small helper functions that deal with YouTube itself:
1. Pulling the 11-character video ID out of any YouTube URL format.
2. Downloading the transcript (captions) for that video.

No AI happens in this file — it's pure "get the raw text" plumbing.
"""

import re
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
)


def extract_video_id(url: str) -> str | None:
    """
    Pulls the video ID out of common YouTube URL formats, e.g.:
      - https://www.youtube.com/watch?v=dQw4w9WgXcQ
      - https://youtu.be/dQw4w9WgXcQ
      - https://www.youtube.com/embed/dQw4w9WgXcQ
      - https://www.youtube.com/shorts/dQw4w9WgXcQ

    Returns None if no valid ID pattern is found.
    """
    if not url:
        return None

    patterns = [
        r"(?:v=|\/)([0-9A-Za-z_-]{11}).*",   # watch?v=... or /embed/...
        r"youtu\.be\/([0-9A-Za-z_-]{11})",   # youtu.be short links
        r"shorts\/([0-9A-Za-z_-]{11})",      # shorts
    ]

    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)

    return None


def fetch_transcript(video_id: str) -> str:
    """
    Fetches the transcript for a given video ID and returns it as one
    plain-text string (timestamps stripped, just the spoken words joined
    together). Raises a clear exception if no transcript is available.
    """
    try:
        ytt_api = YouTubeTranscriptApi()
        fetched_transcript = ytt_api.fetch(video_id)
    except TranscriptsDisabled:
        raise Exception("Transcripts are disabled for this video.")
    except NoTranscriptFound:
        raise Exception("No transcript found for this video (maybe it's not in English).")
    except VideoUnavailable:
        raise Exception("This video is unavailable or private.")
    except Exception as e:
        raise Exception(f"Could not fetch transcript: {e}")

    full_text = " ".join(snippet.text for snippet in fetched_transcript)
    return full_text