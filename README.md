# YouTube-RAG-Chatbot

![Development status: planning](https://img.shields.io/badge/status-planning-blue)

A planned web app for asking questions about **one YouTube video at a time** and jumping to the caption that supports each answer.

**Development status.** The project is at the design stage. The folder tree, setup commands, API responses, and milestones below describe the intended implementation. Evaluation results are pending.

## Overview

Finding one explanation in a long lecture often means replaying several sections. A transcript search helps when you remember the speaker’s exact words. This project will use retrieval-augmented generation (RAG) to find passages by meaning, then ask a language model to answer from those passages. Each citation will carry the original video timestamp so the viewer can check the answer in context.

| Use case | Example question | Intended result |
| --- | --- | --- |
| Revisit a lecture | “Why does the lecturer use overlapping chunks?” | A short explanation with a link to the passage where the lecturer gives the reason. |
| Follow a tutorial | “What step comes immediately before the model is trained?” | The step described in the captions and the time to resume playback. |
| Check an interview claim | “Did the guest say how many people joined the pilot?” | The stated number with evidence, or a message that the transcript provides too little information. |

## Planned features for v1

- Accept a YouTube watch, short-link, or Shorts URL and extract its canonical video ID. Start with accessible English captions.
- Preserve caption timing while splitting the transcript into overlapping chunks. Embed each chunk locally and persist it in ChromaDB. Reuse a completed index on repeat submissions.
- Search only the selected video. Use dense similarity search as the baseline and compare maximal marginal relevance (MMR) when the top passages repeat the same text.
- Return a grounded answer with clickable timestamps. When the retrieved captions cannot support an answer, say so and return an empty source list.
- Provide a Flask web interface with indexing feedback, chat history, and same-video follow-up questions. Keep conversational context scoped to the browser session and selected video.

## Architecture

```mermaid
flowchart TD
    subgraph ingest["Index a video"]
        U["YouTube URL"] --> V["Flask video route: validate and extract video ID"]
        V --> T["Fetch timestamped captions"]
        T --> C["Split into chunks and retain time ranges"]
        C --> E["Embed chunks locally"]
    end
    E --> DB[("ChromaDB: vectors, text and timestamps")]
    subgraph ask["Ask about the indexed video"]
        Q["Question and selected video ID"] --> F["Flask chat route"]
        F --> R["Embed query and retrieve within video ID"]
        R --> P["Build prompt with question and retrieved passages"]
        P --> L["Hugging Face hosted model"]
        L --> A["Resolve cited chunk IDs or return insufficient evidence"]
        A --> UI["Browser: answer and timestamp links"]
    end
    DB --> R
```

**Indexing.** Each chunk will carry a stable chunk ID, video ID, caption language, start time, and end time. The ingestion service will mark an index ready only after all chunks are stored. Its reuse key will include the caption track, transcript fingerprint, embedding model revision, and chunk settings so a changed configuration can trigger a rebuild.

**Answering.** The retriever will embed the question with the same model used for indexing. A follow-up can use recent turns to resolve references such as “that step.” The retrieved captions supply the evidence. The model will cite chunk IDs, and Flask will resolve those IDs against the retrieved set and build links from stored timestamps.

## Planned tech stack

| Component | Technology | Role |
| --- | --- | --- |
| Web app and API | Python, Flask, Pydantic | Serve HTML, validate JSON, and coordinate indexing and chat. |
| Captions | `youtube-transcript-api` | Read available caption segments and their timing. |
| RAG pipeline | LangChain | Represent documents, split text, retrieve passages, and assemble prompts. |
| Embeddings | Sentence Transformers | Encode chunks and questions locally with `sentence-transformers/all-MiniLM-L6-v2` as the baseline. |
| Vector storage | ChromaDB | Persist text, vectors, and metadata for video-filtered retrieval. |
| Answer generation | Hugging Face Inference Providers | Call a configurable hosted chat model from the Flask backend. |
| Browser | HTML, CSS, JavaScript | Submit URLs and questions, display answers, and link to playback times. |
| Testing and delivery | pytest, Ruff, GitHub Actions, Docker | Test contracts, lint Python, and package the app once the pipeline works. |

## Proposed repository structure

```text
YouTube-RAG-Chatbot/
├── app/
│   ├── __init__.py                    # Flask application factory
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── video_routes.py            # POST /api/videos
│   │   ├── chat_routes.py             # POST /api/chat
│   │   └── health_routes.py           # GET /api/health
│   ├── services/
│   │   ├── __init__.py
│   │   ├── youtube_service.py         # Fetch caption tracks and segments
│   │   ├── ingestion_service.py       # Build or reuse a complete index
│   │   └── chat_service.py            # Coordinate retrieval and follow-ups
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── document_loader.py         # Caption segments to LangChain documents
│   │   ├── text_splitter.py           # Overlapping chunks with source times
│   │   ├── embeddings.py              # Shared document and query encoder
│   │   ├── vector_store.py            # Chroma persistence and index metadata
│   │   ├── retriever.py               # Video filter, similarity search, MMR experiments
│   │   ├── prompts.py                 # Grounding and citation instructions
│   │   ├── llm.py                     # Server-side Hugging Face client
│   │   └── rag_chain.py               # Combine retrieval, generation, and citation checks
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── video_schema.py
│   │   └── chat_schema.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── url_parser.py
│   │   ├── validators.py
│   │   └── logger.py
│   ├── exceptions/
│   │   ├── __init__.py
│   │   ├── custom_exceptions.py
│   │   └── error_handlers.py
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   └── chat.html
│   └── static/
│       ├── css/style.css
│       ├── js/main.js
│       ├── js/chat.js
│       └── images/logo.png
├── config/
│   ├── __init__.py
│   └── settings.py                    # Read environment variables and validate settings
├── data/
│   ├── transcripts/.gitkeep           # Optional local caption cache
│   └── chroma_db/.gitkeep             # Local persistent index
├── notebooks/
│   ├── 01_transcript_extraction.ipynb
│   ├── 02_embeddings.ipynb
│   ├── 03_retrieval_experiments.ipynb
│   └── 04_rag_pipeline.ipynb
├── tests/
│   ├── conftest.py
│   ├── unit/
│   │   ├── test_url_parser.py
│   │   ├── test_youtube_service.py
│   │   └── test_text_splitter.py
│   └── integration/
│       ├── test_rag_pipeline.py
│       └── test_api.py
├── scripts/
│   ├── setup_project.py
│   └── evaluate_rag.py
├── docs/
│   ├── architecture.md
│   ├── api_documentation.md
│   └── screenshots/
├── logs/.gitkeep
├── .github/workflows/ci.yml
├── .env.example                       # Commit with empty credential fields
├── .env                               # Local only, ignored by Git
├── .gitignore
├── .dockerignore
├── requirements.txt                   # Runtime dependencies
├── requirements-dev.txt               # Includes requirements.txt and development tools
├── run.py                             # Local Flask entry point
├── Dockerfile
├── docker-compose.yml
├── README.md
└── LICENSE                            # Add after choosing a license
```

## Installation and environment

These **planned local setup steps** apply once the application, dependency files, and environment template have been added. The initial development target is Python 3.11 on macOS or Linux.

1. Clone your copy of the repository, replacing `YOUR-GITHUB-USER` with its owner.

   ```bash
   git clone https://github.com/YOUR-GITHUB-USER/YouTube-RAG-Chatbot.git
   cd YouTube-RAG-Chatbot
   python3.11 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements-dev.txt
   cp .env.example .env
   ```

2. Create a fine-grained Hugging Face token with **Make calls to Inference Providers** permission. Choose a model served for chat completion and copy its model ID. Generate the Flask signing secret locally with `python -c "import secrets; print(secrets.token_hex(32))"`. Put the three values in your local `.env`. [Hugging Face token settings](https://huggingface.co/settings/tokens) · [Inference Providers setup](https://huggingface.co/docs/inference-providers/en/index)

   ```dotenv
   HF_TOKEN=
   HF_MODEL_ID=
   FLASK_SECRET_KEY=
   EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
   CHROMA_DB_PATH=./data/chroma_db
   CHUNK_SIZE=1000
   CHUNK_OVERLAP=200
   RETRIEVER_K=4
   FETCH_K=15
   LAMBDA_MULT=0.5
   TEMPERATURE=0.2
   MAX_NEW_TOKENS=512
   ```

   The first three fields are required. The remaining values are proposed defaults. Chunk size and overlap are in characters. The splitter should also respect the encoder’s token limit to avoid silently truncating text. `RETRIEVER_K` controls the number of passages sent to the model. `FETCH_K` and `LAMBDA_MULT` control candidate count and diversity during MMR experiments. [Embedding model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)

3. Start the planned entry point, then open `http://127.0.0.1:5000`. The first indexing run will need network access to download the embedding model and fetch captions.

   ```bash
   python run.py
   ```

   From another terminal with the same virtual environment active, check Flask and run the planned test suite.

   ```bash
   curl http://127.0.0.1:5000/api/health
   python -m pytest
   ```

## Proposed API contracts

POST requests use `Content-Type: application/json`. Responses use JSON. The video ID, captions, and timestamps below are fictional examples.

### `POST /api/videos`

Submit one video URL. The proposed v1 request is synchronous. It returns after the video is ready for questions.

**Request**

```json
{"url": "https://www.youtube.com/watch?v=DemoRAG0001"}
```

**Response · `201 Created`**

```json
{"status": "ready", "video_id": "DemoRAG0001", "language": "en", "chunk_count": 18, "reused": false}
```

A matching completed index returns `200 OK` with the same fields and `reused: true`. An interrupted build must be retried before the video becomes queryable.

### `POST /api/chat`

Send the `video_id` returned by indexing and a question of 1–2,000 characters after trimming whitespace. Browser follow-ups will use the same Flask session and video ID.

**Request**

```json
{"video_id": "DemoRAG0001", "question": "Why does the lecturer overlap the chunks?"}
```

**Response · `200 OK`**

```json
{
  "status": "answered",
  "video_id": "DemoRAG0001",
  "answer": "Overlap keeps the end of an explanation available in the next chunk. [1]",
  "sources": [
    {
      "id": 1,
      "chunk_id": "DemoRAG0001-007",
      "start_seconds": 125,
      "end_seconds": 139,
      "excerpt": "We overlap the chunks so the next one still contains the end of the explanation.",
      "url": "https://www.youtube.com/watch?v=DemoRAG0001&t=125s"
    }
  ]
}
```

If retrieval succeeds but the passages do not answer the question, return `200 OK` with an explicit outcome. The UI can display it without implying that indexing failed.

```json
{"status": "insufficient_evidence", "video_id": "DemoRAG0001", "answer": "I couldn’t find that detail in this video’s transcript.", "sources": []}
```

### `GET /api/health`

A liveness check for Flask, with no model call. The proposed response is `200 OK` with `{"status": "ok"}`.

### Error responses

All planned errors share one envelope, for example `{"error":{"code":"captions_unavailable","message":"No accessible English caption track was found."}}`.

| HTTP | Error code | When the client would receive it |
| --- | --- | --- |
| 400 | `invalid_request` | Malformed JSON, an unsupported URL, or a missing or invalid field. |
| 404 | `video_not_indexed` | Chat requested for a video without a completed index. |
| 415 | `unsupported_media_type` | POST body submitted with a content type other than JSON. |
| 422 | `captions_unavailable` | Video has no accessible caption track in the requested language. |
| 429 | `rate_limited` | The app’s request limit was reached. |
| 503 | `upstream_unavailable` | Caption service or inference provider temporarily unavailable, timed out, or throttled the backend. |

## Evaluation plan

Build a small, reviewable dataset from videos whose captions can be used for testing. For each question, record the video ID, whether it is answerable, expected answer points, and the supporting time ranges. Include paraphrases, exact technical terms, answers spanning a chunk boundary, follow-ups, and questions whose answer appears only in a different video. Split by video so tuning and final evaluation use different material.

| Measure | How to score it |
| --- | --- |
| Context recall and precision at k | Measure the fraction of labeled evidence spans covered by the top k chunks, and the fraction of those chunks containing relevant evidence. |
| Faithfulness | Break each generated answer into factual claims. Count the fraction supported by the retrieved captions. |
| Answer relevance | Have a reviewer score each answer on a fixed 0–2 scale for answering the question directly and covering the expected points. |
| Citation accuracy | Check whether the cited time range contains the supporting statement and whether the link opens the correct video at the start of that range. |
| Abstention | Report correct abstentions on unanswerable questions and missed answers on answerable questions separately. |
| Latency | Time indexing separately from chat. Report median and p95 chat latency with query count and cold or warm model state. |

Run dense retrieval first, then compare chunk settings, top k, and MMR on the same development questions. Freeze the chosen configuration before the held-out run. Record model revisions, prompt version, dataset size, and representative failures alongside the scores.

Use pytest with local caption fixtures and mocked inference for repeatable checks. Cover URL variants, missing captions, interrupted indexing and retry, duplicate submissions, cross-video isolation, and citation IDs outside the retrieved set. Run live service checks separately.

## Roadmap

- [ ] **Transcript milestone.** Turn one URL into a canonical video ID and timestamped LangChain documents. Compare a few segment times against playback.
- [ ] **Retrieval milestone.** Persist one video index, reuse it after restart, and verify that a second video cannot contribute chunks to the first video’s answers.
- [ ] **Answer milestone.** Connect hosted inference, validate citations, and exercise both an answerable question and an evidence gap through Flask.
- [ ] **Web milestone.** Add indexing feedback, conversation history, same-video follow-ups, and clickable sources. Clear the active conversation when the user switches videos.
- [ ] **Evaluation and packaging.** Run the held-out evaluation, document failures, pin tested dependencies, and verify the Docker build and CI tests.

### Future work after v1

| Extension | Experiment |
| --- | --- |
| Hybrid search | Combine keyword retrieval (BM25) with dense retrieval. Compare recall on names, acronyms, and code identifiers against the dense baseline. |
| Multi-video Q&A | Let the user explicitly select several indexed videos. Show the video title and timestamp for every source, and test questions where speakers disagree. |
| Reranking | Score a larger candidate set with a cross-encoder before choosing the final passages. Measure citation accuracy and added latency on the same questions. |

Streaming responses and a browser extension are possible later interface improvements.

## Security and limitations

- **Credentials and storage.** Keep `HF_TOKEN` and `FLASK_SECRET_KEY` on the server. Exclude `.env`, transcripts, Chroma data, and logs from Git and Docker build contexts. Commit an empty credential template. Redact tokens and avoid logging raw prompts.
- **Input and output handling.** Validate the YouTube host and video ID before calling the caption client. Treat captions and model output as untrusted text. Render excerpts as text, verify cited chunk IDs, and build playback links server-side from validated metadata.
- **Privacy and deployment.** Hosted generation sends the question and selected transcript excerpts to the inference provider. Use videos you have permission to process. Bound request sizes, session history, and inference calls, and disable Flask debug mode before any public deployment.
- **Caption coverage.** The initial scope is accessible English captions. Auto-generated captions can mishear names or miss punctuation. Slides, diagrams, and actions shown only on screen fall outside the transcript.
- **Answer quality.** Retrieval can miss the relevant passage, and the model can misinterpret a passage it receives. A timestamp helps the viewer check the claim. Caption boundaries make it an approximate playback location.
- **Operating limits.** Long videos take more time to index. Caption access, provider availability, model context limits, and inference quotas can interrupt requests. Baseline measurements will guide practical limits for a first release.
