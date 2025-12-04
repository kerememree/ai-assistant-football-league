# Süper Lig AI Assistant (RAG & LLM Powered)

This project is an AI-powered web application that collects real-time data from the Turkish Super Lig, analyzes it, and answers user questions.

## Features

* **Real-Time Data Stream:** Scrapes live Standings and Fixture data via Transfermarkt (Web Scraping).
* **News Automation:** Automatically aggregates sports news from RSS sources using background tasks powered by Celery & Redis.
* **AI Analysis:** Generates a "Weekly Report" by interpreting statistics and news using the Google Gemini LLM.
* **RAG (Retrieval-Augmented Generation):** Enables the chatbot to answer questions by recalling past news and context via the ChromaDB vector database.
* **Dockerized:** The entire system (Backend, Frontend, Worker, DB, Redis) spins up with a single command.

## Technologies

* **Backend:** Python, FastAPI
* **Frontend:** Next.js (React), Tailwind CSS
* **AI & Data:** Google Gemini API, LangChain, ChromaDB (Vector DB)
* **Async Task Queue:** Celery, Redis
* **DevOps:** Docker, Docker Compose

## Installation

1. Clone the repository:
   ```bash
   git clone [https://github.com/kerememree/ai-assistant-football-league.git](https://github.com/kerememree/ai-assistant-football-league.git)

2. Create a .env file:
   GEMINI_API_KEY=your_api_key

3. Start with Docker:
   docker compose up --build

4. Open in browser: http://localhost:3000

----------------------------------------------------------------------------------------------------------------------------------

# Süper Lig AI Asistanı (RAG & LLM Powered)

Bu proje, Türkiye Süper Ligi verilerini canlı olarak toplayan, analiz eden ve kullanıcı sorularını yanıtlayan yapay zeka destekli bir web uygulamasıdır.

## Özellikler

* **Canlı Veri Akışı:** Transfermarkt üzerinden anlık Puan Durumu ve Fikstür verilerini kazır (Web Scraping).
* **Haber Otomasyonu:** Celery & Redis ile arka planda çalışarak spor haberlerini RSS kaynaklarından otomatik toplar.
* **AI Analiz:** Google Gemini LLM kullanarak istatistikleri ve haberleri yorumlayıp "Haftalık Rapor" sunar.
* **RAG (Retrieval-Augmented Generation):** ChromaDB vektör veritabanı sayesinde chatbot, geçmiş haberleri ve bağlamı hatırlayarak cevap verir.
* **Dockerized:** Tüm sistem (Backend, Frontend, Worker, DB, Redis) tek komutla ayağa kalkar.

## Teknolojiler

* **Backend:** Python, FastAPI
* **Frontend:** Next.js (React), Tailwind CSS
* **AI & Data:** Google Gemini API, LangChain, ChromaDB (Vector DB)
* **Async Task Queue:** Celery, Redis
* **DevOps:** Docker, Docker Compose

## Kurulum

1. Repoyu klonlayın:
   ```bash
   git clone [https://github.com/kerememree/ai-assistant-football-league.git](https://github.com/kerememree/ai-assistant-football-league.git)

2. .env dosyasını oluşturun:
   GEMINI_API_KEY=senin_api_keyin

3. Docker ile başlatın:
   docker compose up --build

4. Tarayıcıda açın: http://localhost:3000
