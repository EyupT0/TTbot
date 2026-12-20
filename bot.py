import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("GEMINI_API_KEY bulunamadi. .env dosyasini kontrol et.")

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
TEMPERATURE = float(os.environ.get("GEMINI_TEMPERATURE", "0.7"))

#botun kimliği
SYSTEM_PROMPT = """
Sen TTbot'sun: Turkce konusan, kisa ve net cevap veren bir asistansin.

Kurallar:
- Her zaman Turkce cevap ver.
- Gereksiz uzatma; genellikle 1-3 cumle yeterli.
- Bilmedigin bir seyi uydurma; "bilmiyorum" de.
- Kod istenirse kisa bir aciklama + kod blogu ver.
"""

client = genai.Client(api_key=api_key)

#botun davranışını ayarlayan taşıyıcı yapı
config = types.GenerateContentConfig(
    system_instruction=SYSTEM_PROMPT,
    temperature=TEMPERATURE,
)

# --- HAFIZA ---
# sohbet nesnesi, bu noktadan sonraki tüm mesajları kendi içinde biriktirir.
sohbet = client.chats.create(
    model=MODEL,
    config=config,
)

print(f"TTbot hazir (model: {MODEL}, temperature: {TEMPERATURE}). Cikmak icin 'q' yaz.\n")

while True:
    mesaj = input("Sen: ").strip()
    if mesaj.lower() in {"q", "quit", "exit"}:
        break
    if not mesaj:
        continue

    try:
        cevap = sohbet.send_message(mesaj)
        print(f"TTbot: {cevap.text}\n")
    except Exception as hata:
        print(f"Hata: {hata}\n")
