# TTbot

Google Gemini API'si üzerinde çalışan, Türkçe konuşan bir sohbet botu.
Konsolda (`bot.py`) ve Telegram'da (`telegram_bot.py`) çalışır.

## Özellikler

- Sohbet hafızası (konsolda tek sohbet, Telegram'da kullanıcı başına)
- Araç çağrısı (function calling) ile 4 yetenek:
  - `saat_kac` — şehir saatini ve tarihini döndürür
  - `topla` — iki sayıyı toplar
  - `bilgi_ara` — RAG ile `bilgi.md` üzerinde anlamsal arama yapar
  - `internet_arama` — Tavily API'siyle internette güncel bilgi arar
- RAG: `bilgi.md` parçalanır, Gemini embedding ile vektörleştirilir ve
  bellekte tutulur; embedding kullanılamazsa anahtar kelime aramasına düşer
- Telegram tarafında `/start` ve `/reset` komutları
- Model adı ve `temperature` `.env` üzerinden ayarlanır (kod değişikliği gerekmez)

## Dosya yapısı

| Dosya | Görev |
|---|---|
| `bot.py` | Konsol arayüzü, Gemini sohbeti |
| `telegram_bot.py` | Telegram botu (`python-telegram-bot`) |
| `araclar.py` | Araç fonksiyonları (iki bot tarafından ortak kullanılır) |
| `rag.py` | Bilgi tabanı hazırlığı (parçalama, embedding, arama) |
| `bilgi.md` | Botun bilgi tabanı (RAG kaynağı) |
| `.env.example` | Ortam değişkenleri şablonu |
| `.gitignore` | `.env`, `.venv`, `__pycache__` vb. hariç tutulur |

## Kurulum

Python 3.9+ gerekir.

```bash
python -m venv .venv
source .venv/bin/activate
pip install google-genai python-dotenv httpx python-telegram-bot
```

`.env.example` dosyasını `.env` olarak kopyalayıp değerleri doldur:

```bash
cp .env.example .env
```

```
GEMINI_API_KEY=...
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_TEMPERATURE=0.7
TELEGRAM_BOT_TOKEN=...
TAVILY_API_KEY=...
```

| Değişken | Gerekli mi | Açıklama |
|---|---|---|
| `GEMINI_API_KEY` | Evet | Google AI Studio anahtarı |
| `GEMINI_MODEL` | Hayır | Varsayılan: `gemini-3.5-flash-lite` |
| `GEMINI_TEMPERATURE` | Hayır | Varsayılan: `0.7` |
| `TELEGRAM_BOT_TOKEN` | Telegram için | @BotFather'dan alınır |
| `TAVILY_API_KEY` | İnternet araması için | https://tavily.com — boşsa `internet_arama` "yapılandırılmamış" mesajı döndürür |

## Kullanım

Konsol botu:

```bash
python bot.py
```

Çıkmak için `q` (veya `quit` / `exit`) yaz.

Telegram botu:

```bash
python telegram_bot.py
```

Telegram'da botuna `/start` yaz; hafızayı sıfırlamak için `/reset`.

## Notlar

- `internet_arama` Tavily'nin `/search` uç noktasını kullanır; özet (`answer`)
  ve en iyi 5 sonucun başlık + içerik + URL'sini döndürür. İstek başarısız
  olursa modele açık bir hata mesajı verilir, böylece bot bilgi uydurmaz.
- `bilgi.md` açılışta bir kez işlenir; dosyayı değiştirdikten sonra botu
  yeniden başlatmak gerekir.
- Bilmediği konularda bot "bilmiyorum" der; kullanıcı sormadan geliştirici
  bilgisi paylaşmaz.
