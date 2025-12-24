import os
import time
import requests
import google.generativeai as genai
import chromadb
from src.scraper import get_live_standings
from src.scraper import scrape_upcoming_fixtures 
from src.worker import update_news_task 
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv


load_dotenv()
API_KEY_FOOTBALL = os.getenv("API_KEY")
API_KEY_GEMINI = os.getenv("GEMINI_API_KEY")


app = FastAPI(title="Süper Lig AI Asistanı", version="2.0")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


genai.configure(api_key=API_KEY_GEMINI)
model = genai.GenerativeModel('gemini-2.5-flash') 



MAX_RETRIES = 10
RETRY_DELAY = 2

chroma_client = None
collection = None

for attempt in range(MAX_RETRIES):
    try:
        print(f"🔄 ChromaDB'ye bağlanılıyor... (Deneme {attempt + 1}/{MAX_RETRIES})")
        chroma_client = chromadb.HttpClient(host='chromadb', port=8000)
        chroma_client.heartbeat() 
        
        collection = chroma_client.get_or_create_collection(name="super_lig_news")
        print("✅ ChromaDB bağlantısı başarılı!")
        break
    except Exception as e:
        print(f"❌ Bağlantı başarısız: {e}")
        time.sleep(RETRY_DELAY)

if not chroma_client:
    print("🚨 Veritabanına bağlanılamadı! Uygulama başlatılamıyor.")



  

class Message(BaseModel):
    role: str  # "user" veya "model" (AI)
    content: str

class ChatRequest(BaseModel):
    history: list[Message] 
    question: str         

class QuestionRequest(BaseModel):
    question: str



def get_standings_data(league_id: int):
    if league_id == 203: # Süper Lig
        print("🌍 TFF Sitesinden canlı veri çekiliyor...")
        scraped_data = get_live_standings()
        
        if scraped_data:
            return {
                "response": [{
                    "league": {
                        "name": "Süper Lig",
                        "country": "Türkiye",
                        "standings": [scraped_data]
                    }
                }]
            }
    
    return None

def get_upcoming_fixtures(league_id: int):
    url = "https://v3.football.api-sports.io/fixtures"
    querystring = {"league": str(league_id), "season": "2023", "next": "5"}
    headers = {
        'x-rapidapi-host': "v3.football.api-sports.io",
        'x-rapidapi-key': API_KEY_FOOTBALL
    }
    
    try:
        response = requests.get(url, headers=headers, params=querystring)
        data = response.json()
        
       
        fixtures_text = "ÖNÜMÜZDEKİ KRİTİK MAÇLAR:\n"
        for match in data['response']:
            home = match['teams']['home']['name']
            away = match['teams']['away']['name']
            date = match['fixture']['date'][:10] # Sadece tarihi al
            fixtures_text += f"- {date}: {home} vs {away}\n"
            
        return fixtures_text
    except:
        return "Fikstür bilgisi çekilemedi."

def simplify_data(raw_data):
    try:
        standings = raw_data['response'][0]['league']['standings'][0]
        summary_text = "Süper Lig Puan Durumu Verisi:\n"
        for team in standings:
            rank = team['rank']
            if rank <= 6 or rank >= 16:
                summary_text += f"{rank}. {team['team']['name']} - Puan: {team['points']} - Averaj: {team['goalsDiff']} - Son 5 Maç: {team['form']}\n"
        return summary_text
    except Exception as e:
        return f"Veri işlenirken hata oluştu: {str(e)}"

@app.get("/")
def home():
    return {"message": "Süper Lig AI Asistanı API Çalışıyor! 🚀"}

@app.get("/api/analiz")
def get_ai_analysis(league_id: int = 203):
    standings_data = get_live_standings()
    
    if not standings_data:
        raise HTTPException(status_code=500, detail="Puan durumu verisi çekilemedi.")

    
    standings_text = "CANLI PUAN DURUMU (2024/2025):\n"
    for team in standings_data:
        standings_text += f"{team['rank']}. {team['team']['name']} - Puan: {team['points']} - Av: {team['goalsDiff']} - Oynadığı: {team['all']['played']}\n"

    
    fixtures_text = scrape_upcoming_fixtures()
    try:
        rag_results = collection.query(
            query_texts=["Süper Lig son dakika transfer sakatlık hoca değişikliği"],
            n_results=3
        )
        news_context = "\n".join(rag_results['documents'][0])
    except:
        news_context = "Güncel haber bulunamadı."

    # 4. PROMPT (Analiz Talimatı)
    prompt = f"""
    Sen Türkiye Süper Ligi uzmanı, objektif ama heyecanlı bir spor yazarısın.
    Elimizdeki CANLI verileri kullanarak detaylı bir lig raporu yaz.
    
    1. PUAN TABLOSU DURUMU:
    {standings_text}
    
    2. SAHADAN SON BİLGİLER (Haberler):
    {news_context}
    
    3. KRİTİK FİKSTÜR (Gelecek Maçlar):
    {fixtures_text}
    
    GÖREVİN:
    - Sadece puanları okuma. "Kim lider?" sorusundan öteye geç.
    - Fikstüre bakarak; "Galatasaray bu hafta zorlu deplasmana gidiyor, puan kaybı liderliği değiştirebilir" gibi öngörülerde bulun.
    - Alt sıralardaki takımların fikstürüne bakarak "X takımı için kader haftası" gibi yorumlar yap.
    - Haberleri analizine yedir (Örn: "Sakatlıklar Beşiktaş'ı bu fikstürde zorlayabilir").
    """

    try:
        response = model.generate_content(prompt)
        ai_comment = response.text
    except Exception as e:
        ai_comment = f"Analiz oluşturulamadı: {str(e)}"

    return {
        "title": "Süper Lig Canlı Analiz Raporu",
        "analysis": ai_comment,
        "standings": standings_data, # Frontend tablosu için
        "source": "Powered by Gemini, Transfermarkt & Live News"
    }

@app.post("/api/chat")
def chat_with_league(request: ChatRequest):
    user_question = request.question
    chat_history = request.history
    try:
        results = collection.query(
            query_texts=[user_question],
            n_results=5
        )
        found_info = "\n".join(results['documents'][0])
    except Exception:
        found_info = "Veritabanı bilgisi yok."
    
    history_text = ""
    for msg in chat_history:
        role_name = "Kullanıcı" if msg.role == "user" else "Asistan"
        history_text += f"{role_name}: {msg.content}\n"

    prompt = f"""
    Sen bir futbol asistanısın. Sohbet geçmişini ve veritabanı bilgilerini kullanarak cevap ver.
    
    VERİTABANI BİLGİSİ (RAG Context):
    {found_info}
    
    SOHBET GEÇMİŞİ:
    {history_text}
    
    KULLANICININ SON SORUSU: 
    {user_question}
    
    CEVAP:
    """
    
    try:
        response = model.generate_content(prompt)
        return {"answer": response.text, "context": found_info}
    except Exception as e:
        return {"answer": "Üzgünüm, bir hata oluştu.", "error": str(e)}
    
    # 2. AUGMENTED GENERATION (Zenginleştirilmiş Üretim)
    prompt = f"""
    Sen bir futbol asistanısın. Kullanıcının sorusuna AŞAĞIDAKİ BİLGİLERE dayanarak cevap ver.
    Eğer bilgi aşağıda yoksa kibarca "Maalesef bilgi bankamda buna dair bir haber yok" de.
    Asla uydurma bilgi verme.
    
    KULLANICI SORUSU: {user_question}
    
    BİLGİ BANKASINDAN BULUNANLAR (CONTEXT):
    {found_info}
    
    CEVAP:
    """
    
    try:
        response = model.generate_content(prompt)
        return {"answer": response.text, "context": found_info}
    except Exception as e:
        return {"answer": "Yapay zeka yanıt veremedi.", "error": str(e)}
@app.post("/api/update-news")
def trigger_update():
    task = update_news_task.delay() # .delay() asenkron çalıştırır
    return {"message": "Haber güncelleme işlemi arka planda başlatıldı.", "task_id": str(task.id)}
