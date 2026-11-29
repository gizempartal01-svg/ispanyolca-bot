import os
import requests
import anthropic
from datetime import datetime, timedelta, timezone

TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")
API_KEY = os.environ.get("ANTHROPIC_API_KEY")

# Programın başladığı gün (GG: Gün 1). İstediğin tarihe değiştirebilirsin.
BASLANGIC = "2026-11-30"
# Her derse bir "denizci kelimesi" satırı eklemek istemezsen False yap.
DENIZCI_KELIME = True

PROGRAM = [
    ("Selamlaşmalar", "Okunuş kuralları ve ¿ ? ¡ ! işaretleri"),
    ("Kendini tanıtma", "ser fiili (soy, eres, es)"),
    ("Sayılar 1-10", "Sayıların kullanımı ve yaş söyleme"),
    ("Ülkeler ve uyruklar", "İsimlerde eril/dişil (-o / -a)"),
    ("Eşyalar", "Artikeller: el, la, un, una"),
    ("Aile", "İyelik sıfatları: mi, tu, su"),
    ("Renkler", "Sıfat uyumu (cinsiyet ve çoğul)"),
    ("Günler ve aylar", "Tarih söyleme"),
    ("Saat", "¿Qué hora es?"),
    ("Yiyecekler", "gustar fiili (hoşlanmak)"),
    ("İçecekler ve kafe", "quiero ve me gustaría ile rica etme"),
    ("Alışveriş", "Sayılar 11-100, ¿Cuánto cuesta?"),
    ("Evdeki eşyalar", "hay (var / yok)"),
    ("Şehir ve mekanlar", "estar ile yer bildirme"),
    ("Yön tarif", "ir fiili ve a edatı"),
    ("Ulaşım", "-ar ile biten düzenli fiiller (hablar)"),
    ("Günlük rutin 1", "-er ile biten düzenli fiiller (comer)"),
    ("Günlük rutin 2", "-ir ile biten düzenli fiiller (vivir)"),
    ("Meslekler", "ser ile meslek söyleme"),
    ("İş yeri", "tener fiili ve tener que"),
    ("Hava durumu", "hace ve está ile hava anlatma"),
    ("Vücut ve sağlık", "doler fiili"),
    ("Giysiler", "İşaret sıfatları: este, ese"),
    ("Seyahat ve otel", "poder ve reservar"),
    ("Havalimanı ve liman", "necesitar fiili"),
    ("Karşıt sıfatlar", "muy, más, menos ile kıyaslama"),
    ("Soru kelimeleri", "qué, quién, dónde, cuándo, por qué"),
    ("Olumsuz cümleler", "no, nunca, tampoco"),
    ("Yakın gelecek", "ir a + fiil"),
    ("Tekrar günü", "İlk 29 günün kısa tekrarı"),
]

tr = timezone(timedelta(hours=3))
bugun = datetime.now(tr).date()
baslangic = datetime.strptime(BASLANGIC, "%Y-%m-%d").date()
gun = max(1, (bugun - baslangic).days + 1)


def gonder(metin):
    r = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": metin[:4000]},
    )
    print(r.status_code, r.text[:200])
    r.raise_for_status()


if gun > len(PROGRAM):
    gonder(
        "🎉 30 günlük başlangıç programını bitirdin! "
        "Sıradaki seviye için müfredatı birlikte genişletelim."
    )
    raise SystemExit

tema, gramer = PROGRAM[gun - 1]

denizci = (
    "\n⚓ Denizci kelimesi: temayla ilgili ya da denizcilik/liman alanından "
    "1 İspanyolca kelime, okunuşu ve Türkçesi."
    if DENIZCI_KELIME
    else ""
)

prompt = f"""Sen Türkçe konuşan bir öğrenciye sıfırdan İspanyolca öğreten sabırlı bir öğretmensin.
Bugün {gun}. gün. Tema: {tema}. Dilbilgisi konusu: {gramer}.

Telegram için DÜZ METİN yaz (markdown, yıldız, diyez kullanma). Şu biçimde yaz:

🇪🇸 Gün {gun}: {tema}

📝 Günün 5 kelimesi
Her kelime için: İspanyolca (Türkçe okunuş) = Türkçe anlam
Altına bir örnek cümle ve Türkçe çevirisi.

📘 Dilbilgisi ipucu: {gramer}
3-4 cümlelik sade bir açıklama ve 2 örnek cümle (çevirileriyle).
{denizci}

Kurallar: Başlangıç seviyesinde kal, kısa cümleler kullan. Toplam metin 1800 karakteri geçmesin.
Emin olmadığın bir bilgiyi yazma. Okunuşları Türkçe okuyuşa göre yaz."""

client = anthropic.Anthropic(api_key=API_KEY)
cevap = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=1500,
    messages=[{"role": "user", "content": prompt}],
)
gonder(cevap.content[0].text)
