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
   git clone [https://github.com/KULLANICI_ADIN/superlig-ai-asistani.git](https://github.com/KULLANICI_ADIN/superlig-ai-asistani.git)

2. .env dosyasını oluşturun:
   GEMINI_API_KEY=senin_api_keyin

3. Docker ile başlatın:
   docker compose up --build

4. Tarayıcıda açın: http://localhost:3000