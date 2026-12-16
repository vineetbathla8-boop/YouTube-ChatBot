import os
from pathlib import Path
from dotenv import load_dotenv


# Project root

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


# API Configuration

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


# Data Directories

DATA_DIR = BASE_DIR / "data"

TRANSCRIPT_DIR = DATA_DIR / "transcripts"

CHUNKS_DIR = DATA_DIR / "chunks"

CHROMA_DIR = DATA_DIR / "chroma_db"

LOG_DIR = BASE_DIR / "logs"


# Embedding Configuration

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

EMBEDDING_DEVICE = "cpu"

EMBEDDING_DIMENSION = 384

EMBEDDING_MAX_TOKENS = 512

QUERY_INSTRUCTION = (
    "Represent this sentence for searching relevant passages: "
)


# Chunking Configuration

CHUNK_SIZE = 1600

CHUNK_OVERLAP = 300


# Vector Database Configuration

COLLECTION_NAME = "youtube_transcripts"

DISTANCE_METRIC = "cosine"


# Retriever Configuration

RETRIEVER_K = 7

RETRIEVER_FETCH_K = 15

RETRIEVER_LAMBDA_MULT = 0.5


# LLM Configuration

LLM_MODEL = "openai/gpt-oss-20b"

LLM_TEMPERATURE = 0.2

LLM_MAX_TOKENS = 1000

LLM_REASONING_EFFORT = "low"

LLM_REASONING_FORMAT = "hidden"


# Memory Configuration

MAX_CONVERSATION_TURNS = 5

MAX_HISTORY_MESSAGES = MAX_CONVERSATION_TURNS * 2


# Transcript Configuration

SUPPORTED_LANGUAGES = ["en"]


# Create Required Directories

for directory in [
    TRANSCRIPT_DIR,
    CHUNKS_DIR,
    CHROMA_DIR,
    LOG_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)

    # =========================
# Flask Configuration
# =========================

FLASK_HOST = "127.0.0.1"

FLASK_PORT = 5000

FLASK_DEBUG = False

MAX_QUESTION_LENGTH = 2000

MAX_REQUEST_SIZE = 16 * 1024