# RAGinstein Frontend

Modern React + TypeScript frontend for the RAGinstein hybrid search engine.
Dark-mode UI with three tabs: **Assistant Chat** (RAG with cited answers),
**Search** (BM25 / TF-IDF / Semantic / Hybrid), and **Data Ingestion**.

## Stack

- React 19 + TypeScript
- Vite 6
- Tailwind CSS 4
- Lucide icons, Motion

## Run Locally

The frontend proxies `/api` requests to the backend on `http://localhost:3000`.

```bash
npm install
npm run dev
```

Open `http://localhost:5173`.

## Build for production

```bash
npm run build
```

The static output is written to `dist/`. The FastAPI backend
(`../api.py`) automatically serves it when `dist/` exists, so the whole
application is available at `http://localhost:3000`.

## Lint

```bash
npm run lint   # runs tsc --noEmit
```
