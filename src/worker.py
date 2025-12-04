import time
import os
from celery import Celery
from celery.schedules import crontab
import chromadb
import feedparser
from datetime import datetime
from dotenv import load_dotenv


load_dotenv()


celery_app = Celery(
    "superlig_worker",
    broker="redis://redis:6379/0",
    backend="redis://redis:6379/0"
)


chroma_client = None
collection = None

MAX_RETRIES = 15  
RETRY_DELAY = 2   

for attempt in range(MAX_RETRIES):
    try:
        print(f"[WORKER] ChromaDB'ye bağlanılıyor... ({attempt + 1}/{MAX_RETRIES})")
        
        temp_client = chromadb.HttpClient(host='chromadb', port=8000)
        
       
        temp_client.heartbeat()
        
       
        chroma_client = temp_client
        collection = chroma_client.get_or_create_collection(name="super_lig_news")
        
        print(" [WORKER] Veritabanı bağlantısı başarılı!")
        break
    except Exception as e:
        print(f" [WORKER] Veritabanı bekleniyor... Hata: {str(e)}")
        time.sleep(RETRY_DELAY)


RSS_SOURCES = [
    "https://www.ntv.com.tr/sporskor.rss",
    "https://www.cumhuriyet.com.tr/rss/spor.xml",
    "https://www.ensonhaber.com/rss/ensonhaber/spor", 
    "https://www.trtspor.com.tr/rss"
]


@celery_app.task
def update_news_task():
    
    if not collection:
        print(" [WORKER] Veritabanı bağlantısı kurulamadığı için işlem iptal edildi.")
        return "Veritabanı Hatası"

    print(" [WORKER] Gerçek veri taraması başlıyor...")
    
    total_added = 0
    
    for url in RSS_SOURCES:
        try:
            print(f" Bağlanılıyor: {url}...")
            
            feed = feedparser.parse(url, agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)")
            
            if not feed.entries:
                print(f" {url} boş döndü veya erişilemedi.")
                continue 
            
            documents = []
            ids = []
            metadatas = []

           
            for entry in feed.entries[:5]:
                title = entry.title
                summary = entry.get('summary', title)
                link = entry.link
                
                published = entry.get('published', datetime.now().strftime("%Y-%m-%d %H:%M"))
                
                
                full_text = f"{title}. {summary}"
                
                
                news_id = link 
                
                documents.append(full_text)
                ids.append(news_id)
                metadatas.append({"source": url, "time": published})
                
                total_added += 1

           
            if documents:
                collection.upsert(
                    documents=documents,
                    ids=ids,
                    metadatas=metadatas
                )
            
            print(f" İşlem Tamam! {url} kaynağından veriler yüklendi.")
            break 

        except Exception as e:
            print(f" Hata ({url}): {str(e)}")
            continue

    if total_added > 0:
        return f"Toplam {total_added} haber eklendi."
    else:
        return "Hiçbir kaynaktan haber çekilemedi."

celery_app.conf.beat_schedule = {
    'update-news-every-15-minutes': {
        'task': 'src.worker.update_news_task',
        'schedule': 900.0,  
    },
}
celery_app.conf.timezone = 'Europe/Istanbul'