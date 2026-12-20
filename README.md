# 🎥 YouTube Transcript RAG Q&A

A Retrieval-Augmented Generation (RAG) system that lets you paste any
YouTube video link and ask natural-language questions about its content.
Answers are grounded in the actual transcript — not the model's general
knowledge — using semantic search over embedded transcript chunks.

## How it works

1. **Transcript extraction** — `youtube-transcript-api` pulls the captions
   for the video.
2. **Chunking** — the transcript is split into ~1000-character overlapping
   chunks so retrieval can be precise.
3. **Embedding** — each chunk is converted into a vector using a local
   Sentence-Transformers model (`all-MiniLM-L6-v2`) — free, no API key.
4. **Vector storage** — chunks are indexed in **FAISS** for fast semantic
   similarity search.
5. **Retrieval** — when you ask a question, it's embedded too, and the
   4 most similar chunks are pulled from FAISS.
6. **Generation** — those chunks + your question are sent to an LLM
   (Groq's free `openai/gpt-oss-20b`), which is instructed to answer
   *only* from that context.

```
YouTube URL → Transcript → Chunk → Embed → FAISS Index
                                                  ↓
Question → Embed → Similarity Search → Top-K Chunks → LLM → Answer
```

## Tech stack

- Python 3.10+
- FastAPI (backend)
- LangChain (orchestration)
- FAISS (vector search)
- Sentence-Transformers (embeddings)
- Groq API (LLM, free tier)
- HTML / CSS / JS (frontend, no framework)

## Setup

### 1. Clone and enter the project
```bash
git clone https://github.com/YOUR_USERNAME/youtube-transcript-rag.git
cd youtube-transcript-rag
```

### 2. Create a virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Get a free Groq API key
Go to https://console.groq.com/keys, sign up, and create a key.
Groq has a generous free tier and is much faster than most alternatives.

### 5. Set up your environment variable
Copy `.env.example` to `.env` and paste your key in:
```bash
cp .env.example .env        # Mac/Linux
copy .env.example .env      # Windows
```
Then edit `.env` so it looks like:
```
GROQ_API_KEY=gsk_your_real_key_here
```

### 6. Run the app
```bash
uvicorn main:app --reload
```
Open your browser to **http://127.0.0.1:8000**

### 7. Use it
- Paste a YouTube video URL (must have captions/subtitles enabled)
- Type a question about the video
- Press Enter or click Send

## Project structure
```
youtube-transcript-rag/
├─ frontend/
│  ├─ index.html
│  ├─ style.css
│  └─ script.js
├─ utils/
│  ├─ youtube_utils.py     # video ID extraction + transcript fetching
│  └─ qa_pipeline.py       # chunking, embeddings, FAISS, LLM generation
├─ main.py                 # FastAPI app
├─ requirements.txt
├─ .env.example
└─ .gitignore
```

## Notes / limitations

- Only works on videos that have captions available (auto-generated
  captions work too).
- The FAISS index is cached in memory per video for the life of the
  server process — restarting the server clears the cache.
- Free Groq tier has rate limits; if you hit them, wait a minute and retry.

## Possible future improvements

- Persist FAISS indexes to disk so they survive restarts
- Show which transcript chunks were used as sources in the UI
- Add timestamp links back to the exact moment in the video
- Deploy to Render / Railway / Hugging Face Spaces for a live demo link
