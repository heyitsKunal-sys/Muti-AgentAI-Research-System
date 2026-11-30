# 🚀 Meridian — Multi-Agent AI Research System

Meridian is a full-stack AI research platform that uses specialized AI agents to search, read, analyze, and synthesize information into concise research results. 
It also supports PDF-based RAG for querying uploaded documents.

## ✨ Features

- 🤖 **Multi-Agent Research Pipeline** — Search Agent + Reader/Analysis Agent + Synthesis
- 🔎 **Web Research** — Searches and analyzes multiple online sources
- 📄 **PDF RAG** — Upload PDFs, generate embeddings, store them in ChromaDB, and ask questions using semantic retrieval
- ⚡ **Real-Time Progress** — Streaming research progress through SSE
- 🔐 **Authentication** — JWT-based authentication with email OTP verification
- 💬 **Research Chats** — Create, rename, delete, and manage research conversations
- 💳 **Stripe Subscriptions** — Free/Premium plans with usage quotas
- 📊 **Usage Tracking** — Token-based monthly usage limits
- 📚 **Source Management** — View research sources and extracted information
- 🤖 **LLM Integration** — Grok/LangChain-powered research and synthesis
- ☁️ **Production Deployment** — React frontend on Vercel + FastAPI backend on Render

## 🛠️ Tech Stack

**Frontend:** React, Tailwind CSS, Lucide React  
**Backend:** FastAPI, Python  
**AI:** LangChain, Grok, Tavily  
**RAG:** Sentence Transformers, ChromaDB  
**Database:** MongoDB  
**Cache / distributed auth throttling:** Redis (optional)
**Authentication:** JWT, Passlib, Email OTP  
**Payments:** Stripe  
**Email:** Brevo  
**Deployment:** Vercel, Render  

## 🧠 Architecture

```text
User
 ↓
React + Vercel
 ↓
FastAPI + Render
 ├── Search Agent → Web Sources
 ├── Reader Agent → Source Analysis
 ├── Synthesis → Final Research
 └── PDF → Embeddings → ChromaDB → RAG
 ↓
MongoDB
```

### Authentication and Redis

Authentication remains part of the FastAPI deployment, with login database
access and password verification isolated in `backend/services/auth_service.py`.
Bcrypt verification runs in a worker thread so concurrent logins do not block
the async event loop. Redis provides a shared per-IP login rate limit across
backend workers when configured; it is not used to cache password hashes or
weaken password verification.

Set `REDIS_URL` to a Redis connection URL (for example, `redis://localhost:6379/0`)
to enable the distributed limit. The API can start if configured Redis is
temporarily unavailable, but login requests return `503` until Redis recovers;
`/health` reports the dependency as disconnected. Without `REDIS_URL`, Redis
throttling is disabled and the existing MongoDB/JWT authentication flow
continues to work. MongoDB connection selection is limited to five seconds so
an unavailable database does not leave login requests waiting for the driver's
long default timeout.

The frontend uses `http://127.0.0.1:8000` as its development API by default and
the deployed Meridian Render API in production. Set `VITE_API_URL` in the
frontend deployment to override that production endpoint, then redeploy.
Vercel serves the Vite app entry point for client-side routes such as `/login`
and `/research` through the rewrite in `frontend/vercel.json`.
