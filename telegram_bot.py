import os
import asyncio

from dotenv import load_dotenv
from google import genai
from google.genai import types
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from rag import hazirla, bilgi_ara

from datetime import datetime
from zoneinfo import ZoneInfo

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("GEMINI_API_KEY bulunamadi. .env dosyasini kontrol et.")

telegram_token = os.environ.get("TELEGRAM_BOT_TOKEN")
if not telegram_token:
    raise SystemExit("TELEGRAM_BOT_TOKEN bulunamadi. .env dosyasini kontrol et.")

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

SEHIR_SAAT_DILIMI = {
    "istanbul": "Europe/Istanbul",
    "ankara": "Europe/Istanbul",
    "izmir": "Europe/Istanbul",
    "bursa": "Europe/Istanbul",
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
hazirla()

#botun davranışını ayarlayan taşıyıcı yapı
config = types.GenerateContentConfig(
    system_instruction=SYSTEM_PROMPT,
    temperature=TEMPERATURE,
    tools=[saat_kac, topla, bilgi_ara],  # modelin çağırabileceği araçlar
)

# --- HAFIZA: kullanıcı başına ---
# Telegram'da birden çok kişi yazabilir. Her sohbet ayrı olmalı:
# chat_id -> o kullanıcıya ait Chat nesnesi
sohbetler = {}


def sohbet_al(chat_id: int):
    if chat_id not in sohbetler:
        sohbetler[chat_id] = client.chats.create(
            model=MODEL,
            config=config,
        )
    return sohbetler[chat_id]


async def start_komutu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Merhaba! Ben TTbot. Sorularini yazabilirsin.\n"
        "Hafizayi sifirlamak icin /reset yazabilirsin."
    )


async def reset_komutu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    sohbetler.pop(update.effective_chat.id, None)
    await update.message.reply_text("Hafiza sifirlandi. Yeni sohbete baslayabilirsin.")


async def mesaj_geldi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    metin = (update.message.text or "").strip()
    if not metin:
        return

    chat_id = update.effective_chat.id
    sohbet = sohbet_al(chat_id)

    try:
        # Gemini çağrısı senkron (bloklayan) bir fonksiyon.
        # to_thread ile ayrı iş parçacığında çalıştırıp botu kilitlememesini sağlıyoruz.
        cevap = await asyncio.to_thread(sohbet.send_message, metin)
        yanit = cevap.text or "(bos cevap)"
    except Exception as hata:
        yanit = f"Hata: {hata}"

    # Telegram tek mesajda en fazla 4096 karakter kabul eder
    for i in range(0, len(yanit), 4000):
        await update.message.reply_text(yanit[i:i + 4000])


def main():
    uygulama = Application.builder().token(telegram_token).build()

    uygulama.add_handler(CommandHandler("start", start_komutu))
    uygulama.add_handler(CommandHandler("reset", reset_komutu))
    uygulama.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, mesaj_geldi)
    )

    print("Telegram botu calisiyor... Telegram'dan /start yazabilirsin.")
    uygulama.run_polling()


if __name__ == "__main__":
    main()
