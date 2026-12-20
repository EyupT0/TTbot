import os
from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from google import genai
from google.genai import types

from rag import hazirla, bilgi_ara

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
- Saat, tarih veya hesaplama gereken sorularda elindeki araclari kullan.
- TTbot'un kendisi, gelistiricisi veya proje ozellikleri sorulursa
  bilgi_ara aracini cagir ve donen bilgilere dayanarak cevap ver.
- Kod istenirse kisa bir aciklama + kod blogu ver.
"""

# --- ARAÇLAR (TOOLS) ---
# Modelin çağırabileceği fonksiyonlar. Model bunları ÇALIŞTIRMAZ,
# sadece "şu fonksiyonu şu parametrelerle çağırmak istiyorum" der;
# gerçek çalıştırmayı SDK, buradaki Python fonksiyonlarını kullanarak yapar.
# Docstring + tip ipuçları modele aracın ne yaptığını anlatan şemayı üretir.

SEHIR_SAAT_DILIMI = {
    "istanbul": "Europe/Istanbul",
    "ankara": "Europe/Istanbul",
    "izmir": "Europe/Istanbul",
    "bursa" : "Europe/Istanbul",
    "londra": "Europe/London",
    "new york": "America/New_York",
    "tokyo": "Asia/Tokyo",
    "berlin": "Europe/Berlin",
}


def saat_kac(sehir: str = "Istanbul") -> str:
    """Belirtilen şehirdeki güncel saati ve tarihi döndürür.

    Args:
        sehir: Saat sorulan şehir adı, örneğin "Istanbul", "Tokyo".
               Bilinmeyen şehir verilirse İstanbul saat dilimi kullanılır.
    """
    dilim = SEHIR_SAAT_DILIMI.get(sehir.lower(), "Europe/Istanbul")
    simdi = datetime.now(ZoneInfo(dilim))
    return simdi.strftime("%Y-%m-%d %H:%M (%A) - " + dilim)


def topla(a: float, b: float) -> float:
    """İki sayıyı toplar ve sonucu döndürür.

    Args:
        a: Birinci sayı.
        b: İkinci sayı.
    """
    return a + b


client = genai.Client(api_key=api_key)

# --- RAG: bilgi tabani hazirligi ---
# bilgi.md dosyasi parcalanir, vektorlestirilir ve bellekte tutulur.
# (bir kez, acilista calisir; her soruda tekrar edilmez)
hazirla()

#botun davranışını ayarlayan taşıyıcı yapı
config = types.GenerateContentConfig(
    system_instruction=SYSTEM_PROMPT,
    temperature=TEMPERATURE,
    tools=[saat_kac, topla, bilgi_ara],  # modelin çağırabileceği araçlar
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
