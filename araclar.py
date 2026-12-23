"""TTbot'un araç (tool) fonksiyonları.

Hem bot.py (konsol) hem telegram_bot.py (Telegram) bu modülü kullanır;
böylece araç tanımları tek yerde tutulur ve tekrar etmez.
"""

import os
from datetime import datetime
from zoneinfo import ZoneInfo

import httpx
from dotenv import load_dotenv

from rag import bilgi_ara  # RAG arama aracı burada yeniden dışa aktarılır

load_dotenv()

TAVILY_API_URL = "https://api.tavily.com/search"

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


def internet_arama(sorgu: str) -> str:
    """İnternette güncel bilgi arar ve en ilgili sonuçları özetler.

    Haberler, hava durumu, fiyatlar, güncel olaylar, tarihler ve
    bilgi tabanında olmayan güncel sorular için bu aracı kullan.

    Args:
        sorgu: İnternette aranacak konu veya soru.
    """
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        return "İnternet araması yapılandırılmamış: TAVILY_API_KEY bulunamadı."

    try:
        yanit = httpx.post(
            TAVILY_API_URL,
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "query": sorgu,
                "search_depth": "basic",
                "max_results": 5,
                "include_answer": True,
            },
            timeout=20.0,
        )
        yanit.raise_for_status()
        veri = yanit.json()
    except Exception as hata:
        return f"İnternet araması başarısız: {hata}"

    parcalar = []

    ozet = (veri.get("answer") or "").strip()
    if ozet:
        parcalar.append(f"Özet: {ozet}")

    for sonuc in veri.get("results", [])[:5]:
        baslik = (sonuc.get("title") or "").strip()
        icerik = (sonuc.get("content") or "").strip()
        url = (sonuc.get("url") or "").strip()
        satir = f"- {baslik}: {icerik}"
        if url:
            satir += f" ({url})"
        parcalar.append(satir)

    if not parcalar:
        return "İnternette bu sorguyla ilgili sonuç bulunamadı."

    return "\n".join(parcalar)
