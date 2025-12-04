import requests
import json
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

def get_super_lig_standings():
    api_key = os.getenv("API_KEY")
    if not api_key:
        print("HATA: .env dosyasında API_KEY bulunamadı!")
        return

    url = "https://v3.football.api-sports.io/standings"
    
    querystring = {"league": "203", "season": "2023"}
    
    headers = {
        'x-rapidapi-host': "v3.football.api-sports.io",
        'x-rapidapi-key': api_key
    }

    print("Veri çekiliyor...")
    response = requests.get(url, headers=headers, params=querystring)
    
    if response.status_code == 200:
        data = response.json()
        
        try:
            standings = data['response'][0]['league']['standings'][0]
            
            
            df_data = []
            for team in standings:
                df_data.append({
                    'Sıra': team['rank'],
                    'Takım': team['team']['name'],
                    'O': team['all']['played'],
                    'G': team['all']['win'],
                    'B': team['all']['draw'],
                    'M': team['all']['lose'],
                    'Puan': team['points'],
                    'Form': team['form']  
                })
            
            df = pd.DataFrame(df_data) 
            pd.set_option('display.max_columns', None) 
            pd.set_option('display.width', 1000)
            
            print("\n--- SÜPER LİG PUAN DURUMU (2024/25) ---\n")
            print(df.to_string(index=False))
            
            
            with open("data/standings_raw.json", "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            print("\nVeri 'data/standings_raw.json' olarak kaydedildi.")
            
        except IndexError:
            print("Veri formatı beklendiği gibi değil veya sezon verisi henüz yok.")
            print(data)
    else:
        print(f"Hata oluştu! Kod: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    get_super_lig_standings()