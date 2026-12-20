"""
qa_pipeline.py
--------------
This is the actual RAG (Retrieval-Augmented Generation) engine.

Pipeline for a video the first time we see it:
    transcript text -> split into chunks -> embed each chunk -> store in FAISS

Pipeline for every question:
    question -> embed question -> find top-k most similar chunks in FAISS
             -> stuff those chunks into a prompt -> ask the LLM -> return answer

We cache one FAISS index per video_id in memory (a simple dict) so that
asking multiple questions about the same video doesn't re-embed the whole
transcript every time.
"""

import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate

# ---------------------------------------------------------------------
# 1. Embedding model — runs locally, free, no API key needed.
#    Loaded once at import time so it isn't reloaded on every request.
# ---------------------------------------------------------------------
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# ---------------------------------------------------------------------
# 2. In-memory cache: {video_id: FAISS vectorstore}
#    In a production app you'd persist this to disk or a real vector DB,
#    but for a portfolio project an in-memory dict is perfectly fine.
# ---------------------------------------------------------------------
_VECTORSTORE_CACHE: dict[str, FAISS] = {}

# ---------------------------------------------------------------------
# 3. Prompt template — this single instruction is what makes the answers
#    "grounded" in the video instead of the model hallucinating from its
#    own general knowledge.
# ---------------------------------------------------------------------
PROMPT_TEMPLATE = PromptTemplate(
    template="""You are a helpful assistant answering questions about a YouTube video.
Use ONLY the transcript context below to answer. If the answer is not contained
in the context, say "I couldn't find that in the video" — do not make anything up.

Context from the video transcript:
{context}

Question: {question}

Answer clearly and concisely:""",
    input_variables=["context", "question"],
)


def _build_vectorstore(transcript: str) -> FAISS:
    """Chunks the transcript and embeds it into a new FAISS index."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )
    chunks = splitter.create_documents([transcript])
    vectorstore = FAISS.from_documents(chunks, embeddings)
    return vectorstore


def _get_or_create_vectorstore(transcript: str, video_id: str) -> FAISS:
    """Returns the cached vectorstore for this video, building it if needed."""
    if video_id not in _VECTORSTORE_CACHE:
        _VECTORSTORE_CACHE[video_id] = _build_vectorstore(transcript)
    return _VECTORSTORE_CACHE[video_id]


def get_answer(transcript: str, question: str, video_id: str) -> str:
    """
    Main entry point used by main.py.
    Retrieves the most relevant transcript chunks for `question` and asks
    the LLM to answer using only that context.
    """
    vectorstore = _get_or_create_vectorstore(transcript, video_id)

    # Retrieve the 4 most semantically similar chunks to the question.
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
    relevant_docs = retriever.invoke(question)
    context = "\n\n".join(doc.page_content for doc in relevant_docs)

    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0,
        groq_api_key=os.environ.get("GROQ_API_KEY"),
    )

    prompt = PROMPT_TEMPLATE.format(context=context, question=question)
    response = llm.invoke(prompt)

    return response.content
