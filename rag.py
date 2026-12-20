import math
import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

EMBED_MODEL = "gemini-embedding-001"

# Bellekte tutulan bilgi tabanı (açılışta doldurulur)
_parcalar = []
_vektorler = []
_embed_kullan = True


def chunkla(metin: str, parca_boyutu: int = 400):
    """Metni paragraflara bölüp ~400 karakterlik parçalar halinde gruplar."""
    paragraflar = [p.strip() for p in metin.split("\n\n") if p.strip()]
    parcalar, gecerli = [], ""
    for p in paragraflar:
        if len(gecerli) + len(p) + 2 <= parca_boyutu:
            gecerli = (gecerli + "\n\n" + p).strip()
        else:
            if gecerli:
                parcalar.append(gecerli)
            gecerli = p
    if gecerli:
        parcalar.append(gecerli)
    return parcalar


def vektorlestir(metinler):
    """Metin listesini vektör listesine çevirir (Gemini embedding API)."""
    sonuc = client.models.embed_content(model=EMBED_MODEL, contents=metinler)
    return [e.values for e in sonuc.embeddings]


def benzerlik(a, b) -> float:
    """İki vektör arasında kosinüs benzerliği (1 = aynı yön, 0 = alakasız)."""
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def hazirla(yol: str = "bilgi.md"):
    """Bilgi tabanını okur, parçalar, vektörleştirir ve bellekte tutar."""
    global _parcalar, _vektorler, _embed_kullan

    if not os.path.exists(yol):
        print(f"[RAG] {yol} bulunamadi — bilgi tabani bos calisacak.")
        return

    with open(yol, encoding="utf-8") as f:
        metin = f.read()

    _parcalar = chunkla(metin)

    try:
        _vektorler = vektorlestir(_parcalar)
        print(f"[RAG] bilgi tabani hazir: {len(_parcalar)} parca (embedding)")
    except Exception as e:
        # Embedding API kullanılamazsa basit anahtar kelime aramasına düş
        _embed_kullan = False
        print(f"[RAG] embedding kullanilamadi ({e}) — anahtar kelime aramasi")


def bilgi_ara(soru: str) -> str:
    """TTbot hakkındaki bilgi tabanında (bilgi.md) arama yapar.

    Soruyla en ilgili parçaları döndürür. TTbot'un özellikleri, geliştiricisi,
    kullandığı model veya proje hakkında bir şey sorulduğunda bu aracı kullan.

    Args:
        soru: Kullanıcının bilgi tabanıyla ilgili sorusu.
    """
    if not _parcalar:
        return "Bilgi tabaninda kayitli bilgi yok."

    if _embed_kullan and _vektorler:
        soru_vektoru = vektorlestir([soru])[0]
        skorlar = [benzerlik(soru_vektoru, v) for v in _vektorler]
    else:
        kelimeler = {k.lower() for k in soru.split() if len(k) > 2}
        skorlar = [
            sum(1 for k in kelimeler if k in parca.lower())
            for parca in _parcalar
        ]

    en_iyi = sorted(range(len(_parcalar)), key=lambda i: skorlar[i], reverse=True)[:2]
    secilenler = [_parcalar[i] for i in en_iyi if skorlar[i] > 0]

    if not secilenler:
        return "Bilgi tabaninda bu soruyla ilgili bir bilgi bulamadim."

    return "\n---\n".join(secilenler)
