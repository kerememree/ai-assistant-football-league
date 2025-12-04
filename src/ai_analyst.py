import os
import json
import google.generativeai as genai
from dotenv import load_dotenv


load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("HATA: .env dosyasında GEMINI_API_KEY bulunamadı!")
    exit()


genai.configure(api_key=api_key)


model = genai.GenerativeModel('gemini-2.5-flash')

def generate_commentary():
    file_path = "data/standings_raw.json"
    
    if not os.path.exists(file_path):
        print("Hata: Önce fetch_standings.py çalıştırılıp veri indirilmedi.")
        return

    with open(file_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    try:
        standings = raw_data['response'][0]['league']['standings'][0]
        
        summary_text = "Süper Lig 2025-2026 Sezonu Puan Durumu:\n"
        for team in standings:
            rank = team['rank']
            if rank <= 5 or rank >= 17: 
                summary_text += f"{rank}. {team['team']['name']} - Puan: {team['points']} - Form: {team['form']} - Averaj: {team['goalsDiff']}\n"
        
    except Exception as e:
        print(f"Veri işleme hatası: {e}")
        return

    prompt = f"""
    Sen Türkiye Süper Ligi'ni çok iyi bilen, taktiksel derinliği olan ama aynı zamanda
    taraftarın dilinden anlayan, biraz esprili ve sert mizaçlı bir spor yorumcususun.
    
    Aşağıdaki veri 2025-2026 sezonunun bitmiş puan durumuna ait bazı verilerdir (İlk 5 ve Son 4 takım):
    
    {summary_text}
    
    GÖREVİN:
    1. Şampiyonluk yarışını analiz et. (Puan farklarına ve averaja dikkat et).
    2. Küme düşme hattındaki dramı yorumla.
    3. Genel bir sezon değerlendirmesi yap.
    
    Lütfen akıcı Türkçe ile, sanki bir TV programında konuşuyormuş gibi yaz.
    """

    print("AI Analizi Hazırlanıyor... (Lütfen bekleyin)")
    
    
    response = model.generate_content(prompt)
    
    print("\n" + "="*40)
    print("AI SPOR ASİSTANI YORUMU")
    print("="*40 + "\n")
    print(response.text)

if __name__ == "__main__":
    generate_commentary()