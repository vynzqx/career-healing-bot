import google.generativeai as genai
import os
from dotenv import load_dotenv

# Muat kunci API dari .env
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=API_KEY)

print("Mencari daftar model yang diizinkan untuk API Key kamu...")
print("-" * 50)

# Tanya Google langsung
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)
        
print("-" * 50)
print("Pilih salah satu nama di atas (tanpa tulisan 'models/') untuk dimasukkan ke main.py!")