import requests
from bs4 import BeautifulSoup
import hashlib

def get_live_standings():
    url = "https://www.transfermarkt.com.tr/super-lig/tabelle/wettbewerb/TR1"
    print(f" Transfermarkt sitesine bağlanılıyor: {url}")
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7',
            'Referer': 'https://www.google.com/'
        }
        
        response = requests.get(url, headers=headers, timeout=20)
        
        if response.status_code != 200:
            print(f"[SCRAPER] Bağlantı hatası! Kod: {response.status_code}")
            return None

        soup = BeautifulSoup(response.content, 'html.parser')
        
        target_table = None
        all_tables = soup.find_all('table')
        
        
        for table in all_tables:
            txt = table.get_text().upper()
            if ("GALATASARAY" in txt or "FENERBAHÇE" in txt) and ("AV" in txt or "+/-" in txt):
                target_table = table
                print("[SCRAPER] Transfermarkt Puan Tablosu Bulundu!")
                break
        
        if not target_table:
            target_table = soup.find('table', class_='items')
            if not target_table:
                print("[SCRAPER] Tablo bulunamadı.")
                return []

        standings = []
        tbody = target_table.find('tbody')
        if not tbody: return []
        
        rows = tbody.find_all('tr')

        for row in rows:
            cols = row.find_all('td')
            if len(cols) < 5: 
                continue
            
            try:
                team_name = ""
                for col in cols:
                    link = col.find('a', title=True)
                    if link:
                        team_name = link.get_text(strip=True)
                        if len(team_name) > 3: break
                
                if not team_name: continue

                numbers = []
                for col in cols:
                    txt = col.get_text(strip=True)
                    if txt.isdigit() or (txt.startswith('-') and txt[1:].isdigit()) or (txt.startswith('+') and txt[1:].isdigit()):
                        numbers.append(int(txt))
                
                if len(numbers) < 6: continue

                points = numbers[-1]
                average = numbers[-2]
                lost = numbers[-3]
                drawn = numbers[-4]
                won = numbers[-5]
                played = numbers[-6]
                rank = numbers[0]
                
                team_id = int(hashlib.sha256(team_name.encode('utf-8')).hexdigest(), 16) % 100000
                team_logo = "https://upload.wikimedia.org/wikipedia/tr/8/85/TFF_logo.png"

                team_data = {
                    "rank": rank,
                    "team": {
                        "id": team_id,
                        "name": team_name,
                        "logo": team_logo
                    },
                    "all": {
                        "played": played,
                        "win": won,
                        "draw": drawn,
                        "lose": lost
                    },
                    "goalsDiff": average,
                    "points": points,
                    "form": "?"
                }
                standings.append(team_data)
                
            except Exception:
                continue

        standings = sorted(standings, key=lambda x: x['rank'])
        print(f"[SCRAPER] {len(standings)} takım Transfermarkt'tan çekildi.")
        return standings

    except Exception as e:
        print(f"[SCRAPER] Hata: {e}")
        return None


def scrape_upcoming_fixtures(league_id=None):
    url = "https://www.transfermarkt.com.tr/super-lig/spieltag/wettbewerb/TR1"
    print(f"📅 [SCRAPER] Fikstür verisi çekiliyor: {url}")
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://www.google.com/'
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        if response.status_code != 200:
            return "Fikstür verisi alınamadı."

        soup = BeautifulSoup(response.content, 'html.parser')
        
        fixtures_text = " SÜPER LİG GELECEK MAÇLAR:\n"
        count = 0
        
        
        match_boxes = soup.find_all('div', class_='box') 
        
        
        if len(match_boxes) < 5:
             match_boxes = soup.find_all('tr', class_='begegnungZeile')

        for box in match_boxes:
            try:
                
                team_links = box.find_all('a', title=True, href=True)
                
                found_teams = []
                for link in team_links:
                    name = link.get_text(strip=True)
                    if len(name) > 3 and "Maçlar" not in name and "Bilgi" not in name:
                        if name not in found_teams:
                            found_teams.append(name)
                
                
                if len(found_teams) >= 2:
                    home = found_teams[0]
                    away = found_teams[1]
                    
                    
                    if home == away:
                        continue
                        
                    
                    date_info = box.find(text=lambda t: t and ":" in t) 
                    date_str = date_info.strip() if date_info else "Tarih Yok"
                    
                    match_str = f"{home} vs {away}"
                    
                    
                    fixtures_text += f"{match_str} ({date_str})\n"
                    count += 1
                    
                    if count >= 10: break 
            except:
                continue

        if count == 0:
            return "Fikstür bilgisi şu an çekilemiyor."
            
        print(f" [SCRAPER] {count} adet gelecek maç çekildi.")
        return fixtures_text

    except Exception as e:
        print(f" [SCRAPER] Fikstür Hatası: {e}")
        return "Fikstür verisi işlenirken hata oluştu."