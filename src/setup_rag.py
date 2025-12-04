import json
import chromadb
import google.generativeai as genai
import os
from dotenv import load_dotenv


load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=api_key)

def create_embeddings():

    print("Veri okunuyor...")
    with open("data/news_data.json", "r", encoding="utf-8") as f:
        news_list = json.load(f)
    documents = [item['text'] for item in news_list]
    ids = [str(item['id']) for item in news_list]
    client = chromadb.PersistentClient(path="chroma_db")
    collection = client.get_or_create_collection(name="super_lig_news")
    print("Vektörler oluşturuluyor ve kaydediliyor...")
    
    collection.add(
        documents=documents,
        ids=ids
    )

    print(f"Başarılı! {len(documents)} adet haber vektör veritabanına işlendi.")

if __name__ == "__main__":
    create_embeddings()