#!/usr/bin/env python3
"""Pia site generator. Content lives in content/*.json, pages in 8 languages.
Run: python3 tools/build.py  (writes static HTML, sitemap, robots, CNAME)"""
import hashlib
import html
import json
import pathlib

ROOT = pathlib.Path.home() / "workspace/pia-site"
BASE = "https://pia-digital-person.surge.sh"
LANGS = ["de", "en", "tr", "ar", "hi", "cs", "uk", "ru"]
PAGES = ["home", "everything", "calls", "docs", "quickstart", "line",
         "platforms", "home-device", "connectors", "plans",
         "privacy", "faq", "impressum", "datenschutz", "game", "download"]
SLUG = {"home": "", "calls": "anrufe", "home-device": "pia-home",
        "connectors": "verbindungen", "plans": "plaene",
        "privacy": "sicherheit", "faq": "fragen",
        "impressum": "impressum", "datenschutz": "datenschutz",
        "game": "spiel", "everything": "alles", "docs": "doku",
        "quickstart": "start", "line": "leitung", "platforms": "plattformen", "download": "download"}
NAV_PAGES = ["home", "everything", "calls", "docs", "platforms",
             "home-device", "connectors", "plans", "privacy", "faq", "game", "download"]
NAV = {
    "de": ["Start", "Alles", "Anrufe", "Doku", "Plattformen", "Pia Home", "Verbindungen", "Pläne", "Sicherheit", "Fragen", "Spiel", "Download"],
    "en": ["Home", "Everything", "Calls", "Docs", "Platforms", "Pia Home", "Connections", "Plans", "Privacy", "FAQ", "Game", "Download"],
    "tr": ["Ana sayfa", "Her şey", "Aramalar", "Belgeler", "Platformlar", "Pia Home", "Bağlantılar", "Planlar", "Gizlilik", "Sorular", "Oyun", "İndir"],
    "ar": ["الرئيسية", "كل شي", "المكالمات", "الدوكمنتيشن", "المنصات", "بيت Pia", "الموصلات", "الخطط", "الأمان", "الأسئلة", "اللعبة", "التنزيل"],
    "hi": ["होम", "सब कुछ", "कॉल", "दस्तावेज़", "प्लेटफ़ॉर्म", "Pia Home", "कनेक्शन", "प्लान", "गोपनीयता", "सवाल", "खेल", "डाउनलोड"],
    "cs": ["Domů", "Všechno", "Hovory", "Dokumentace", "Platformy", "Pia Home", "Propojení", "Plány", "Soukromí", "Otázky", "Hra", "Stáhnout"],
    "uk": ["Головна", "Усе", "Дзвінки", "Документація", "Платформи", "Pia Home", "Підключення", "Плани", "Приватність", "Питання", "Гра", "Завантажити"],
    "ru": ["Главная", "Всё", "Звонки", "Документация", "Платформы", "Pia Home", "Подключения", "Планы", "Приватность", "Вопросы", "Игра", "Скачать"],
}
# Small interface words per language: skip link, menu, language nav, rights, game reset.
UI = {
    "de": ("Zum Inhalt", "Menü", "Sprache", "Alle Rechte vorbehalten.", "Neu mischen"),
    "en": ("Skip to content", "Menu", "Language", "All rights reserved.", "Shuffle again"),
    "tr": ("İçeriğe geç", "Menü", "Dil", "Tüm hakları saklıdır.", "Yeniden karıştır"),
    "ar": ("روح للمحتوى", "القائمة", "اللغة", "كل الحقوق محفوظة.", "اخلط من جديد"),
    "hi": ("सामग्री पर जाएँ", "मेनू", "भाषा", "सर्वाधिकार सुरक्षित।", "फिर से मिलाएँ"),
    "cs": ("Přejít na obsah", "Menu", "Jazyk", "Všechna práva vyhrazena.", "Zamíchat znovu"),
    "uk": ("До вмісту", "Меню", "Мова", "Усі права захищено.", "Перемішати знову"),
    "ru": ("К содержанию", "Меню", "Язык", "Все права защищены.", "Перемешать снова"),
}
# Call words per language: status, chapter, notes, hang up, mute, speaker, you.
# The site is one running call with Pia. Every page is a chapter of it.
CALL = {
    "de": ("Beispiel-Gespräch, kein echter Anruf", "Kapitel", "Notizen aus dem Gespräch", "Auflegen", "Stumm", "Lautsprecher", "Du"),
    "en": ("Example conversation, not a real call", "Chapter", "Notes from the call", "Hang up", "Mute", "Speaker", "You"),
    "tr": ("Örnek görüşme, gerçek arama değil", "Bölüm", "Görüşme notları", "Kapat", "Sessiz", "Hoparlör", "Sen"),
    "ar": ("مثال محادثة، مو مكالمة حقيقية", "الفصل", "ملاحظات من المكالمة", "إنهاء المكالمة", "كتم", "مكبر الصوت", "أنت"),
    "hi": ("उदाहरण बातचीत, असली कॉल नहीं", "अध्याय", "कॉल के नोट्स", "कॉल समाप्त करें", "म्यूट", "स्पीकर", "आप"),
    "cs": ("Ukázkový rozhovor, ne skutečný hovor", "Kapitola", "Poznámky z hovoru", "Zavěsit", "Ztlumit", "Reproduktor", "Vy"),
    "uk": ("Приклад розмови, не справжній дзвінок", "Розділ", "Нотатки з дзвінка", "Завершити", "Вимкнути звук", "Гучномовець", "Ви"),
    "ru": ("Пример разговора, не настоящий звонок", "Глава", "Заметки из звонка", "Завершить", "Без звука", "Динамик", "Вы"),
}
# Browsing words: contents, key points, prev/next, all chapters.
BROWSE = {
    "de": ("Auf dieser Seite", "Kurz gesagt", "Zurück", "Weiter", "Alle Kapitel"),
    "en": ("On this page", "In short", "Back", "Next", "All chapters"),
    "tr": ("Bu sayfada", "Kısaca", "Geri", "İleri", "Tüm bölümler"),
    "ar": ("بهالصفحة", "باختصار", "السابق", "التالي", "كل الفصول"),
    "hi": ("इस पेज पर", "संक्षेप में", "पीछे", "आगे", "सभी अध्याय"),
    "cs": ("Na této stránce", "Stručně", "Zpět", "Další", "Všechny kapitoly"),
    "uk": ("На цій сторінці", "Коротко", "Назад", "Далі", "Усі розділи"),
    "ru": ("На этой странице", "Коротко", "Назад", "Далее", "Все главы"),
}
LANG_NAMES = {"de": "Deutsch", "en": "English", "tr": "Türkçe", "ar": "العربية",
              "hi": "हिन्दी", "cs": "Čeština", "uk": "Українська", "ru": "Русский"}
NAV_LABEL = {"de": "Hauptnavigation", "en": "Main navigation", "tr": "Ana gezinme",
             "ar": "التنقل الرئيسي", "hi": "मुख्य नेविगेशन", "cs": "Hlavní navigace",
             "uk": "Головна навігація", "ru": "Главная навигация"}
LEGAL_LABEL = {"de": "Rechtliches", "en": "Legal", "tr": "Yasal", "ar": "قانوني",
               "hi": "कानूनी", "cs": "Právní", "uk": "Правове", "ru": "Правовое"}
MOVES = {"de": "Züge", "en": "Moves", "tr": "Hamle", "ar": "الحركات",
         "hi": "चालें", "cs": "Tahy", "uk": "Ходи", "ru": "Ходы"}
GAME_READY = {"de": "Bereit. Dreh die erste Karte um.", "en": "Ready. Flip the first card.",
              "tr": "Hazır. İlk kartı çevir.", "ar": "جاهزة. اقلب أول بطاقة.",
              "hi": "तैयार। पहला कार्ड पलटो।", "cs": "Připraveno. Otoč první kartu.",
              "uk": "Готово. Переверни першу картку.", "ru": "Готово. Переверни первую карточку."}
NO_JS_GAME = {
    "de": "Das Spiel braucht JavaScript. Alles andere auf dieser Seite geht auch ohne.",
    "en": "The game needs JavaScript. Everything else on this page works without it.",
    "tr": "Oyun JavaScript ister. Bu sayfadaki her şey onsuz da çalışır.",
    "ar": "اللعبة تحتاج جافاسكربت. كل شي ثاني بالصفحة يشتغل بدونها.",
    "hi": "खेल के लिए JavaScript चाहिए। इस पेज पर बाकी सब उसके बिना भी चलता है।",
    "cs": "Hra potřebuje JavaScript. Všechno ostatní na této stránce funguje i bez něj.",
    "uk": "Грі потрібен JavaScript. Усе інше на цій сторінці працює і без нього.",
    "ru": "Игре нужен JavaScript. Всё остальное на этой странице работает и без него.",
}
# Hero words per language: kicker, title, lead, start-call, everything, plans.
# The home page opens like a person, not like chapter one of a transcript.
HERO = {
    "de": ("Hallo, ich bin Pia", "Ich nehme dir Arbeit ab. Und ich lerne, selbst anzurufen.",
           "Deine digitale Sekretärin auf dem Handy: Ich spreche mit dir, erinnere mich an deine Leute, arbeite im Hintergrund und soll mit deiner Nummer anrufen, sobald der erste echte Anruf bewiesen ist.",
           "So ruft Pia an", "Alles ansehen", "Pläne"),
    "en": ("Hello, I am Pia", "I take work off your hands. And I am learning to make the calls.",
           "Your digital secretary on your phone: I talk with you, remember your people, work in the background and should call on your own number once the first real call is proven.",
           "How Pia calls", "See everything", "Plans"),
    "tr": ("Merhaba, ben Pia", "Her şeyi yaparım. Telefon da açarım.",
           "Telefonundaki dijital sekreterin: Seninle konuşurum, insanlarını hatırlarım, arka planda çalışırım ve senin numaranla ararım.",
           "Pia nasıl arar", "Her şeyi gör", "Planlar"),
    "ar": ("أهلاً، أنا Pia", "بشيل عنك شغل. وعم أتعلم أتصل بنفسي.",
           "سكرتيرتك الرقمية على جوالك: بحكي معك، بتذكّر ناسك، بشتغل بالخلفية، ولازم تتصل برقمك أنت بس يثبت أول اتصال حقيقي.",
           "كيف تتصل Pia", "شوف كل شي", "الخطط"),
    "hi": ("नमस्ते, मैं Pia हूँ", "मैं सब करती हूँ। और कॉल भी करती हूँ।",
           "आपके फोन पर आपकी डिजिटल सेक्रेटरी: मैं आपसे बात करती हूँ, आपके लोगों को याद रखती हूँ, पृष्ठभूमि में काम करती हूँ और आपके नंबर से कॉल करती हूँ।",
           "Pia कॉल कैसे करती है", "सब कुछ देखें", "प्लान"),
    "cs": ("Ahoj, jsem Pia", "Udělám všechno. A taky volám.",
           "Vaše digitální sekretářka v telefonu: Mluvím s vámi, pamatuji si vaše lidi, pracuji na pozadí a volám z vašeho čísla.",
           "Jak Pia volá", "Vidět všechno", "Plány"),
    "uk": ("Привіт, я Pia", "Я роблю все. І телефоную теж.",
           "Ваша цифрова секретарка у телефоні: я розмовляю з вами, пам’ятаю ваших людей, працюю у фоні й телефоную з вашого номера.",
           "Як телефонує Pia", "Подивитися все", "Плани"),
    "ru": ("Привет, я Pia", "Я делаю всё. И звоню тоже.",
           "Ваш цифровой секретарь в телефоне: я разговариваю с вами, помню ваших людей, работаю в фоне и звоню с вашего номера.",
           "Как звонит Pia", "Посмотреть всё", "Планы"),
}

# Product-stage chat per language: you ask, Pia does it and reports back.
SHOWCASE = {
    "de": ("Ruf die Praxis an und buch mir einen Termin.", "Beispiel, noch kein echter Anruf: Dienstag, 14:00 Uhr wäre der Termin. Ich erinnere dich vorher."),
    "en": ("Call the clinic and book me an appointment.", "Example, not a real call yet: Tuesday, 2:00 pm would be the appointment. I will remind you before."),
    "tr": ("Kliniği ara ve bana randevu al.", "Örnek, henüz gerçek arama değil: Salı 14:00 randevu olur. Önceden hatırlatırım."),
    "ar": ("اتصلي بالعيادة واحجزيلي موعد.", "مثال، لسا مو مكالمة حقيقية: الموعد يكون الثلاثاء الساعة 2. بذكّرك قبلها."),
    "hi": ("क्लिनिक को कॉल करके मेरे लिए अपॉइंटमेंट बुक करो।", "उदाहरण, अभी असली कॉल नहीं: मंगलवार दोपहर 2 बजे अपॉइंटमेंट होगा। पहले याद दिला दूँगी।"),
    "cs": ("Zavolej do ordinace a objednej mě.", "Ukázka, ještě ne skutečný hovor: termín by byl v úterý ve 14:00. Předem ti to připomenu."),
    "uk": ("Зателефонуй у клініку й запиши мене.", "Приклад, ще не справжній дзвінок: запис був би у вівторок о 14:00. Нагадаю заздалегідь."),
    "ru": ("Позвони в клинику и запиши меня.", "Пример, ещё не настоящий звонок: запись была бы во вторник в 14:00. Напомню заранее."),
}

# Stranger first-open: a no-install door plus the honest v0 status,
# right in the hero, before any download decision.
TRY_WEB = {"de": "Gratis im Browser testen", "en": "Try free in your browser",
           "tr": "Tarayıcıda ücretsiz dene", "ar": "جرّب مجاناً بالمتصفح",
           "hi": "ब्राउज़र में मुफ़्त आज़माएँ", "cs": "Vyzkoušet zdarma v prohlížeči",
           "uk": "Спробувати безкоштовно у браузері", "ru": "Попробовать бесплатно в браузере"}
HONEST = {
    "de": "Vorabversion (v0): Chat geht schon gratis, ohne Konto. Der erste echte Anruf ist noch nicht bewiesen. Die App gibt es für Android, im Browser geht Pia auf jedem Handy.",
    "en": "Pre-release (v0): chat already works free, no account. The first real call is not proven yet. The app is for Android; in the browser Pia works on any phone.",
    "tr": "Ön sürüm (v0): Sohbet şimdiden ücretsiz, hesap yok. İlk gerçek arama henüz kanıtlanmadı. Uygulama Android için; tarayıcıda Pia her telefonda çalışır.",
    "ar": "نسخة تجريبية (v0): الشات يشتغل مجاناً وبلا حساب. أول مكالمة حقيقية لسا ما ثبتت. التطبيق لأندرويد، وبالمتصفح Pia تشتغل على أي جوال.",
    "hi": "प्री-रिलीज़ (v0): चैट अभी से मुफ़्त है, खाता नहीं चाहिए। पहली असली कॉल अभी साबित नहीं हुई। ऐप Android के लिए है; ब्राउज़र में Pia हर फोन पर चलती है।",
    "cs": "Předběžná verze (v0): chat už funguje zdarma, bez účtu. První skutečný hovor ještě není prokázaný. Aplikace je pro Android; v prohlížeči Pia funguje na každém telefonu.",
    "uk": "Попередня версія (v0): чат уже працює безкоштовно, без акаунта. Перший справжній дзвінок ще не доведено. Застосунок для Android; у браузері Pia працює на кожному телефоні.",
    "ru": "Предварительная версия (v0): чат уже работает бесплатно, без аккаунта. Первый настоящий звонок ещё не доказан. Приложение для Android; в браузере Pia работает на любом телефоне.",
}
# Real APK facts (aapt2 dump badging pia-0.7.1.apk): minSdk 30, arm64 only.
APK_REQ = {
    "de": "Voraussetzung: Android 11 oder neuer, 64-Bit-Handy (fast alle Handys seit 2019). Kein iPhone? Dann nimm Pia im Browser, ganz ohne Installation.",
    "en": "Needs: Android 11 or newer, 64-bit phone (almost every phone since 2019). No iPhone version yet: use Pia in your browser, no install.",
    "tr": "Gerekli: Android 11 veya üstü, 64-bit telefon (2019'dan beri neredeyse hepsi). iPhone sürümü yok: Pia'yı tarayıcıda kullan, kurulum yok.",
    "ar": "يحتاج: أندرويد 11 أو أحدث، جوال 64-بت (تقريباً كل الجوالات من 2019). ما في نسخة آيفون لسا: استعمل Pia بالمتصفح بلا تثبيت.",
    "hi": "चाहिए: Android 11 या नया, 64-बिट फोन (2019 से लगभग हर फोन)। iPhone संस्करण अभी नहीं: Pia ब्राउज़र में चलाएँ, इंस्टॉल नहीं।",
    "cs": "Potřeba: Android 11 nebo novější, 64bitový telefon (skoro každý od 2019). Verze pro iPhone zatím není: použijte Pia v prohlížeči, bez instalace.",
    "uk": "Потрібно: Android 11 або новіший, 64-бітний телефон (майже кожен з 2019). Версії для iPhone ще немає: Pia у браузері, без встановлення.",
    "ru": "Нужно: Android 11 или новее, 64-битный телефон (почти каждый с 2019). Версии для iPhone пока нет: Pia в браузере, без установки.",
}

CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; "
       "font-src 'self'; img-src 'self' data:; connect-src 'none'; "
       "object-src 'none'; base-uri 'self'; form-action 'none'")
PERMISSIONS = "camera=(), microphone=(), geolocation=(), payment=(), usb=()"


def load():
    data = {}
    for name in ("de-en-tr-ar.json", "hi-cs-uk-ru.json"):
        raw = json.loads((ROOT / "content" / name).read_text())
        for lang, value in raw.items():
            data[lang] = value.get("pages", value) if isinstance(value, dict) else value
    for name in ("expand-de-en-tr-ar.json", "expand-hi-cs-uk-ru.json", "download.json"):
        path = ROOT / "content" / name
        if not path.exists():
            continue
        for lang, extra in json.loads(path.read_text()).items():
            for page, content in extra.items():
                if page == "append":
                    for target, rows in content.items():
                        data[lang][target].setdefault("sections", []).extend(rows)
                else:
                    data[lang][page] = content
    return data


def url(lang, page):
    slug = SLUG[page]
    return f"{BASE}/{lang}/" + (f"{slug}/" if slug else "")


def rel(lang, page):
    slug = SLUG[page]
    return f"/{lang}/" + (f"{slug}/" if slug else "")


def esc(value):
    return html.escape(str(value), quote=True)


# The button label in the content names this destination. Keep both in sync:
# a button that says "see the plans" must land on the plans page.
CTA_TARGET = {"home": "everything", "everything": "calls", "calls": "docs",
              "docs": "quickstart", "quickstart": "line", "line": "platforms",
              "platforms": "plans", "home-device": "calls",
              "connectors": "privacy", "plans": "faq", "privacy": "datenschutz",
              "faq": "plans", "impressum": "home", "datenschutz": "home", "download": "faq"}


# Honest status notes: legal pages are drafts until address/contact are
# final; Free needs no account, key or personal data, ever.
LEGAL_DRAFT = {
    "de": "Entwurf: Adresse und Kontakt stehen noch nicht endgültig fest. Diese Seite wird vor dem Verkauf vervollständigt.",
    "en": "Draft: address and contact details are not final yet. This page will be completed before any sale.",
    "tr": "Taslak: adres ve iletişim bilgileri henüz kesin değil. Bu sayfa satıştan önce tamamlanacak.",
    "ar": "مسودة: العنوان وبيانات التواصل لسا مو نهائية. هالصفحة بتتكمل قبل أي بيع.",
    "hi": "ड्राफ़्ट: पता और संपर्क विवरण अभी अंतिम नहीं हैं। बिक्री से पहले यह पेज पूरा किया जाएगा।",
    "cs": "Návrh: adresa a kontaktní údaje ještě nejsou konečné. Tato stránka bude před prodejem doplněna.",
    "uk": "Чернетка: адреса й контактні дані ще не остаточні. Цю сторінку буде завершено перед продажем.",
    "ru": "Черновик: адрес и контактные данные ещё не окончательные. Эта страница будет завершена перед продажей.",
}
FREE_NOTE = {
    "de": "Free ist komplett gratis: ohne Konto, ohne Schlüssel, ohne deine Daten. Pia ist eine Vorabversion (v0).",
    "en": "Free is completely free: no account, no key, none of your data. Pia is a pre-release (v0).",
    "tr": "Free tamamen ücretsiz: hesap yok, anahtar yok, verin yok. Pia bir ön sürüm (v0).",
    "ar": "Free مجاني بالكامل: بدون حساب، بدون مفتاح، بدون بياناتك. Pia نسخة تجريبية (v0).",
    "hi": "Free पूरी तरह मुफ़्त है: कोई खाता नहीं, कोई कुंजी नहीं, आपका डेटा नहीं। Pia एक प्री-रिलीज़ (v0) है।",
    "cs": "Free je úplně zdarma: bez účtu, bez klíče, bez vašich dat. Pia je předběžná verze (v0).",
    "uk": "Free повністю безкоштовний: без акаунта, без ключа, без ваших даних. Pia — попередня версія (v0).",
    "ru": "Free полностью бесплатный: без аккаунта, без ключа, без ваших данных. Pia — предварительная версия (v0).",
}


def release_info():
    """APK facts from the real file. No file, no button, no invented hash."""
    apk = ROOT / "assets" / "pia.apk"
    if not apk.exists():
        return None
    meta = {}
    rel = ROOT / "content" / "release.json"
    if rel.exists():
        meta = json.loads(rel.read_text())
    digest = hashlib.sha256(apk.read_bytes()).hexdigest()
    version = meta.get("version", "")
    versioned = ROOT / "assets" / f"pia-{version}.apk"
    # The shown hash must be the hash of the file the button downloads.
    if not version or not versioned.exists():
        return None
    if hashlib.sha256(versioned.read_bytes()).hexdigest() != digest:
        return None
    if meta.get("sha256") and meta["sha256"] != digest:
        return None
    return {"version": version, "size_mb": apk.stat().st_size / 1048576,
            "sha256": digest}


def download_block(lang, content):
    info = release_info()
    if info is None:
        return f'<section class="notes"><p>{esc(content.get("dl_notyet", ""))}</p></section>'
    return (
        '<section class="notes download-box">'
        f'<a class="hero-btn hero-btn-main download-btn" href="/assets/pia-{info["version"]}.apk" download>'
        f'{esc(content.get("dl_button", "APK"))}</a>'
        f'<p class="download-meta">{esc(content.get("dl_version", ""))} {esc(info["version"])}'
        f' · {esc(content.get("dl_size", ""))} {info["size_mb"]:.1f} MB'
        f' · {esc(content.get("dl_sha", "SHA-256"))} <code>{info["sha256"]}</code></p>'
        f'<p>{esc(APK_REQ[lang])}</p>'
        '<p><a class="hero-btn" href="/app/">Pia Web</a></p></section>')


def cta_href(lang, page):
    if page == "game":
        return "#spiel"
    return rel(lang, CTA_TARGET[page])


def page_html(data, lang, page):
    content = data[lang][page]
    skip, menu, language, rights, reset = UI[lang]
    rtl = ' dir="rtl"' if lang == "ar" else ""
    title = content.get("title", "Pia")
    description = content.get("description", "")
    alts = "\n".join(
        f'<link rel="alternate" hreflang="{l}" href="{url(l, page)}">' for l in LANGS)
    nav = "".join(
        f'<a href="{rel(lang, p)}"{" aria-current=\"page\"" if p == page else ""}>'
        f'{esc(NAV[lang][i])}</a>'
        for i, p in enumerate(NAV_PAGES))
    lang_links = "".join(
        f'<a href="{rel(l, page)}" hreflang="{l}" lang="{l}" data-lang="{l}"'
        f'{" aria-current=\"true\"" if l == lang else ""}>'
        f'<span>{LANG_NAMES[l]}</span><span aria-hidden="true">{l.upper()}</span></a>'
        for l in LANGS)
    langs = (f'<details class="lang-menu" data-lang-menu>'
             f'<summary aria-label="{esc(language)}: {LANG_NAMES[lang]}">'
             f'<span aria-hidden="true">◎</span> {lang.upper()}'
             f'<span class="lang-caret" aria-hidden="true">▾</span></summary>'
             f'<nav aria-label="{esc(language)}">{lang_links}</nav></details>')
    status, chapter, notes, hangup, mute, speaker, you = CALL[lang]
    toc_word, short_word, prev_word, next_word, all_word = BROWSE[lang]
    chapter_no = PAGES.index(page) + 1
    # Legendary original: live-call transcript turns and Pia notes.
    rows = [x for x in content.get("sections", []) if x.get("h") and x.get("p")]
    sections = "".join(
        f'<section class="turn"><p class="turn-who">Pia</p>'
        f'<div class="speech"><h2>{esc(x["h"])}</h2><p>{esc(x["p"])}</p></div>'
        f'<p class="turn-time" aria-hidden="true">00:{i+1:02d}</p></section>'
        for i, x in enumerate(rows))
    toc = ""
    bullets = ""
    items = [b for b in content.get("bullets", []) if str(b).strip()]
    if items:
        bullets = (f'<section class="notes"><h2 class="notes-h">{esc(notes)}</h2><ul>'
                   + "".join(f'<li>{esc(b)}</li>' for b in items) + "</ul></section>")
    pager = ""; chapter_list = ""
    hub = ""
    if page == "docs":
        hub_pages = ["quickstart", "line", "platforms", "connectors", "plans", "privacy", "faq", "everything", "calls"]
        hub = ('<nav class="notes doc-hub" aria-label="Docs"><ul>' + "".join(f'<li><a href="{rel(lang, p)}">{esc(data[lang][p]["h1"])}</a></li>' for p in hub_pages) + "</ul></nav>")
    game = ""
    if page == "game":
        game = (f'<div class="game-bar" id="spiel"><span class="moves" data-game-moves>{esc(MOVES[lang])}: 0</span>'
                f'<button class="btn btn-ghost" type="button" data-game-reset>{esc(reset)}</button></div>'
                f'<div class="game-board" data-game role="group" aria-label="{esc(NAV[lang][10])}"></div>'
                f'<p class="game-status" data-game-status aria-live="polite">{esc(GAME_READY[lang])}</p><noscript><p>{esc(NO_JS_GAME[lang])}</p></noscript>')
    label = NAV[lang][NAV_PAGES.index(page)] if page in NAV_PAGES else content.get("h1", page)
    dots = "".join("<i></i>" for _ in range(9))
    # Pia herself: pixel dove, state driven by app.js (data-pia-state).
    face = ('<button class="pia-avatar" type="button" data-pia '
            'data-pia-state="waking" aria-label="Pia">'
            '<img src="/assets/pia/frame-idle.webp?v=22" alt="" width="384" height="384" '
            'decoding="async"><span class="pia-badge" aria-hidden="true"></span></button>')
    stage = (
        f'<aside class="call-stage" data-chapter="{chapter_no}" aria-label="Pia">'
        f'{face}'
        f'<p class="call-name">Pia</p>'
        f'<p class="call-status"><span class="live-dot" aria-hidden="true"></span>'
        f'<span data-call-status-text>{esc(status)}</span>'
        f' <span class="call-timer" data-call-timer aria-hidden="true">00:00</span></p>'
        f'<div class="voice-dots" aria-hidden="true">{dots}</div>'
        f'<div class="call-controls">'
        f'<button class="ctl" type="button" data-call-toggle="mute" aria-pressed="false" '
        f'aria-label="{esc(mute)}"><svg viewBox="0 0 24 24" aria-hidden="true">'
        f'<path d="M12 3a3 3 0 0 1 3 3v5a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3z"/>'
        f'<path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg><span>{esc(mute)}</span></button>'
        f'<a class="ctl end-call" href="{rel(lang, "plans")}" aria-label="{esc(hangup)}">'
        f'<svg viewBox="0 0 24 24" aria-hidden="true">'
        f'<path d="M5 4h4l2 5-2.5 1.5a12 12 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/></svg>'
        f'<span>{esc(hangup)}</span></a>'
        f'<button class="ctl" type="button" data-call-toggle="speaker" aria-pressed="false" '
        f'aria-label="{esc(speaker)}"><svg viewBox="0 0 24 24" aria-hidden="true">'
        f'<path d="M4 9v6h4l6 5V4L8 9H4z"/><path d="M17 8a5 5 0 0 1 0 8"/></svg>'
        f'<span>{esc(speaker)}</span></button>'
        f'</div>'
        f'<p class="call-chapter">{esc(chapter)} {chapter_no} / {len(PAGES)}: {esc(label)}</p>'
        f'<div class="chapter-progress" aria-hidden="true"><i></i></div>'
        f'</aside>')
    eyebrow = f"{chapter} {chapter_no}: {label}"
    # Home is a hero first: Pia big and moving, one clear promise, three
    # doors. The call chapters start after it, not instead of it.
    hero = ""
    if page == "home":
        kicker, h_title, h_lead, b_call, b_all, b_plans = HERO[lang]
        ask, done = SHOWCASE[lang]
        hero = (
            '<section class="hero">'
            '<div class="hero-text">'
            f'<p class="hero-kicker"><span class="live-dot" aria-hidden="true"></span>{esc(kicker)}</p>'
            f'<h1>{esc(h_title)}</h1>'
            f'<p class="lead">{esc(h_lead)}</p>'
            '<div class="hero-actions">'
            f'<a class="hero-btn hero-btn-main" href="/app/">{esc(TRY_WEB[lang])}</a>'
            f'<a class="hero-btn" href="{rel(lang, "download")}">{esc(data[lang]["download"]["dl_button"])}</a>'
            '</div>'
            f'<p class="download-meta">{esc(HONEST[lang])}</p>'
            '<div class="hero-links">'
            f'<a href="{rel(lang, "calls")}">{esc(b_call)}</a>'
            f'<a href="{rel(lang, "everything")}">{esc(b_all)}</a>'
            f'<a href="{rel(lang, "plans")}">{esc(b_plans)}</a>'
            '</div></div>'
            '<div class="hero-pia showcase">'
            '<div class="showcase-bar" aria-hidden="true"><i></i><i></i><i></i></div>'
            '<button class="pia-avatar pia-hero" type="button" data-pia '
            'data-pia-state="waving" aria-label="Pia">'
            '<img src="/assets/pia/frame-waving.webp?v=22" alt="" width="384" height="384" '
            'decoding="async"><span class="pia-badge" aria-hidden="true"></span></button>'
            f'<p class="hero-status"><span data-call-status-text>{esc(status)}</span>'
            ' <span class="call-timer" data-call-timer aria-hidden="true">00:00</span></p>'
            f'<div class="voice-dots" aria-hidden="true">{dots}</div>'
            '<div class="showcase-chat">'
            f'<p class="bubble bubble-you">{esc(ask)}</p>'
            f'<p class="bubble bubble-pia">{esc(done)}</p>'
            '</div>'
            '</div></section>')
    if page == "home":
        main_html = (
            '<main id="main" class="wrap" tabindex="-1">'
            + hero
            + '<div class="call-layout"><div class="transcript">'
            + sections + bullets
            + f'<p class="turn turn-you"><span class="turn-who">{esc(you)}</span>'
            + f'<a class="speech-you" href="{cta_href(lang, page)}">{esc(content.get("cta", "Pia"))}</a></p>'
            + '</div>' + stage + '</div>')
    else:
        main_html = (
            '<main id="main" class="wrap call-layout" tabindex="-1">'
            + '<article class="transcript">'
            + f'<p class="eyebrow">{esc(eyebrow)}</p>'
            + f'<h1>{esc(content.get("h1", title))}</h1>'
            + f'<p class="lead">{esc(content.get("lead", ""))}</p>'
            + (f'<section class="notes"><p>{esc(LEGAL_DRAFT[lang])}</p></section>'
               if page in ("impressum", "datenschutz") else "")
            + (f'<section class="notes"><p>{esc(FREE_NOTE[lang])}</p></section>'
               if page == "download" else "")
            + sections
            + (download_block(lang, content) if page == "download" else "")
            + hub + bullets + game
            + f'<p class="turn turn-you"><span class="turn-who">{esc(you)}</span>'
            + f'<a class="speech-you" href="{cta_href(lang, page)}">{esc(content.get("cta", "Pia"))}</a></p>'
            + pager + chapter_list + '</article>'
            + stage)
    json_ld = json.dumps({
        "@context": "https://schema.org", "@type": "WebPage",
        "name": title, "description": description,
        "url": url(lang, page), "inLanguage": lang,
        "isPartOf": {"@type": "WebSite", "name": "Pia", "url": BASE + "/"},
    }, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="{lang}"{rtl}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{url(lang, page)}">
{alts}
<link rel="alternate" hreflang="x-default" href="{url('de', page)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Pia">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{url(lang, page)}">
<meta property="og:locale" content="{lang}">
<meta name="twitter:card" content="summary">
<meta property="og:image" content="https://pia-digital-person.surge.sh/assets/pia/orig-512.png?v=7">
<link rel="icon" href="/assets/pia/orig-192.png?v=7" type="image/png"><link rel="apple-touch-icon" href="/assets/pia/orig-192.png?v=7">
<script type="application/ld+json">{json_ld}</script>
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta http-equiv="X-Content-Type-Options" content="nosniff">
<meta http-equiv="Permissions-Policy" content="{PERMISSIONS}">
<meta name="referrer" content="no-referrer">
<meta name="robots" content="index,follow">
<meta name="theme-color" content="#f6efe3">
<link rel="stylesheet" href="/assets/style.css?v=34">
<script src="/assets/app.js?v=33" defer></script>
</head>
<body data-page="{page}" data-lang="{lang}">
<a class="skip" href="#main">{esc(skip)}</a>
<header class="site-header"><div class="wrap">
<a class="brand" href="{rel(lang, 'home')}"><img class="brand-mark" src="/assets/pia/orig-192.png?v=7" alt="" width="38" height="38">Pia</a>
<button class="nav-toggle" type="button" data-nav-toggle aria-expanded="false" aria-controls="nav-links">{esc(menu)}</button>
<nav class="nav-links" id="nav-links" data-nav aria-label="{esc(NAV_LABEL[lang])}">{nav}</nav>
{langs}
<a class="header-download" href="{rel(lang, 'download')}">{esc(NAV[lang][11])}</a>
</div></header>
{main_html}
</main>
<footer class="site-footer"><div class="wrap">
<p>© 2026 Alaa Alali. {esc(rights)}</p>
<nav aria-label="{esc(LEGAL_LABEL[lang])}"><a href="{rel(lang, 'impressum')}">Impressum</a><a href="{rel(lang, 'datenschutz')}">Datenschutz</a><a href="{rel(lang, 'faq')}">{esc(NAV[lang][9])}</a></nav>
</div></footer>
</body></html>
"""


def root_html():
    lang_links = "".join(
        f'<a href="/{l}/" hreflang="{l}" lang="{l}" data-lang="{l}">'
        f'<span>{LANG_NAMES[l]}</span><span aria-hidden="true">{l.upper()}</span></a>'
        for l in LANGS)
    langs = ('<details class="lang-menu" data-lang-menu>'
             '<summary aria-label="Sprache: Deutsch"><span aria-hidden="true">◎</span> DE'
             '<span class="lang-caret" aria-hidden="true">▾</span></summary>'
             f'<nav aria-label="Sprache">{lang_links}</nav></details>')
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Pia: Ein Assistent wartet auf Befehle. Pia ist jemand.</title>
<meta name="description" content="Pia, deine digitale Person und Sekretärin auf dem Handy. Der erste echte Anruf ist noch nicht bewiesen (v0).">
<link rel="canonical" href="{BASE}/de/">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta http-equiv="X-Content-Type-Options" content="nosniff">
<meta http-equiv="Permissions-Policy" content="{PERMISSIONS}">
<meta name="referrer" content="no-referrer">
<link rel="stylesheet" href="/assets/style.css?v=34">
<script src="/assets/app.js?v=33" defer></script>
</head>
<body data-page="root">
<main class="wrap">
<section class="hero">
<div class="hero-text">
<p class="hero-kicker"><span class="live-dot" aria-hidden="true"></span>Hallo, ich bin Pia</p>
<h1>Ich nehme dir Arbeit ab. Und ich lerne, selbst anzurufen.</h1>
<p class="lead">Deine digitale Sekretärin auf dem Handy: Ich spreche mit dir, erinnere mich an deine Leute, arbeite im Hintergrund und soll mit deiner Nummer anrufen, sobald der erste echte Anruf bewiesen ist.</p>
<div class="hero-actions">
<a class="hero-btn hero-btn-main" href="/app/">Gratis im Browser testen</a>
<a class="hero-btn" href="/de/download/">Pia für Android herunterladen</a>
</div>
<div class="hero-links"><a href="/de/anrufe/">So ruft Pia an</a><a href="/de/alles/">Alles ansehen</a><a href="/de/plaene/">Pläne</a></div>
<p class="download-meta">Vorabversion (v0): Chat geht schon gratis, ohne Konto. Der erste echte Anruf ist noch nicht bewiesen. Die App gibt es für Android, im Browser geht Pia auf jedem Handy.</p>
<div class="hero-langs">{langs}</div>
</div>
<div class="hero-pia showcase">
<div class="showcase-bar" aria-hidden="true"><i></i><i></i><i></i></div>
<button class="pia-avatar pia-hero" type="button" data-pia data-pia-state="waving" aria-label="Pia">
<img src="/assets/pia/frame-waving.webp?v=22" alt="" width="384" height="384" decoding="async">
<span class="pia-badge" aria-hidden="true"></span></button>
<p class="hero-status"><span data-call-status-text>Beispiel-Gespräch, kein echter Anruf</span> <span class="call-timer" data-call-timer aria-hidden="true">00:00</span></p>
<div class="voice-dots" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>
<div class="showcase-chat"><p class="bubble bubble-you">Ruf die Praxis an und buch mir einen Termin.</p><p class="bubble bubble-pia">Beispiel, noch kein echter Anruf: Dienstag, 14:00 Uhr wäre der Termin. Ich erinnere dich vorher.</p></div>
</div>
</section>
</main>
</body></html>
"""


def not_found_html():
    """Stranger dead-end guard: a wrong or old link lands here, not nowhere."""
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Pia: Diese Seite gibt es nicht</title>
<meta name="robots" content="noindex">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<link rel="icon" href="/assets/pia/orig-192.png?v=7" type="image/png">
<link rel="stylesheet" href="/assets/style.css?v=34">
</head>
<body data-page="root"><main class="wrap"><section class="hero"><div class="hero-text">
<p class="hero-kicker">Hallo, ich bin Pia</p>
<h1>Diese Seite gibt es nicht.</h1>
<p class="lead">Vielleicht war der Link alt oder ein Buchstabe falsch. Kein Problem: Hier geht es weiter, gratis und ohne Konto.</p>
<div class="hero-actions">
<a class="hero-btn hero-btn-main" href="/app/">Gratis im Browser testen</a>
<a class="hero-btn" href="/de/">Zur Startseite</a>
</div>
<div class="hero-links"><a href="/de/download/">Pia für Android</a><a href="/de/fragen/">Fragen und Hilfe</a></div><details class="lang-menu" data-lang-menu><summary aria-label="Sprache: Deutsch"><span aria-hidden="true">◎</span> DE<span class="lang-caret" aria-hidden="true">▾</span></summary><nav aria-label="Sprache"><a href="/de/" hreflang="de" lang="de" data-lang="de"><span>Deutsch</span><span aria-hidden="true">DE</span></a><a href="/en/" hreflang="en" lang="en" data-lang="en"><span>English</span><span aria-hidden="true">EN</span></a><a href="/tr/" hreflang="tr" lang="tr" data-lang="tr"><span>Türkçe</span><span aria-hidden="true">TR</span></a><a href="/ar/" hreflang="ar" lang="ar" data-lang="ar"><span>العربية</span><span aria-hidden="true">AR</span></a><a href="/hi/" hreflang="hi" lang="hi" data-lang="hi"><span>हिन्दी</span><span aria-hidden="true">HI</span></a><a href="/cs/" hreflang="cs" lang="cs" data-lang="cs"><span>Čeština</span><span aria-hidden="true">CS</span></a><a href="/uk/" hreflang="uk" lang="uk" data-lang="uk"><span>Українська</span><span aria-hidden="true">UK</span></a><a href="/ru/" hreflang="ru" lang="ru" data-lang="ru"><span>Русский</span><span aria-hidden="true">RU</span></a></nav></details>
</div></section></main></body></html>
"""


def main():
    data = load()
    for lang in LANGS:
        for page in PAGES:
            slug = SLUG[page]
            out = ROOT / lang / slug / "index.html" if slug else ROOT / lang / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(page_html(data, lang, page))
    (ROOT / "index.html").write_text(root_html())
    (ROOT / "404.html").write_text(not_found_html())
    urls = [url(lang, page) for lang in LANGS for page in PAGES]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>")
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    (ROOT / "CNAME").write_text("pia-digital-person.surge.sh\n")
    print("pages", len(urls))


if __name__ == "__main__":
    main()
