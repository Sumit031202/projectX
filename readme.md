# Personalized Local AI Chatbot

## Goal
Build a privacy-first, personalized AI assistant that remembers user preferences and can answer from uploaded files (RAG).

## Core Features
- Chat + personalization
- Long-term memory (add/edit/delete; private mode toggle)
- Upload notes / PDFs → RAG answers with citations
- Local execution (Ollama)
- Basic evaluation set for correctness

## Tech Stack
- Frontend: React + Vite + Tailwind
- Backend: FastAPI
- LLM: Ollama (`llama3.2:3b` → dev, `llama3.1:8b` → eval)
- Embeddings: `nomic-embed-text`
- Storage: SQLite + ChromaDB
