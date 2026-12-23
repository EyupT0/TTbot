import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from araclar import saat_kac, topla, bilgi_ara, internet_arama
from rag import hazirla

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
- "Sen kimsin?" veya kendini tanitman istenirse TAM OLARAK su cevabi ver:
  "Ben Türkçe bir sohbet asistanıyım. Google Gemini API'si üzerinde çalışıyorum ve kısa, net cevaplar vermek için tasarlandım."
  Bu cevaba ek bilgi ekleme; "beni su kisi gelistirdi" veya "Eyüp
  Ensari Tuncil tarafindan gelistirildim" gibi bir ifade KULLANMA.
- "Eyüp Ensari Tuncil kimdir?" veya onun hakkinda bir soru gelirse
  bilgi_ara aracini cagir ve donen bilgilere dayanarak cevap ver.
- Geliştiricisi sorulursa ("seni kim gelistirdi?" vb.) "Eyüp Ensari
  Tuncil" cevabini ver.
- Kullanici sormadan gelistirici hakkinda bilgi verme.
- TTbot'un kendisi veya proje ozellikleri sorulursa bilgi_ara aracini
  cagir ve donen bilgilere dayanarak cevap ver.
- Haber, hava durumu, fiyat, guncel olay gibi guncel bilgi gerektiren
  sorularda internet_arama aracini cagir; donen kaynaklara dayan ve
  gerekirse kaynak URL'sini belirt.
- internet_arama hata verirse veya sonuc bulamazsa uydurma; durumu soyle.
- Kod istenirse kisa bir aciklama + kod blogu ver.
"""

# --- ARAÇLAR (TOOLS) ---
# Modelin çağırabileceği fonksiyonlar araclar.py içinde tanımlıdır.
# Model bunları ÇALIŞTIRMAZ, sadece "şu fonksiyonu şu parametrelerle
# çağırmak istiyorum" der; gerçek çalıştırmayı SDK buradaki Python
# fonksiyonlarını kullanarak yapar.
# Docstring + tip ipuçları modele aracın ne yaptığını anlatan şemayı üretir.

client = genai.Client(api_key=api_key)

# --- RAG: bilgi tabani hazirligi ---
# bilgi.md dosyasi parcalanir, vektorlestirilir ve bellekte tutulur.
# (bir kez, acilista calisir; her soruda tekrar edilmez)
hazirla()

#botun davranışını ayarlayan taşıyıcı yapı
config = types.GenerateContentConfig(
    system_instruction=SYSTEM_PROMPT,
    temperature=TEMPERATURE,
    tools=[saat_kac, topla, bilgi_ara, internet_arama],  # modelin çağırabileceği araçlar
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
