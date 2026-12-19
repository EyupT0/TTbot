import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("GEMINI_API_KEY bulunamadi. .env dosyasini kontrol et.")

client = genai.Client(api_key=api_key)

print("Bot hazir. Cikmak icin 'q' yaz.\n")

while True:
    mesaj = input("Sen: ").strip()
    if mesaj.lower() == "q":
        break
    if not mesaj:
        continue

    try:
        cevap = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=mesaj,
        )
        print(f"Bot: {cevap.text}\n")
    except Exception as hata:
        print(f"Hata: {hata}\n")

