"""
main.py
-------
FastAPI backend. Exposes one endpoint, /youtube_qa, that the frontend
calls with a YouTube URL + a question, and returns a grounded answer.

Run with:  uvicorn main:app --reload
"""

import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from utils.youtube_utils import extract_video_id, fetch_transcript
from utils.qa_pipeline import get_answer

load_dotenv()  # reads GROQ_API_KEY from .env

app = FastAPI(title="YouTube Transcript RAG Q&A")

# Allow the frontend (served separately or from /static) to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class YouTubeQuery(BaseModel):
    url: str
    question: str


@app.post("/youtube_qa")
async def youtube_qa(query: YouTubeQuery):
    """Main RAG endpoint: extract transcript -> retrieve -> generate answer."""
    video_id = extract_video_id(query.url)
    if not video_id:
        raise HTTPException(status_code=400, detail="Invalid YouTube URL.")

    try:
        transcript = fetch_transcript(video_id)
        if not transcript:
            raise HTTPException(status_code=404, detail="No transcript found.")

        answer = get_answer(transcript, query.question, video_id)
        return {"video_id": video_id, "question": query.question, "answer": answer}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ---------------------------------------------------------------------
# Serve the simple HTML/CSS/JS frontend from the same FastAPI app so the
# whole thing runs with a single `uvicorn` command.
# ---------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/")
def home():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))
