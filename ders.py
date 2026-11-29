import os
import requests
from io import BytesIO
from gtts import gTTS
from datetime import datetime, timedelta, timezone

TOKEN = os.environ.get("TELEGRAM_TOKEN", "").strip()
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()

# Programın başladığı gün (Gün 1)
BASLANGIC = "2026-11-30"

DERSLER = [
    ("Selamlaşmalar",
     ["hola (ola) = merhaba", "buenos días (buenos dias) = günaydın",
      "buenas noches (buenas noçes) = iyi akşamlar / iyi geceler",
      "adiós (adyos) = hoşça kal", "gracias (grasyas) = teşekkürler"],
     ["Hola, buenos días. = Merhaba, günaydın.", "Gracias, adiós. = Teşekkürler, hoşça kal."],
     "Okunuş: h harfi okunmaz (hola → ola). ch = Türkçe 'ç'. j = boğazdan gelen 'h'. ll = 'y'. ñ = 'ny'. Soru ve ünlem cümleleri ters işaretle de açılır: ¿Cómo estás? ¡Hola!"),
    ("Kendini tanıtma",
     ["yo (yo) = ben", "me llamo (me yamo) = benim adım", "soy (soy) = ben ...im",
      "mucho gusto (muço gusto) = memnun oldum", "¿cómo te llamas? (komo te yamas) = adın ne?"],
     ["Me llamo Ayşe. = Benim adım Ayşe.", "Soy estudiante. = Ben öğrenciyim."],
     "ser (olmak) fiili: yo soy, tú eres, él/ella es. İspanyolcada özne zamiri çoğu zaman düşer: 'Soy estudiante' demek yeterli."),
    ("Sayılar 1-5",
     ["uno (uno) = bir", "dos (dos) = iki", "tres (tres) = üç",
      "cuatro (kuatro) = dört", "cinco (sinko) = beş"],
     ["Tengo dos libros. = İki kitabım var.", "Son tres. = Üç tane."],
     "Sayılar isimden önce gelir ve değişmez. Tek istisna 'bir': un libro (bir kitap, eril), una casa (bir ev, dişil)."),
    ("Sayılar 6-10",
     ["seis (seys) = altı", "siete (siyete) = yedi", "ocho (oço) = sekiz",
      "nueve (nuebe) = dokuz", "diez (dyes) = on"],
     ["Tengo diez años. = On yaşındayım.", "Son las ocho. = Saat sekiz."],
     "Yaş 'tener' (sahip olmak) ile söylenir: tengo (var bende), tienes, tiene. 'Tengo diez años' kelimesi kelimesine 'on yılım var' demektir."),
    ("Ülkeler ve uyruklar",
     ["Turquía (turkia) = Türkiye", "España (espanya) = İspanya",
      "turco / turca (turko / turka) = Türk (erkek / kadın)",
      "español / española (espanyol / espanyola) = İspanyol",
      "¿de dónde eres? (de donde eres) = nerelisin?"],
     ["Soy de Turquía. = Ben Türkiye'denim.", "Ella es española. = O İspanyol (kadın)."],
     "Eril sözcükler genelde -o, dişil sözcükler -a ile biter: turco (erkek), turca (kadın). 'de' = -den/-dan anlamına gelir: soy de Turquía."),
    ("Artikeller ve eşyalar",
     ["el libro (el libro) = kitap", "la casa (la kasa) = ev", "el barco (el barko) = gemi",
      "la mesa (la mesa) = masa", "el puerto (el pwerto) = liman"],
     ["Es un libro. = Bu bir kitap.", "Es una casa. = Bu bir ev."],
     "Her isim ya erildir ya dişil. Belirli artikel: el (eril), la (dişil). Belirsiz: un (eril), una (dişil). Çoğul: los, las."),
    ("Aile",
     ["la madre (la madre) = anne", "el padre (el padre) = baba",
      "el hermano (el ermano) = erkek kardeş", "la hermana (la ermana) = kız kardeş",
      "la familia (la familya) = aile"],
     ["Mi madre es turca. = Annem Türk.", "Tu padre es español. = Baban İspanyol."],
     "İyelik sıfatları: mi (benim), tu (senin), su (onun / onların). Çoğul isimlerle: mis, tus, sus (mis hermanos = kardeşlerim)."),
    ("Renkler",
     ["rojo (roho) = kırmızı", "azul (asul) = mavi", "verde (berde) = yeşil",
      "blanco (blanko) = beyaz", "negro (negro) = siyah"],
     ["La casa es blanca. = Ev beyaz.", "El libro es rojo. = Kitap kırmızı."],
     "Sıfat isimden sonra gelir ve cinsiyete uyar: casa blanca, libro blanco. -e ya da ünsüzle bitenler değişmez: casa verde, libro verde, casa azul."),
    ("Haftanın günleri 1",
     ["lunes (lunes) = pazartesi", "martes (martes) = salı", "miércoles (miyerkoles) = çarşamba",
      "jueves (hueves) = perşembe", "viernes (byernes) = cuma"],
     ["Hoy es lunes. = Bugün pazartesi.", "Hoy es viernes. = Bugün cuma."],
     "Günler küçük harfle yazılır. Kalıp: 'Hoy es + gün' (hoy = bugün). 'Mañana es martes' = yarın salı."),
    ("Haftanın günleri 2",
     ["sábado (sabado) = cumartesi", "domingo (domingo) = pazar", "hoy (oy) = bugün",
      "mañana (manyana) = yarın", "ayer (ayer) = dün"],
     ["Hoy es sábado. = Bugün cumartesi.", "Mañana es domingo. = Yarın pazar."],
     "Gün adlarıyla 'el' kullanılır: el sábado = cumartesi günü. Çoğulda 'her' anlamı verir: los sábados = her cumartesi."),
    ("Saat",
     ["la hora (la ora) = saat / zaman", "¿Qué hora es? (ke ora es) = saat kaç?",
      "es la una (es la una) = saat bir", "son las dos (son las dos) = saat iki",
      "y media (i medya) = buçuk"],
     ["Es la una y media. = Saat bir buçuk.", "Son las tres. = Saat üç."],
     "Saat birde tekil: es la una. Diğer saatlerde çoğul: son las dos, son las tres. Buçuk için 'y media', çeyrek geçe için 'y cuarto'."),
    ("Yiyecekler",
     ["el pan (el pan) = ekmek", "la carne (la karne) = et", "el pescado (el peskado) = balık",
      "la fruta (la fruta) = meyve", "la sopa (la sopa) = çorba"],
     ["Me gusta el pescado. = Balığı severim.", "No me gusta la carne. = Eti sevmem."],
     "Hoşlanmak: 'me gusta' + tekil isim, 'me gustan' + çoğul isim. Me gustan las frutas = Meyveleri severim."),
    ("İçecekler ve kafe",
     ["el agua (el agua) = su", "el café (el kafe) = kahve", "el té (el te) = çay",
      "la leche (la leçe) = süt", "el jugo (el huko) = meyve suyu"],
     ["Quiero un café, por favor. = Bir kahve istiyorum, lütfen.", "Quiero agua. = Su istiyorum."],
     "quiero = istiyorum (querer fiili). 'por favor' = lütfen, nazik olmak için cümlenin sonuna eklenir. 'Quiero + isim' en pratik rica kalıbıdır."),
    ("Alışveriş",
     ["¿Cuánto cuesta? (kuanto kuesta) = ne kadar?", "caro (karo) = pahalı", "barato (barato) = ucuz",
      "el dinero (el dinero) = para", "la tienda (la tyenda) = dükkan"],
     ["¿Cuánto cuesta el pan? = Ekmek ne kadar?", "Es muy caro. = Çok pahalı."],
     "muy = çok, sıfatın önüne gelir: muy barato. Çoğul isimde 'cuestan' kullanılır: ¿Cuánto cuestan los libros?"),
    ("Sayılar 11-100",
     ["once (onse) = on bir", "doce (dose) = on iki", "veinte (beynte) = yirmi",
      "treinta (treynta) = otuz", "cien (syen) = yüz"],
     ["Tengo veinte años. = Yirmi yaşındayım.", "Cuesta cien euros. = Yüz euro tutuyor."],
     "31'den sonra 'y' (ve) ile birleşir: treinta y uno = otuz bir. 16-19 tek sözcüktür: dieciséis, diecisiete, dieciocho, diecinueve."),
    ("Evde",
     ["la cocina (la kosina) = mutfak", "el baño (el banyo) = banyo", "la habitación (la abitasyon) = oda",
      "la puerta (la pwerta) = kapı", "la ventana (la bentana) = pencere"],
     ["Hay una mesa en la cocina. = Mutfakta bir masa var.", "No hay ventana en el baño. = Banyoda pencere yok."],
     "'hay' = var, hem tekil hem çoğul için aynıdır. 'No hay' = yok. 'en' = -de / -da."),
    ("Şehir ve mekanlar",
     ["la ciudad (la siudad) = şehir", "la calle (la kaye) = sokak", "el banco (el banko) = banka",
      "el hospital (el ospital) = hastane", "el aeropuerto (el aeropwerto) = havalimanı"],
     ["El banco está en la calle. = Banka sokakta.", "¿Dónde está el hospital? = Hastane nerede?"],
     "Yer bildirmek için 'estar' kullanılır: yo estoy, tú estás, él está, nosotros estamos, ellos están. dónde = nerede."),
    ("Yön tarif",
     ["la derecha (la dereça) = sağ", "la izquierda (la iskyerda) = sol", "recto (rekto) = düz",
      "cerca (serka) = yakın", "lejos (lehos) = uzak"],
     ["El banco está a la derecha. = Banka sağda.", "El puerto está lejos. = Liman uzak."],
     "'a la derecha / a la izquierda' = sağda / solda. 'ir' (gitmek): voy, vas, va. 'Voy al banco' = bankaya gidiyorum (a + el = al)."),
    ("Ulaşım ve -ar fiilleri",
     ["el autobús (el autobus) = otobüs", "el tren (el tren) = tren", "el taxi (el taksi) = taksi",
      "viajar (byahar) = seyahat etmek", "hablar (ablar) = konuşmak"],
     ["Viajo en tren. = Trenle seyahat ederim.", "Hablo español. = İspanyolca konuşurum."],
     "-ar ile biten düzenli fiiller: hablo, hablas, habla, hablamos, hablan. Fiil kökü sabit kalır, sadece sonek değişir."),
    ("-er fiilleri",
     ["comer (komer) = yemek", "beber (beber) = içmek", "leer (leer) = okumak",
      "aprender (aprender) = öğrenmek", "correr (korrer) = koşmak"],
     ["Como pan. = Ekmek yerim.", "Aprendo español. = İspanyolca öğreniyorum."],
     "-er ile biten düzenli fiiller: como, comes, come, comemos, comen."),
    ("-ir fiilleri",
     ["vivir (bibir) = yaşamak", "escribir (eskribir) = yazmak", "abrir (abrir) = açmak",
      "salir (salir) = çıkmak", "subir (subir) = çıkmak / binmek"],
     ["Vivo en Estambul. = İstanbul'da yaşıyorum.", "Abro la puerta. = Kapıyı açıyorum."],
     "-ir ile biten düzenli fiiller: vivo, vives, vive, vivimos, viven. -er fiilleriyle neredeyse aynıdır, sadece 'nosotros' biçimi farklıdır."),
    ("Meslekler",
     ["el estudiante (el estudyante) = öğrenci", "el profesor (el profesor) = öğretmen",
      "el capitán (el kapitan) = kaptan", "el marinero (el marinero) = denizci",
      "el ingeniero (el inheniero) = mühendis"],
     ["Soy estudiante. = Ben öğrenciyim.", "Él es capitán. = O kaptan."],
     "Meslek söylerken 'un / una' kullanılmaz: Soy ingeniero. Dişil biçim: profesora, ingeniera. -e ile bitenler değişmez: estudiante."),
    ("İş yeri",
     ["la oficina (la ofisina) = ofis", "el trabajo (el trabaho) = iş", "la reunión (la reunyon) = toplantı",
      "el jefe (el hefe) = patron", "la empresa (la empresa) = şirket"],
     ["Tengo una reunión hoy. = Bugün bir toplantım var.", "Tengo mucho trabajo. = Çok işim var."],
     "tener = sahip olmak: tengo, tienes, tiene. 'tener que + fiil' = -meli / -malı: Tengo que trabajar = Çalışmam lazım."),
    ("Hava durumu",
     ["el sol (el sol) = güneş", "la lluvia (la yuvya) = yağmur", "el viento (el byento) = rüzgâr",
      "el frío (el frio) = soğuk", "el tiempo (el tyempo) = hava / zaman"],
     ["Hace sol. = Hava güneşli.", "Hace mucho viento. = Çok rüzgârlı."],
     "Hava durumu 'hacer' ile söylenir: hace frío (soğuk), hace calor (sıcak), hace sol, hace viento. Yağmur için: llueve = yağmur yağıyor."),
    ("Vücut ve sağlık",
     ["la cabeza (la kabesa) = baş", "la mano (la mano) = el", "el ojo (el oho) = göz",
      "el médico (el mediko) = doktor", "la salud (la salud) = sağlık"],
     ["Me duele la cabeza. = Başım ağrıyor.", "El médico está en el hospital. = Doktor hastanede."],
     "Ağrı için 'doler': tekil isimle 'me duele', çoğul isimle 'me duelen'. Me duelen los ojos = Gözlerim ağrıyor."),
    ("Giysiler",
     ["la camisa (la kamisa) = gömlek", "el pantalón (el pantalon) = pantolon", "el zapato (el sapato) = ayakkabı",
      "el abrigo (el abrigo) = palto", "la ropa (la ropa) = giysi"],
     ["Esta camisa es azul. = Bu gömlek mavi.", "Ese abrigo es caro. = Şu palto pahalı."],
     "este / esta = bu, ese / esa = şu. Eril isimle este / ese, dişil isimle esta / esa. Çoğul: estos / estas."),
    ("Seyahat ve otel",
     ["el hotel (el otel) = otel", "la reserva (la reserba) = rezervasyon", "el pasaporte (el pasaporte) = pasaport",
      "la maleta (la maleta) = bavul", "el viaje (el byahe) = yolculuk"],
     ["Tengo una reserva. = Rezervasyonum var.", "Buen viaje. = İyi yolculuklar."],
     "poder = -ebilmek: puedo, puedes, puede + fiil. Puedo hablar español = İspanyolca konuşabilirim."),
    ("Havalimanı ve liman",
     ["el vuelo (el buelo) = uçuş", "el billete (el biyete) = bilet", "la llegada (la yegada) = varış",
      "la salida (la salida) = çıkış / kalkış", "el muelle (el mueye) = rıhtım"],
     ["Necesito un billete. = Bir bilete ihtiyacım var.", "El muelle está cerca. = Rıhtım yakın."],
     "necesitar = ihtiyaç duymak: necesito + isim ya da fiil. Necesito el pasaporte = Pasaporta ihtiyacım var."),
    ("Soru kelimeleri",
     ["¿qué? (ke) = ne", "¿quién? (kyen) = kim", "¿dónde? (donde) = nerede",
      "¿cuándo? (kuando) = ne zaman", "¿por qué? (por ke) = neden"],
     ["¿Dónde vives? = Nerede yaşıyorsun?", "¿Por qué estudias español? = Neden İspanyolca çalışıyorsun?"],
     "Soru sözcükleri aksan alır (qué, dónde, cuándo). 'porque' (bitişik, aksansız) = çünkü: Porque me gusta."),
    ("Olumsuzluk ve tekrar",
     ["no (no) = hayır / değil", "sí (si) = evet", "nunca (nunka) = asla",
      "también (tambyen) = de / da (aynı şekilde)", "tampoco (tampoko) = de değil"],
     ["No hablo francés. = Fransızca konuşmam.", "Yo tampoco. = Ben de konuşmam."],
     "Olumsuzluk için fiilin önüne 'no' gelir: no como carne. Çift olumsuzluk normaldir: Nunca como carne = No como carne nunca. 🎉 30 günü tamamladın!"),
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


def ispanyolca_kisim(satir):
    # "hola (ola) = merhaba" -> "hola"
    return satir.split(" (")[0].replace(" / ", ", ").strip()


def ornek_ispanyolca(satir):
    # "Hola, buenos días. = Merhaba." -> "Hola, buenos días."
    return satir.split(" = ")[0].strip()


def ses_uret(metinler, yavas_once=False):
    ses = BytesIO()
    for m in metinler:
        sira = (True, False) if yavas_once else (False, True)
        for yavas in sira:
            gTTS(text=m, lang="es", tld="com.mx", slow=yavas).write_to_fp(ses)
    ses.seek(0)
    return ses


def ses_gonder(ses, dosya_adi, baslik):
    r = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendAudio",
        data={"chat_id": CHAT_ID, "title": baslik, "performer": "İspanyolca"},
        files={"audio": (dosya_adi, ses, "audio/mpeg")},
    )
    print(r.status_code, r.text[:200])
    r.raise_for_status()


if gun > len(DERSLER):
    gonder(
        "🎉 30 günlük başlangıç programını bitirdin! "
        "Sıradaki seviye için programı birlikte genişletelim."
    )
    raise SystemExit

tema, kelimeler, ornekler, gramer = DERSLER[gun - 1]

mesaj = f"🇪🇸 Gün {gun}/{len(DERSLER)}: {tema}\n\n"
mesaj += "📝 Günün 5 kelimesi\n"
mesaj += "\n".join(f"{i + 1}) {k}" for i, k in enumerate(kelimeler))
mesaj += "\n\n💬 Örnek cümleler\n" + "\n".join(f"• {o}" for o in ornekler)
mesaj += f"\n\n📘 Dilbilgisi ipucu\n{gramer}"

gonder(mesaj)

try:
    kelime_metinleri = [ispanyolca_kisim(k) for k in kelimeler]
    ses_gonder(
        ses_uret(kelime_metinleri),
        f"gun{gun}_kelimeler.mp3",
        f"Gün {gun}: kelimeler",
    )
    ornek_metinleri = [ornek_ispanyolca(o) for o in ornekler]
    ses_gonder(
        ses_uret(ornek_metinleri, yavas_once=True),
        f"gun{gun}_ornekler.mp3",
        f"Gün {gun}: örnek cümleler",
    )
except Exception as hata:
    print("Ses gönderilemedi:", hata)
