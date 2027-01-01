#!/usr/bin/env python3
"""Store + policy pages (Platinum Pass, Terms, Privacy, Refund, Contact) in English, Arabic and Spanish.
English at /<slug>/, Arabic at /ar/<slug>/, Spanish at /es/<slug>/. Appends the URLs to sitemap.xml.
Run from the repo root after make_seo.py (build_public.py does this).
Edit SELLER_DOC when the freelance document number should be shown, and set PAY_OPEN=True when checkout is live.
"""
import os, html, datetime, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://gta6platinum.com"
EMAIL = "gta6platinum@gmail.com"
PRICE_USD = "1.99"   # Platinum Pass price, charged in US dollars through PayPal
SELLER_DOC = ""      # e.g. "FL-123456789" once Moe confirms it may be shown
PAY_OPEN = True     # True once PayPal checkout is live
PAY_API = "https://gta6platinum-pay.gta6platinum.workers.dev"   # the payment Worker
UPDATED = "2026-12-09"
e = lambda s: html.escape(str(s), quote=True)
LANGS = ("en", "ar", "es")
SLUGS = ("premium", "terms", "privacy", "refund", "contact")

CSS = """*{box-sizing:border-box}html{background:#0b0221}
body{margin:0;background:transparent;position:relative;color:#f6e8ff;font:16px/1.7 Tajawal,Overpass,"IBM Plex Sans Arabic",system-ui,sans-serif;min-height:100vh}
body::before{content:"";position:fixed;left:-30%;right:-30%;bottom:-60px;height:46vh;z-index:-1;pointer-events:none;transform:perspective(420px) rotateX(62deg);transform-origin:bottom;background-image:linear-gradient(#ff2bd6 2px,transparent 2px),linear-gradient(90deg,#ff2bd6 2px,transparent 2px);background-size:60px 60px;opacity:.38;-webkit-mask-image:linear-gradient(transparent,#000 35%);mask-image:linear-gradient(transparent,#000 35%)}
body::after{content:"";position:fixed;top:12vh;inset-inline-end:6vw;width:min(34vw,260px);aspect-ratio:1;border-radius:50%;z-index:-2;pointer-events:none;background:repeating-linear-gradient(180deg,#ffd23f 0 16px,#ff2bd6 16px 22px);box-shadow:0 0 90px #ff2bd6;opacity:.55}
a{color:#00e5ff}a:hover{color:#fff}
header{position:sticky;top:0;z-index:5;background:linear-gradient(180deg,#0b0221f2,#0b0221c0);border-bottom:2px solid #ff2bd6;box-shadow:0 0 24px #ff2bd655;backdrop-filter:blur(6px);padding:14px 20px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
header>a{font-family:Monoton,Tajawal,sans-serif;font-weight:400;font-size:20px;color:#fff;text-decoration:none;text-shadow:0 0 6px #ff2bd6,0 0 18px #ff2bd6}
header .lg a{color:#9ef7ff;text-decoration:none;margin-inline-start:12px;font-weight:700}header .lg a[aria-current]{color:#ffd23f;text-decoration:underline}
main{max-width:820px;margin:0 auto;padding:22px 18px 60px}
main>.inner{background:#160841ee;border:1px solid #3d1a7a;border-radius:16px;padding:18px 20px 26px;box-shadow:0 0 30px #ff2bd622}
h1{font-size:30px;line-height:1.3;margin:8px 0 10px;color:#fff;text-shadow:0 0 8px #ff2bd6,2px 2px 0 #00e5ff55}
h2{font-size:21px;margin:30px 0 8px;color:#ffd23f;border-bottom:2px solid #ff2bd6;padding-bottom:4px;text-shadow:0 0 8px #ffd23f55}h3{font-size:17px;margin:20px 0 4px;color:#fff}
.lead{color:#d9c8ff;font-size:17px}ul,ol{padding-inline-start:22px}li{margin:6px 0}.muted{color:#b9a6e6;font-size:14px}
.price{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;background:#12063a;border:1px solid #00e5ff;border-radius:14px;padding:16px 18px;margin:18px 0;box-shadow:0 0 18px #00e5ff44}
.price b{font-size:36px;color:#ffd23f;text-shadow:0 0 12px #ffd23f88}.price span{color:#d9c8ff}
.buy{display:inline-block;background:linear-gradient(90deg,#ff2bd6,#ffd23f);color:#0b0221;font-weight:900;padding:13px 24px;border-radius:999px;text-decoration:none;border:0;font-size:17px;cursor:pointer;box-shadow:0 0 18px #ff2bd6aa}
.buy[aria-disabled=true]{background:#2a1850;color:#b9a6e6;box-shadow:none;cursor:not-allowed;border:1px solid #3d1a7a}
.feat{display:grid;grid-template-columns:200px 1fr;gap:18px;align-items:center;background:#12063a;border:1px solid #3d1a7a;border-radius:14px;padding:16px;margin:14px 0}
.feat svg{width:100%;height:auto;border-radius:10px;display:block;border:1px solid #3d1a7a}.feat h3{margin:0 0 6px;color:#9ef7ff}.feat p{margin:0;color:#e6d9ff}
@media(max-width:600px){.feat{grid-template-columns:1fr}body::after{width:40vw;opacity:.35}}
.pm{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}.pm span{border:1px solid #3d1a7a;border-radius:999px;padding:3px 12px;font-size:14px;color:#9ef7ff;background:#120634}
footer{color:#b9a6e6;font-size:13px;text-align:center;padding:22px 16px;border-top:1px solid #3d1a7a;background:#0b0221cc}footer a{margin:0 6px}"""

T = {
 "en": dict(
  dir="ltr", home="Home", back="Back to the free guide", lang_name="English",
  nav={"premium": "Platinum Pass", "terms": "Terms & Conditions", "privacy": "Privacy Policy", "refund": "Refund Policy", "contact": "Contact & Complaints"},
  updated="Last updated", foot="Unofficial fan site — not affiliated with or endorsed by Rockstar Games or Take-Two Interactive.",
  seller="GTA Guide to Platinum is run by a Saudi freelancer working under a Saudi freelance document (freelance.sa)",
 ),
 "ar": dict(
  dir="rtl", home="الرئيسية", back="العودة إلى الدليل المجاني", lang_name="العربية",
  nav={"premium": "باقة البلاتينيوم", "terms": "الشروط والأحكام", "privacy": "سياسة الخصوصية", "refund": "سياسة الاسترجاع", "contact": "التواصل والشكاوى"},
  updated="آخر تحديث", foot="موقع معجبين غير رسمي، وغير تابع لـ <bdi>Rockstar Games</bdi> ولا <bdi>Take-Two Interactive</bdi>.",
  seller="يدير موقع <bdi>GTA Guide to Platinum</bdi> مستقلٌّ سعودي يعمل بوثيقة عمل حر صادرة من منصة العمل الحر",
 ),
 "es": dict(
  dir="ltr", home="Inicio", back="Volver a la guía gratuita", lang_name="Español",
  nav={"premium": "Platinum Pass", "terms": "Términos y condiciones", "privacy": "Política de privacidad", "refund": "Política de reembolso", "contact": "Contacto y reclamaciones"},
  updated="Última actualización", foot="Sitio de fans no oficial — sin relación con Rockstar Games ni Take-Two Interactive.",
  seller="GTA Guide to Platinum lo gestiona un profesional independiente saudí con documento de trabajo autónomo de Arabia Saudí (freelance.sa)",
 ),
}

# --- simple illustrations for the three features (no game art) ---
def svg_next(L):
    t = {"en": ("Next up", "Finish before chapter ends", "Missable: magazine", "Side mission nearby"),
         "ar": ("خطوتك التالية", "أنهِها قبل نهاية الفصل", "قد تفوتك: مجلة", "مهمة جانبية قريبة"),
         "es": ("Siguiente", "Antes de que acabe el capítulo", "Perdible: revista", "Misión secundaria cerca")}[L]
    rtl = L == "ar"; x = 186 if rtl else 14; anc = "end" if rtl else "start"
    rows = "".join('<rect x="10" y="%d" width="180" height="26" rx="6" fill="%s"/><text x="%d" y="%d" font-size="11" fill="#fff" text-anchor="%s">%s</text>' % (
        40 + i * 32, c, x, 57 + i * 32, anc, e(s)) for i, (s, c) in enumerate(zip(t[1:], ("#ff2bd6", "#7a3fd0", "#0098b0"))))
    return ('<svg viewBox="0 0 200 140" xmlns="http://www.w3.org/2000/svg" style="direction:ltr" role="img" aria-label="%s"><rect width="200" height="140" fill="#0b0221"/>'
            '<text x="%d" y="26" font-size="15" font-weight="700" fill="#ffd23f" text-anchor="%s">%s</text>%s</svg>') % (e(t[0]), x, anc, e(t[0]), rows)

def svg_pins(L):
    t = {"en": "My note", "ar": "ملاحظتي", "es": "Mi nota"}[L]
    return ('<svg viewBox="0 0 200 140" xmlns="http://www.w3.org/2000/svg" style="direction:ltr" role="img" aria-label="map"><rect width="200" height="140" fill="#1a0b45"/>'
            '<path d="M0 95 C40 80 60 110 100 92 S160 70 200 88 V140 H0Z" fill="#3d1a7a"/><path d="M30 0 L60 60 L45 140" stroke="#00e5ff" stroke-width="6" fill="none"/>'
            '<g fill="#ffd23f"><circle cx="70" cy="50" r="7"/><path d="M63 52 L70 66 L77 52Z"/></g><g fill="#ff4fa3"><circle cx="140" cy="78" r="7"/><path d="M133 80 L140 94 L147 80Z"/></g>'
            '<rect x="96" y="18" width="88" height="34" rx="6" fill="#fff"/><text x="140" y="40" font-size="12" fill="#121820" text-anchor="middle">%s</text></svg>') % e(t)

def svg_stats(L):
    t = {"en": ("Platinum", "~14 h left"), "ar": ("البلاتينيوم", "متبقٍّ ~14 ساعة"), "es": ("Platino", "~14 h restantes")}[L]
    bars = "".join('<rect x="%d" y="%d" width="18" height="%d" rx="3" fill="%s"/>' % (110 + i * 22, 120 - h, h, "#ffd23f" if i == 3 else "#ff2bd6") for i, h in enumerate((40, 62, 78, 96)))
    return ('<svg viewBox="0 0 200 140" xmlns="http://www.w3.org/2000/svg" style="direction:ltr" role="img" aria-label="stats"><rect width="200" height="140" fill="#0b0221"/>'
            '<circle cx="52" cy="70" r="36" fill="none" stroke="#3d1a7a" stroke-width="10"/><circle cx="52" cy="70" r="36" fill="none" stroke="#ff2bd6" stroke-width="10" stroke-dasharray="163 226" transform="rotate(-90 52 70)"/>'
            '<text x="52" y="76" font-size="18" font-weight="700" fill="#fff" text-anchor="middle">72%%</text><text x="52" y="128" font-size="11" fill="#b8c4cf" text-anchor="middle">%s</text>'
            '%s<text x="155" y="18" font-size="11" fill="#b8c4cf" text-anchor="middle">%s</text></svg>') % (e(t[0]), bars, e(t[1]))

def svg_sets(L):
    t = {"en": ("Card sets", "Flamingos", "Narcos", "Swingers", "2 to go"), "ar": ("مجموعات البطاقات", "Flamingos", "Narcos", "Swingers", "متبقٍّ 2"), "es": ("Colecciones", "Flamingos", "Narcos", "Swingers", "Faltan 2")}[L]
    rtl = L == "ar"; x = 190 if rtl else 10; an = "end" if rtl else "start"
    rows = ""
    for i, (nm, p) in enumerate(zip(t[1:4], (92, 70, 45))):
        y = 44 + i * 30
        rows += '<text x="%d" y="%d" font-size="11" fill="#fff" text-anchor="%s">%s</text><rect x="10" y="%d" width="180" height="8" rx="4" fill="#3d1a7a"/><rect x="%d" y="%d" width="%d" height="8" rx="4" fill="%s"/>' % (
            x, y, an, e(nm), y + 5, (190 - int(1.8 * p)) if rtl else 10, y + 5, int(1.8 * p), "#ffd23f" if i == 0 else "#ff2bd6")
    return ('<svg viewBox="0 0 200 140" xmlns="http://www.w3.org/2000/svg" style="direction:ltr" role="img" aria-label="%s"><rect width="200" height="140" fill="#0b0221"/>'
            '<text x="%d" y="22" font-size="14" font-weight="700" fill="#ffd23f" text-anchor="%s">%s</text>%s'
            '<rect x="%d" y="118" width="62" height="18" rx="9" fill="#ff2bd6"/><text x="%d" y="131" font-size="10" fill="#fff" text-anchor="middle">%s</text></svg>') % (
            e(t[0]), x, an, e(t[0]), rows, 10 if rtl else 128, 41 if rtl else 159, e(t[4]))

def svg_radar(L):
    t = {"en": ("3 missables left", "Ch. 1", "Ch. 3", "Cards"), "ar": ("3 قابلة للفوات متبقية", "الفصل 1", "الفصل 3", "بطاقات"), "es": ("Quedan 3 perdibles", "Cap. 1", "Cap. 3", "Cartas")}[L]
    return ('<svg viewBox="0 0 200 140" xmlns="http://www.w3.org/2000/svg" style="direction:ltr" role="img" aria-label="%s"><rect width="200" height="140" fill="#0b0221"/>'
            '<g fill="none" stroke="#3d1a7a" stroke-width="2"><circle cx="62" cy="74" r="50"/><circle cx="62" cy="74" r="32"/><circle cx="62" cy="74" r="14"/></g>'
            '<path d="M62 74 L108 52 A50 50 0 0 0 62 24Z" fill="#ff2bd6" opacity=".35"/><circle cx="80" cy="46" r="5" fill="#ffd23f"/><circle cx="40" cy="96" r="5" fill="#ffd23f"/><circle cx="92" cy="88" r="5" fill="#ffd23f"/>'
            '<text x="190" y="30" font-size="12" font-weight="700" fill="#ffd23f" text-anchor="end">%s</text>'
            '<g font-size="11" fill="#fff" text-anchor="end"><text x="190" y="60">%s</text><text x="190" y="84">%s</text><text x="190" y="108">%s</text></g></svg>') % ((e(t[0]),) + tuple(e(x) for x in t))

FEATS = {
 "en": [("Your Platinum route", "One ordered list: first what you can still miss in your current chapter (missable and timed things on top), then the areas with the most left for you — tap one and get its list.", svg_next),
        ("Missables radar", "Every missable and timed thing you haven't done yet, from Chapter 1 up to yours, plus missable collectibles — so nothing slips away for good.", svg_radar),
        ("Progress history & time to Platinum", "Your progress in every category, a chart of what you ticked each day, your pace, and an estimate of the days left to 100%.", svg_stats),
        ("Card set tracker", "The card sets closest to complete come first, with exactly which cards you still need in each, where to find them and the reward for finishing the set.", svg_sets)],
 "ar": [("طريقك إلى البلاتينيوم", "قائمة واحدة مرتّبة: أولاً ما قد يفوتك في فصلك الحالي (ما يفوت وما له وقت محدد في الأعلى)، ثم المناطق التي بقي لك فيها أكثر — اضغط أيّاً منها لتظهر لك قائمتها.", svg_next),
        ("رادار ما قد يفوتك", "كل ما يفوت أو له وقت محدد ولم تُنجزه، من الفصل 1 حتى فصلك الحالي، مع المقتنيات القابلة للفوات — كي لا يفوتك شيء إلى الأبد.", svg_radar),
        ("سجل تقدّمك والوقت حتى البلاتينيوم", "تقدّمك في كل قسم، ورسم بياني لما أنجزته كل يوم، وسرعتك، وتقدير للأيام المتبقية حتى الـ 100%.", svg_stats),
        ("متتبّع مجموعات البطاقات", "مجموعات البطاقات الأقرب إلى الاكتمال أولاً، مع البطاقات الناقصة في كل مجموعة بالتحديد، وأين تجدها، وجائزة إكمال المجموعة.", svg_sets)],
 "es": [("Tu ruta al Platino", "Una sola lista ordenada: primero lo que aún puedes perderte en tu capítulo (lo perdible y lo cronometrado arriba) y luego las zonas donde más te queda: toca una y verás su lista.", svg_next),
        ("Radar de perdibles", "Todo lo perdible o con tiempo que aún no hiciste, del capítulo 1 al tuyo, más los coleccionables perdibles, para que nada se pierda para siempre.", svg_radar),
        ("Historial de progreso y tiempo hasta el Platino", "Tu progreso en cada categoría, un gráfico de lo que marcaste cada día, tu ritmo y una estimación de los días que faltan para el 100 %.", svg_stats),
        ("Seguimiento de colecciones de cartas", "Primero las colecciones más cerca de completarse, con las cartas exactas que te faltan en cada una, dónde encontrarlas y la recompensa por completarla.", svg_sets)],
}
FREE = {"en": "The chapter guide, the map with your own pins, the backup code and every list stay free. The Pass only adds the four tools above.",
        "ar": "دليل الفصول، والخريطة مع دبابيسك، ورمز النسخة الاحتياطية، وكل القوائم تبقى مجانية. الباقة تضيف الأدوات الأربع المذكورة أعلاه فقط.",
        "es": "La guía de capítulos, el mapa con tus pines, el código de copia de seguridad y todas las listas siguen gratis. El Pass solo añade las cuatro herramientas de arriba."}

METHODS = ["PayPal", "Visa", "Mastercard"]

def premium(L):
    f = "".join('<div class="feat">%s<div><h3>%s</h3><p>%s</p></div></div>' % (fn(L), e(h), e(p)) for h, p, fn in FEATS[L]) + '<p class="muted">%s</p>' % e(FREE[L])
    pm = '<div class="pm">' + "".join("<span>%s</span>" % m for m in METHODS) + "</div>"
    btn = ("%s" if PAY_OPEN else '<span class="buy" aria-disabled="true">%s</span>')
    if L == "en":
        return ("Platinum Pass — extra tools for the GTA 6 guide",
                "One small payment unlocks four extra tools in the GTA Guide to Platinum checklist. The guide itself stays 100% free.",
                '<p class="lead">The full checklist, map and every guide stay free for everyone. Platinum Pass adds four tools on top, and supports the site.</p>'
                '<h2>What you get</h2>' + f +
                '<div class="price"><b>$%s</b><span>one-time payment · no subscription · no renewals</span></div>' % PRICE_USD +
                (btn % (buy_form("en") if PAY_OPEN else "Payments open soon")) +
                '<p class="muted">Price is the final price in US dollars. Paid securely through PayPal, with your PayPal account or a card where PayPal offers it in your country:</p>' + pm +
                '<h2>How it works</h2><ol><li>Tap the button and pay on the secure payment page.</li><li>You get your activation code on screen right away, and the tools unlock on that device. Save the code. Lost it? <a href="/contact/">Contact us</a> with the email you paid with and we will send it to you.</li>'
                '<li>Use the code to unlock the same tools on up to 3 of your devices or browsers.</li></ol>'
                '<h2>Good to know</h2><ul><li>It\'s a digital product — nothing is shipped.</li><li>Your progress is still saved on your device; the Pass doesn\'t need an account.</li>'
                '<li>Problem with a payment or activation? See the <a href="/refund/">Refund Policy</a> or <a href="/contact/">contact us</a>.</li></ul>')
    if L == "ar":
        return ("باقة البلاتينيوم — أدوات إضافية لدليل GTA 6",
                "دفعة واحدة صغيرة تفتح لك أربع أدوات إضافية في قائمة GTA Guide to Platinum. ويبقى الدليل نفسه مجانياً 100%.",
                '<p class="lead">القائمة الكاملة والخريطة وكل الأدلة تبقى مجانية للجميع. وتضيف باقة البلاتينيوم أربع أدوات إليها، وتدعم الموقع.</p>'
                '<h2>ماذا تحصل عليه</h2>' + f +
                '<div class="price"><b>%s$</b><span>دفعة واحدة · بلا اشتراك · بلا تجديد</span></div>' % PRICE_USD +
                (btn % (buy_form("ar") if PAY_OPEN else "يُفتح الدفع قريبًا")) +
                '<p class="muted">السعر نهائي بالدولار الأمريكي. الدفع آمن عن طريق PayPal، بحسابك في PayPal أو ببطاقة إن كان PayPal يتيحها في دولتك:</p>' + pm +
                '<h2>كيف تعمل</h2><ol><li>اضغط الزر وادفع في صفحة الدفع الآمنة.</li><li>يظهر لك رمز التفعيل على الشاشة فوراً، وتُفتح الأدوات على الجهاز نفسه. احفظ الرمز. أضعته؟ <a href="/ar/contact/">راسلنا</a> من البريد الإلكتروني الذي دفعت به ونرسله إليك.</li>'
                '<li>استخدم الرمز لتفتح الأدوات نفسها على 3 أجهزة أو متصفحات لك كحدٍّ أقصى.</li></ol>'
                '<h2>معلومات تهمك</h2><ul><li>منتج رقمي، لا يُشحن فيه شيء.</li><li>يبقى تقدّمك محفوظاً على جهازك، ولا تحتاج الباقة إلى حساب.</li>'
                '<li>لديك مشكلة في الدفع أو التفعيل؟ راجع <a href="/ar/refund/">سياسة الاسترجاع</a> أو <a href="/ar/contact/">تواصل معنا</a>.</li></ul>')
    return ("Platinum Pass — herramientas extra para la guía de GTA 6",
            "Un pequeño pago único desbloquea cuatro herramientas extra en la lista de GTA Guide to Platinum. La guía sigue siendo 100 % gratis.",
            '<p class="lead">La lista completa, el mapa y todas las guías siguen gratis para todos. Platinum Pass añade cuatro herramientas y apoya el sitio.</p>'
            '<h2>Qué incluye</h2>' + f +
            '<div class="price"><b>%s US$</b><span>pago único · sin suscripción · sin renovaciones</span></div>' % PRICE_USD +
            (btn % (buy_form("es") if PAY_OPEN else "Pagos disponibles pronto")) +
            '<p class="muted">El precio es final, en dólares estadounidenses. Pago seguro con PayPal, con tu cuenta PayPal o con tarjeta si PayPal lo ofrece en tu país:</p>' + pm +
            '<h2>Cómo funciona</h2><ol><li>Pulsa el botón y paga en la página de pago segura.</li><li>Recibes tu código de activación en pantalla al momento y las herramientas se desbloquean en ese dispositivo. Guarda el código. ¿Lo perdiste? <a href="/es/contact/">Escríbenos</a> desde el correo con el que pagaste y te lo enviamos.</li>'
            '<li>Usa el código para desbloquearlas en hasta 3 de tus dispositivos o navegadores.</li></ol>'
            '<h2>A tener en cuenta</h2><ul><li>Es un producto digital; no se envía nada.</li><li>Tu progreso se sigue guardando en tu dispositivo; el Pass no necesita cuenta.</li>'
            '<li>¿Problema con un pago o la activación? Mira la <a href="/es/refund/">Política de reembolso</a> o <a href="/es/contact/">contáctanos</a>.</li></ul>')


def seller(L):
    s = T[L]["seller"]
    if SELLER_DOC:
        s += {"en": ", document no. %s", "ar": "، رقم الوثيقة %s", "es": ", documento n.º %s"}[L] % SELLER_DOC
    return s + "."


def terms(L):
    S = seller(L)
    if L == "en":
        return ("Terms & Conditions", "The terms for using gta6platinum.com and buying Platinum Pass.",
            "<p>%s By using gta6platinum.com you agree to these terms.</p>" % S +
            "<h2>1. The free guide</h2><p>The guide, checklist, map and location pages are free. They are made from player guides and our own research and may contain mistakes or missing items. Use them at your own judgement; we are not responsible for lost progress, missed collectibles or trophies in your game.</p>"
            "<h2>2. Unofficial fan site</h2><p>This site is not affiliated with or endorsed by Rockstar Games or Take-Two Interactive. Grand Theft Auto and GTA are their trademarks. Map data and photos are credited to their sources.</p>"
            "<h2>3. Platinum Pass</h2><ul><li>Platinum Pass is a one-time digital purchase (US$%s) that unlocks extra tools on this site. There is no subscription and no automatic renewal.</li>"
            "<li>The price shown is the final price you pay. Payment is processed by PayPal; we never see or store your card or PayPal login details.</li>"
            "<li>The Pass is a personal licence for up to 3 of your devices or browsers. It may not be resold or shared publicly.</li>"
            "<li>Access is delivered instantly after a successful payment, with an activation code shown on screen.</li>"
            "<li>The Pass gives access to the tools described on the Platinum Pass page for as long as we offer them on this site. Access is not guaranteed for any fixed period. If we ever stop offering Platinum Pass, we will announce it on the site at least 30 days in advance.</li></ul>" % PRICE_USD +
            "<h2>4. Refunds</h2><p>See the <a href=\"/refund/\">Refund Policy</a>.</p>"
            "<h2>5. Acceptable use</h2><p>Don't try to break, overload or bypass the site's payments or protections, and don't submit spam or harmful content through the suggestion form.</p>"
            "<h2>6. Changes</h2><p>We may update these terms. The date at the bottom shows the latest version. Changes apply from the date shown and do not affect purchases already completed under the previous version.</p>"
            "<h2>7. Law</h2><p>These terms are governed by the laws of the Kingdom of Saudi Arabia.</p>"
            "<h2>8. Contact</h2><p><a href=\"mailto:%s\">%s</a> — see <a href=\"/contact/\">Contact & Complaints</a>.</p>" % (EMAIL, EMAIL))
    if L == "ar":
        return ("الشروط والأحكام", "شروط استخدام gta6platinum.com وشراء باقة البلاتينيوم.",
            "<p>%s باستخدامك <bdi>gta6platinum.com</bdi> أنت توافق على هذه الشروط.</p>" % S +
            "<h2>1. الدليل المجاني</h2><p>الدليل والقائمة والخريطة وصفحات الأماكن مجانية. نجمعها من أدلة اللاعبين وبحثنا الخاص، وقد تحتوي على أخطاء أو نواقص. استخدمها على مسؤوليتك، ولا نتحمل مسؤولية أي تقدّم ضائع أو مقتنيات أو كؤوس فاتتك في لعبتك.</p>"
            "<h2>2. موقع معجبين غير رسمي</h2><p>الموقع غير تابع لـ Rockstar Games ولا Take-Two Interactive ولا معتمد منهم. Grand Theft Auto وGTA علامات تجارية لهم. بيانات الخريطة والصور منسوبة إلى مصادرها.</p>"
            "<h2>3. باقة البلاتينيوم</h2><ul><li>باقة البلاتينيوم شراء رقمي بدفعة واحدة (%s دولار أمريكي) يفتح أدوات إضافية في الموقع. وليس فيها اشتراك ولا تجديد تلقائي.</li>"
            "<li>السعر المعروض هو السعر النهائي الذي تدفعه. ويتم الدفع عن طريق PayPal، ونحن لا نرى بيانات بطاقتك ولا بيانات دخولك إلى PayPal ولا نحفظها.</li>"
            "<li>الباقة ترخيص شخصي لـ 3 أجهزة أو متصفحات لك كحدٍّ أقصى، ولا يجوز إعادة بيعها أو نشرها للعامة.</li>"
            "<li>تُفتح لك الباقة فور نجاح الدفع، ويظهر لك رمز التفعيل على الشاشة.</li>"
            "<li>تمنحك الباقة الأدوات الموصوفة في صفحة باقة البلاتينيوم ما دمنا نقدّمها في الموقع، ولا نضمن لها مدة محددة. وإن قررنا إيقاف الباقة، نعلن ذلك في الموقع قبله بـ 30 يوماً على الأقل.</li></ul>" % PRICE_USD +
            "<h2>4. الاسترجاع</h2><p>راجع <a href=\"/ar/refund/\">سياسة الاسترجاع</a>.</p>"
            "<h2>5. الاستخدام المقبول</h2><p>لا تحاول تخريب الموقع أو إثقاله أو تجاوز الدفع أو الحماية، ولا ترسل رسائل مزعجة أو محتوى ضاراً عبر نموذج الاقتراحات.</p>"
            "<h2>6. التعديلات</h2><p>قد نحدّث هذه الشروط، ويوضح التاريخ أدناه آخر نسخة. وتُطبَّق التعديلات من التاريخ المكتوب، ولا تؤثر في المشتريات التي تمت قبله.</p>"
            "<h2>7. النظام المطبّق</h2><p>تخضع هذه الشروط لأنظمة المملكة العربية السعودية.</p>"
            "<h2>8. التواصل</h2><p><a href=\"mailto:%s\">%s</a> — راجع <a href=\"/ar/contact/\">التواصل والشكاوى</a>.</p>" % (EMAIL, EMAIL))
    return ("Términos y condiciones", "Los términos para usar gta6platinum.com y comprar Platinum Pass.",
        "<p>%s Al usar gta6platinum.com aceptas estos términos.</p>" % S +
        "<h2>1. La guía gratuita</h2><p>La guía, la lista, el mapa y las páginas de ubicaciones son gratis. Se basan en guías de jugadores y en nuestra propia investigación y pueden contener errores u omisiones. Úsalas bajo tu criterio; no somos responsables de progreso perdido ni de coleccionables o trofeos perdidos en tu partida.</p>"
        "<h2>2. Sitio de fans no oficial</h2><p>Este sitio no está afiliado ni respaldado por Rockstar Games ni Take-Two Interactive. Grand Theft Auto y GTA son marcas suyas. Los datos del mapa y las fotos se atribuyen a sus fuentes.</p>"
        "<h2>3. Platinum Pass</h2><ul><li>Platinum Pass es una compra digital única (%s US$) que desbloquea herramientas extra en este sitio. Sin suscripción ni renovación automática.</li>"
        "<li>El precio mostrado es el precio final. El pago lo procesa PayPal; nunca vemos ni guardamos los datos de tu tarjeta ni de tu cuenta PayPal.</li>"
        "<li>El Pass es una licencia personal para hasta 3 de tus dispositivos o navegadores. No se puede revender ni compartir públicamente.</li>"
        "<li>El acceso se entrega al instante tras un pago correcto, con un código de activación en pantalla.</li>"
        "<li>El Pass da acceso a las herramientas descritas en la página de Platinum Pass mientras las ofrezcamos en este sitio. El acceso no está garantizado por un periodo fijo. Si dejamos de ofrecer Platinum Pass, lo anunciaremos en el sitio con al menos 30 días de antelación.</li></ul>" % PRICE_USD +
        "<h2>4. Reembolsos</h2><p>Consulta la <a href=\"/es/refund/\">Política de reembolso</a>.</p>"
        "<h2>5. Uso aceptable</h2><p>No intentes romper, sobrecargar ni saltarte los pagos o protecciones del sitio, ni envíes spam o contenido dañino por el formulario de sugerencias.</p>"
        "<h2>6. Cambios</h2><p>Podemos actualizar estos términos; la fecha de abajo indica la última versión. Los cambios se aplican desde la fecha indicada y no afectan a las compras ya realizadas.</p>"
        "<h2>7. Ley aplicable</h2><p>Estos términos se rigen por las leyes del Reino de Arabia Saudí.</p>"
        "<h2>8. Contacto</h2><p><a href=\"mailto:%s\">%s</a> — ver <a href=\"/es/contact/\">Contacto y reclamaciones</a>.</p>" % (EMAIL, EMAIL))


def privacy(L):
    if L == "en":
        return ("Privacy Policy", "What gta6platinum.com stores about you, and what it doesn't.",
            "<p>%s We collect as little as possible.</p>" % seller(L) +
            "<h2>What stays on your device</h2><p>Your checklist progress, language and chapter are saved in your browser's local storage. They are not sent to us. Clearing your browser data removes them.</p>"
            "<h2>What we receive</h2><ul><li><b>Suggestions:</b> if you use the \"Tell us\" form, we receive the text and link you type. Don't include personal details.</li>"
            "<li><b>Platinum Pass purchases:</b> your email address, the payment reference, the amount and date, and your activation status (including how many devices are activated). We use this only to deliver and restore your Pass, handle refunds and meet legal record-keeping.</li>"
            "<li><b>Card details:</b> entered only on PayPal's own checkout. We never see or store card numbers or PayPal logins.</li></ul>"
            "<h2>Services we use</h2><p>The site is hosted on GitHub Pages and uses Google Fonts, so those services may see your IP address when you load a page. Payments go through PayPal, under PayPal's own privacy policy. Links to Discord, YouTube or other sites follow their own policies.</p>"
            "<h2>No ads, no tracking</h2><p>We don't run ads, analytics trackers or advertising cookies, and we never sell your data.</p>"
            "<h2>How long we keep it</h2><p>Purchase records are kept for as long as the law requires for financial records; suggestions are deleted once handled.</p>"
            "<h2>Your rights</h2><p>Under Saudi Arabia's Personal Data Protection Law you can ask what we hold about you, ask us to correct it, or ask us to delete it (except records we must keep by law). Email <a href=\"mailto:%s\">%s</a>.</p>" % (EMAIL, EMAIL))
    if L == "ar":
        return ("سياسة الخصوصية", "ما الذي يحفظه gta6platinum.com عنك، وما الذي لا يحفظه.",
            "<p>%s نجمع أقل قدر ممكن من البيانات.</p>" % seller(L) +
            "<h2>ما يبقى على جهازك</h2><p>يُحفظ تقدّمك في القائمة ولغتك وفصلك في متصفحك (التخزين المحلي)، ولا تُرسل إلينا. وإن مسحت بيانات المتصفح فإنها تُمسح.</p>"
            "<h2>ما يصل إلينا</h2><ul><li><b>الاقتراحات:</b> إن استخدمت نموذج «أخبرنا»، يصلنا النص والرابط اللذان تكتبهما. لا تكتب فيه معلومات شخصية.</li>"
            "<li><b>شراء باقة البلاتينيوم:</b> بريدك الإلكتروني، ورقم عملية الدفع، والمبلغ والتاريخ، وحالة التفعيل (وعدد الأجهزة المفعّلة). نستخدمها فقط لنسلّمك الباقة ونستعيدها لك، ونعالج الاسترجاع، ونحفظ السجلات التي يتطلبها النظام.</li>"
            "<li><b>بيانات البطاقة:</b> تُدخلها فقط في صفحة الدفع الخاصة بـ PayPal، ونحن لا نرى أرقام البطاقات ولا بيانات دخولك إلى PayPal ولا نحفظها.</li></ul>"
            "<h2>الخدمات التي نستخدمها</h2><p>الموقع مستضاف على GitHub Pages ويستخدم خطوط Google، لذا قد ترى هذه الخدمات عنوان IP الخاص بك عندما تفتح الصفحة. ويتم الدفع عن طريق PayPal ويخضع لسياسة الخصوصية الخاصة بها. أما الروابط إلى ديسكورد أو يوتيوب أو غيرهما فتخضع لسياساتها.</p>"
            "<h2>بلا إعلانات ولا تتبّع</h2><p>لا نشغّل إعلانات ولا أدوات تتبّع ولا ملفات تعريف إعلانية، ولا نبيع بياناتك أبدًا.</p>"
            "<h2>مدة الحفظ</h2><p>تُحفظ سجلات الشراء المدة التي يتطلبها النظام للسجلات المالية، وتُحذف الاقتراحات بعد أن نتعامل معها.</p>"
            "<h2>حقوقك</h2><p>وفق نظام حماية البيانات الشخصية في المملكة، يمكنك أن تطلب معرفة ما نحفظه عنك، أو تصحيحه، أو حذفه (باستثناء السجلات التي يُلزمنا النظام بحفظها). راسلنا على <a href=\"mailto:%s\">%s</a>.</p>" % (EMAIL, EMAIL))
    return ("Política de privacidad", "Qué guarda gta6platinum.com sobre ti y qué no.",
        "<p>%s Recogemos lo mínimo posible.</p>" % seller(L) +
        "<h2>Lo que se queda en tu dispositivo</h2><p>Tu progreso, idioma y capítulo se guardan en el almacenamiento local de tu navegador. No nos llegan. Si borras los datos del navegador, se eliminan.</p>"
        "<h2>Lo que recibimos</h2><ul><li><b>Sugerencias:</b> si usas el formulario, recibimos el texto y el enlace que escribas. No incluyas datos personales.</li>"
        "<li><b>Compras de Platinum Pass:</b> tu correo, la referencia del pago, el importe y la fecha, y el estado de activación (incluido cuántos dispositivos). Solo lo usamos para entregar y restaurar tu Pass, gestionar reembolsos y cumplir la obligación legal de conservar registros.</li>"
        "<li><b>Datos de tarjeta:</b> solo se introducen en el pago de PayPal. Nunca vemos ni guardamos números de tarjeta ni accesos de PayPal.</li></ul>"
        "<h2>Servicios que usamos</h2><p>El sitio está alojado en GitHub Pages y usa Google Fonts, por lo que esos servicios pueden ver tu dirección IP al cargar una página. Los pagos pasan por PayPal, bajo su propia política de privacidad. Los enlaces a Discord, YouTube u otros sitios siguen sus propias políticas.</p>"
        "<h2>Sin anuncios ni rastreo</h2><p>No usamos anuncios, rastreadores de analítica ni cookies publicitarias, y nunca vendemos tus datos.</p>"
        "<h2>Cuánto tiempo</h2><p>Los registros de compra se guardan el tiempo que exige la ley para registros financieros; las sugerencias se borran una vez gestionadas.</p>"
        "<h2>Tus derechos</h2><p>Según la Ley de Protección de Datos Personales de Arabia Saudí puedes pedir saber qué datos tenemos, corregirlos o borrarlos (salvo los registros que la ley nos obliga a conservar). Escribe a <a href=\"mailto:%s\">%s</a>.</p>" % (EMAIL, EMAIL))


def refund(L):
    if L == "en":
        return ("Refund Policy", "When and how you can get your Platinum Pass payment back.",
            "<p>Platinum Pass is a digital product that is delivered instantly, so refunds work a little differently from physical goods.</p>"
            "<h2>You get a full refund if, within 7 days of purchase:</h2><ul><li>the Pass did not unlock and we can't fix it within 3 business days of your message;</li>"
            "<li>you were charged twice or charged the wrong amount (duplicate charges are always refunded);</li><li>the tools don't work as described on the <a href=\"/premium/\">Platinum Pass page</a> and we can't fix it.</li></ul>"
            "<h2>When we can't refund</h2><p>Once the Pass has been activated and the tools work as described, we don't refund simple change-of-mind, because the digital content was delivered in full at the moment of purchase. You agree to this at checkout.</p>"
            "<h2>How to ask</h2><ol><li>Email <a href=\"mailto:%s\">%s</a> with the email you paid with and the payment reference (it's in your receipt).</li>"
            "<li>We reply within 2 business days.</li><li>Approved refunds are sent back through PayPal to the account or card you paid with. PayPal usually shows them within a few days; a card refund can take longer depending on your bank.</li></ol>"
            "<p>When a refund is made, the Pass is deactivated on all devices.</p>" % (EMAIL, EMAIL))
    if L == "ar":
        return ("سياسة الاسترجاع", "متى وكيف تسترجع مبلغ باقة البلاتينيوم.",
            "<p>باقة البلاتينيوم منتج رقمي يصلك فوراً، لذا يختلف الاسترجاع فيه قليلاً عن المنتجات التي تُشحن.</p>"
            "<h2>تسترجع المبلغ كاملاً إن حدث خلال 7 أيام من الشراء أيٌّ مما يلي:</h2><ul><li>لم تُفتح الباقة، ولم نتمكن من حل المشكلة خلال 3 أيام عمل من رسالتك؛</li>"
            "<li>خُصم منك مرتين أو خُصم مبلغ خاطئ (يُردّ الخصم المكرر دائمًا)؛</li><li>لا تعمل الأدوات كما هو موصوف في <a href=\"/ar/premium/\">صفحة باقة البلاتينيوم</a> ولم نتمكن من إصلاحها.</li></ul>"
            "<h2>متى لا يمكننا الاسترجاع</h2><p>إن فُعّلت الباقة وكانت الأدوات تعمل كما هو موصوف، فلا نردّ المبلغ لمجرد تغيير الرأي، لأن المحتوى الرقمي وصلك كاملاً لحظة الشراء. وأنت توافق على ذلك في صفحة الدفع.</p>"
            "<h2>كيف تطلب</h2><ol><li>راسلنا على <a href=\"mailto:%s\">%s</a> من البريد الإلكتروني الذي دفعت به، مع رقم عملية الدفع (الموجود في الإيصال).</li>"
            "<li>نرد عليك خلال يومَي عمل.</li><li>يُعاد المبلغ عن طريق PayPal إلى الحساب أو البطاقة نفسها التي دفعت بها. وغالبًا يظهر في PayPal خلال أيام، وقد تستغرق البطاقة مدة أطول حسب البنك.</li></ol>"
            "<p>عند إتمام الاسترجاع، تُلغى الباقة من جميع الأجهزة.</p>" % (EMAIL, EMAIL))
    return ("Política de reembolso", "Cuándo y cómo recuperar el pago de Platinum Pass.",
        "<p>Platinum Pass es un producto digital que se entrega al instante, así que los reembolsos funcionan algo distinto que con productos físicos.</p>"
        "<h2>Reembolso completo si, en los 7 días siguientes a la compra:</h2><ul><li>el Pass no se desbloqueó y no podemos arreglarlo en 3 días hábiles desde tu mensaje;</li>"
        "<li>se te cobró dos veces o un importe incorrecto (los cobros duplicados siempre se reembolsan);</li><li>las herramientas no funcionan como se describe en la <a href=\"/es/premium/\">página de Platinum Pass</a> y no podemos arreglarlo.</li></ul>"
        "<h2>Cuándo no hay reembolso</h2><p>Si el Pass se activó y las herramientas funcionan como se describe, no reembolsamos por simple cambio de opinión, porque el contenido digital se entregó por completo en el momento de la compra. Lo aceptas al pagar.</p>"
        "<h2>Cómo pedirlo</h2><ol><li>Escribe a <a href=\"mailto:%s\">%s</a> con el correo con el que pagaste y la referencia del pago (está en tu recibo).</li>"
        "<li>Respondemos en 2 días hábiles.</li><li>Los reembolsos aprobados vuelven por PayPal a la cuenta o tarjeta con la que pagaste. PayPal suele mostrarlos en pocos días; en tarjeta puede tardar más según tu banco.</li></ol>"
        "<p>Al hacer el reembolso, el Pass se desactiva en todos los dispositivos.</p>" % (EMAIL, EMAIL))


def contact(L):
    if L == "en":
        return ("Contact & Complaints", "How to reach GTA Guide to Platinum for questions, payment problems, complaints and suggestions.",
            "<p>%s</p>" % seller(L) +
            "<h2>Email</h2><p><a href=\"mailto:%s\">%s</a> — for questions, Platinum Pass problems, refunds and complaints. We reply within 2 business days.</p>" % (EMAIL, EMAIL) +
            "<h2>Complaints and suggestions</h2><ul><li>Send your complaint by email with as much detail as you can (and your payment reference if it's about a purchase). We confirm we received it and reply within 2 business days.</li>"
            "<li>Found a wrong location or something missing in the guide? Use the \"Tell us\" button at the bottom of the <a href=\"/\">checklist</a> — no email needed.</li>"
            "<li>Community and quick questions: <a href=\"https://discord.gg/abvaz7gcze\" rel=\"noopener\">our Discord</a>.</li></ul>"
            "<h2>If you're not satisfied</h2><p>Customers in Saudi Arabia can also contact the Ministry of Commerce (call 1900 or use its official complaints app).</p>")
    if L == "ar":
        return ("التواصل والشكاوى", "كيف تتواصل مع GTA Guide to Platinum للأسئلة ومشاكل الدفع والشكاوى والاقتراحات.",
            "<p>%s</p>" % seller(L) +
            "<h2>البريد الإلكتروني</h2><p><a href=\"mailto:%s\">%s</a> — للأسئلة ومشكلات باقة البلاتينيوم والاسترجاع والشكاوى. نرد خلال يومَي عمل.</p>" % (EMAIL, EMAIL) +
            "<h2>الشكاوى والاقتراحات</h2><ul><li>أرسل شكواك عبر البريد الإلكتروني بأكبر قدر من التفاصيل (مع رقم عملية الدفع إن كانت تتعلق بشراء). نؤكد لك استلامها ونرد خلال يومَي عمل.</li>"
            "<li>وجدت مكاناً خاطئاً أو شيئاً ناقصاً في الدليل؟ استخدم زر «أخبرنا» أسفل <a href=\"/\">القائمة</a>، دون بريد إلكتروني.</li>"
            "<li>للمجتمع والأسئلة السريعة: <a href=\"https://discord.gg/abvaz7gcze\" rel=\"noopener\">سيرفرنا في ديسكورد</a>.</li></ul>"
            "<h2>إن لم ترضَ بالحل</h2><p>يمكنك بصفتك عميلاً في السعودية أن تتواصل بعد ذلك مع وزارة التجارة (اتصل على 1900 أو استخدم تطبيق البلاغات الرسمي التابع لها).</p>")
    return ("Contacto y reclamaciones", "Cómo contactar con GTA Guide to Platinum para preguntas, problemas de pago, reclamaciones y sugerencias.",
        "<p>%s</p>" % seller(L) +
        "<h2>Correo</h2><p><a href=\"mailto:%s\">%s</a> — para preguntas, problemas con Platinum Pass, reembolsos y reclamaciones. Respondemos en 2 días hábiles.</p>" % (EMAIL, EMAIL) +
        "<h2>Reclamaciones y sugerencias</h2><ul><li>Envía tu reclamación por correo con todos los detalles posibles (y la referencia del pago si es sobre una compra). Confirmamos la recepción y respondemos en 2 días hábiles.</li>"
        "<li>¿Una ubicación incorrecta o algo que falta en la guía? Usa el botón \"Cuéntanos\" al final de la <a href=\"/\">lista</a>, sin correo.</li>"
        "<li>Comunidad y preguntas rápidas: <a href=\"https://discord.gg/abvaz7gcze\" rel=\"noopener\">nuestro Discord</a>.</li></ul>"
        "<h2>Si no quedas satisfecho</h2><p>Los clientes en Arabia Saudí también pueden contactar con el Ministerio de Comercio (llamando al 1900 o con su app oficial de reclamaciones).</p>")


PT = {
 "en": dict(email="Your email (for your receipt and to recover your code)", agree="I agree to the <a href=\"/terms/\">Terms</a> and <a href=\"/refund/\">Refund Policy</a>, and I understand the digital content is delivered right after payment.",
            buy="Continue to PayPal", have="Already have a code?", act="Activate on this device", wait="Please wait…",
            err={"bad_email": "Check your email address.", "must_accept_terms": "Please tick the box first.", "country_blocked": "Sorry, payments aren't available in your country.", "rate": "Too many tries. Wait a minute.",
                 "invalid_code": "This code isn't valid.", "device_limit": "This code is already active on 3 devices. Contact us to reset it.", "bad_code": "Codes look like PLAT-XXXX-XXXX-XXXX.", "not_paid": "We haven't received the payment yet. Wait a minute and refresh.", "default": "Something went wrong. Try again or contact us."},
            ok="Platinum Pass is active on this device. Open the checklist to use it.", open="Open the checklist",
            done_t="Payment received", done_d="Your Platinum Pass activation code", done_save="Save this code. Use it to unlock Platinum Pass on up to 3 of your devices.", done_wait="Checking your payment…", done_wait2="Confirming your payment with PayPal — this usually takes a few seconds…"),
 "ar": dict(email="بريدك الإلكتروني (للإيصال، ولنعيد إليك الرمز إن احتجت)", agree="أوافق على <a href=\"/ar/terms/\">الشروط والأحكام</a> و<a href=\"/ar/refund/\">سياسة الاسترجاع</a>، وأعلم أن المحتوى الرقمي يصلني فور الدفع.",
            buy="تابع إلى الدفع عبر PayPal", have="لديك رمز؟", act="فعّله على هذا الجهاز", wait="لحظة…",
            err={"bad_email": "تحقق من البريد الإلكتروني.", "must_accept_terms": "ضع علامة في مربع الموافقة أولاً.", "country_blocked": "للأسف الدفع غير متاح في دولتك.", "rate": "محاولات كثيرة، انتظر دقيقة.",
                 "invalid_code": "الرمز غير صحيح.", "device_limit": "الرمز مفعّل على 3 أجهزة. تواصل معنا لنعيد ضبطه لك.", "bad_code": "يكون الرمز بهذا الشكل PLAT-XXXX-XXXX-XXXX.", "not_paid": "لم يصلنا الدفع بعد. انتظر دقيقة وحدّث الصفحة.", "default": "حدث خطأ. حاول مرة أخرى أو تواصل معنا."},
            ok="باقة البلاتينيوم مفعّلة على هذا الجهاز. افتح القائمة واستخدمها.", open="افتح القائمة",
            done_t="وصلنا الدفع", done_d="رمز تفعيل باقة البلاتينيوم الخاص بك", done_save="احفظ هذا الرمز. يمكنك أن تفعّل به الباقة على 3 أجهزة لك كحدٍّ أقصى.", done_wait="نتحقق من الدفع…", done_wait2="نؤكد الدفع مع PayPal — يستغرق غالبًا ثوانيَ…"),
 "es": dict(email="Tu correo (para el recibo y para recuperar tu código)", agree="Acepto los <a href=\"/es/terms/\">Términos</a> y la <a href=\"/es/refund/\">Política de reembolso</a>, y entiendo que el contenido digital se entrega justo después del pago.",
            buy="Continuar con PayPal", have="¿Ya tienes un código?", act="Activar en este dispositivo", wait="Un momento…",
            err={"bad_email": "Revisa tu correo.", "must_accept_terms": "Marca la casilla primero.", "country_blocked": "Lo sentimos, los pagos no están disponibles en tu país.", "rate": "Demasiados intentos. Espera un minuto.",
                 "invalid_code": "Este código no es válido.", "device_limit": "Este código ya está activo en 3 dispositivos. Contáctanos para reiniciarlo.", "bad_code": "Los códigos son así: PLAT-XXXX-XXXX-XXXX.", "not_paid": "Aún no hemos recibido el pago. Espera un minuto y recarga.", "default": "Algo salió mal. Inténtalo de nuevo o contáctanos."},
            ok="Platinum Pass está activo en este dispositivo. Abre la lista para usarlo.", open="Abrir la lista",
            done_t="Pago recibido", done_d="Tu código de activación de Platinum Pass", done_save="Guarda este código. Sirve para activar Platinum Pass en hasta 3 de tus dispositivos.", done_wait="Comprobando tu pago…", done_wait2="Confirmando tu pago con PayPal; suele tardar unos segundos…"),
}
FORM_CSS = """<style>.pf{display:grid;gap:10px;margin:14px 0}.pf input[type=email],.pf input[type=text]{width:100%;padding:12px 14px;border-radius:10px;border:1px solid #3d1a7a;background:#0b0221;color:#fff;font:inherit}
.pf label{display:flex;gap:8px;align-items:flex-start;font-size:14px;color:#d9c8ff}.pf input[type=checkbox]{margin-top:5px;width:18px;height:18px;flex:none}.pmsg{min-height:1.4em;font-size:14px;color:#ffd23f}
.code{font:700 22px/1.3 Overpass,monospace;letter-spacing:2px;background:#0b0221;border:2px dashed #ffd23f;border-radius:12px;padding:14px;text-align:center;color:#ffd23f;direction:ltr;user-select:all}</style>"""
PAY_JS = r"""<script>(function(){var API=%s,E=%s;function dev(){var d;try{d=localStorage.getItem('gta6dev')}catch(x){}if(!d){var a=new Uint8Array(12);crypto.getRandomValues(a);d=Array.from(a,function(b){return('0'+b.toString(16)).slice(-2)}).join('');try{localStorage.setItem('gta6dev',d)}catch(x){}}return d}
function post(p,b){return fetch(API+p,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}).then(function(r){return r.json().then(function(j){if(!r.ok)throw j;return j})})}
function msg(el,e){el.textContent=(e&&E[e.error])||E['default']}
window.__pay={dev:dev,post:post,msg:msg,activate:function(code,out,okText){out.textContent='';return post('/api/activate',{code:code,device:dev()}).then(function(j){try{localStorage.setItem('gta6pass',JSON.stringify({code:code,token:j.token}))}catch(x){}out.textContent=okText;return j}).catch(function(e){msg(out,e);throw e})}};
var bf=document.getElementById('buyForm');if(bf)bf.addEventListener('submit',function(ev){ev.preventDefault();var m=document.getElementById('buyMsg'),b=bf.querySelector('button');b.disabled=true;m.textContent=%s;var lang=document.documentElement.lang;
post('/api/checkout',{email:bf.email.value,accept:bf.accept.checked,lang:lang}).then(function(j){var sc=document.createElement('script');sc.src='https://www.paypal.com/sdk/js?client-id='+encodeURIComponent(j.client_id)+'&currency='+j.currency+'&intent=capture&components=buttons&locale='+(lang==='ar'?'ar_SA':lang==='es'?'es_ES':'en_US');
sc.onload=function(){bf.hidden=true;m.textContent='';var box=document.getElementById('ppbox');box.hidden=false;var done=location.pathname.replace(/\/?$/,'/')+'done/?o='+j.o;
paypal.Buttons({style:{layout:'vertical',shape:'pill',label:'pay'},createOrder:function(){return j.id},onApprove:function(d){var pm=document.getElementById('ppMsg');pm.textContent=%s;return post('/api/capture',{o:j.o,id:d.orderID}).then(function(){location.href=done}).catch(function(e){if(e&&e.error==='not_paid'){location.href=done}else{msg(pm,e)}})},onError:function(){msg(document.getElementById('ppMsg'),null)}}).render('#ppbox .ppb');box.scrollIntoView({behavior:'smooth',block:'center'})};
sc.onerror=function(){b.disabled=false;msg(m,null)};document.head.appendChild(sc)}).catch(function(e){b.disabled=false;msg(m,e)})});
var af=document.getElementById('actForm');if(af)af.addEventListener('submit',function(ev){ev.preventDefault();__pay.activate(af.code.value.trim().toUpperCase(),document.getElementById('actMsg'),%s).catch(function(){})})})()</script>"""

def pay_js(L):
    t = PT[L]
    return PAY_JS % (json.dumps(PAY_API), json.dumps(t["err"], ensure_ascii=False), json.dumps(t["wait"], ensure_ascii=False), json.dumps(t["wait"], ensure_ascii=False), json.dumps(t["ok"], ensure_ascii=False))

def buy_form(L):
    t = PT[L]
    return (FORM_CSS + '<form id="buyForm" class="pf" novalidate><input type="email" name="email" required autocomplete="email" placeholder="%s" aria-label="%s">'
            '<label><input type="checkbox" name="accept" required><span>%s</span></label><button class="buy" type="submit">%s</button><div class="pmsg" id="buyMsg" role="status"></div></form><div id="ppbox" hidden style="background:#fff;border-radius:14px;padding:16px;margin:14px 0"><div class="ppb"></div><div class="pmsg" id="ppMsg" role="status" style="color:#3d1a7a"></div></div>'
            '<h3>%s</h3><form id="actForm" class="pf"><input type="text" name="code" placeholder="PLAT-XXXX-XXXX-XXXX" aria-label="%s" autocomplete="off" style="direction:ltr;text-transform:uppercase">'
            '<button class="buy" type="submit">%s</button><div class="pmsg" id="actMsg" role="status"></div></form>' % (
                e(t["email"]), e(t["email"]), t["agree"], e(t["buy"]), e(t["have"]), e(t["have"]), e(t["act"]))) + pay_js(L)

def done(L):
    t = PT[L]
    home = "/#pass"
    body = (FORM_CSS + '<p class="lead" id="dState">%s</p><div id="dBox" hidden><p>%s</p><div class="code" id="dCode"></div><p class="muted">%s</p><p class="pmsg" id="dMsg"></p>'
            '<a class="buy" href="%s">%s</a></div>' % (e(t["done_wait"]), e(t["done_d"]), e(t["done_save"]), home, e(t["open"])) + pay_js(L) +
            """<script>(function(){var WAIT=%s,o=new URLSearchParams(location.search).get('o')||'',st=document.getElementById('dState');var n=0;function go(){__pay.post('/api/claim',{o:o}).then(function(j){st.hidden=true;document.getElementById('dBox').hidden=false;document.getElementById('dCode').textContent=j.code;
__pay.activate(j.code,document.getElementById('dMsg'),%s).catch(function(){})}).catch(function(e){if(e&&e.error==='not_paid'&&n++<36){st.textContent=WAIT;setTimeout(go,5000)}else{__pay.msg(st,e)}})}go()})()</script>""" % (json.dumps(t["done_wait2"], ensure_ascii=False), json.dumps(t["ok"], ensure_ascii=False)))
    return (t["done_t"], t["done_d"], body)

# extra languages (tools/legal_<lang>.py) patch the tables and page functions above
for _lf in sorted(__import__("glob").glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "legal_*.py"))):
    exec(open(_lf, encoding="utf-8").read())

PAGES = {"premium/done": done, "premium": premium, "terms": terms, "privacy": privacy, "refund": refund, "contact": contact}


def url(L, slug):
    return "%s/%s%s/" % (SITE, "" if L == "en" else L + "/", slug)


def path(L, slug):
    return "/%s%s/" % ("" if L == "en" else L + "/", slug)


def render(L, slug):
    t = T[L]
    title, desc, body = PAGES[slug](L)
    alt = "".join('<link rel="alternate" hreflang="%s" href="%s">' % (x, url(x, slug)) for x in LANGS) + '<link rel="alternate" hreflang="x-default" href="%s">' % url("en", slug)
    lg = "".join('<a href="%s" hreflang="%s" lang="%s"%s>%s</a>' % (path(x, slug), x, x, ' aria-current="page"' if x == L else "", T[x]["lang_name"]) for x in LANGS)
    foot = " · ".join('<a href="%s">%s</a>' % (path(L, s), e(t["nav"][s])) for s in SLUGS)
    ld = ""
    if slug == "premium":
        ld = '<script type="application/ld+json">%s</script>' % json.dumps({
            "@context": "https://schema.org", "@type": "Product", "name": "Platinum Pass — GTA Guide to Platinum", "description": desc,
            "offers": {"@type": "Offer", "price": PRICE_USD, "priceCurrency": "USD", "url": url(L, slug),
                       "availability": "https://schema.org/%s" % ("InStock" if PAY_OPEN else "PreOrder")}}, ensure_ascii=False)
    home = "/" if L == "en" else "/%s/guides/" % L if L == "ar" else "/"
    return """<!DOCTYPE html><html lang="%s" dir="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s | GTA Guide to Platinum</title>%s<meta name="description" content="%s"><link rel="canonical" href="%s">%s
<meta property="og:type" content="website"><meta property="og:url" content="%s"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:image" content="%s/og.jpg"><meta property="og:site_name" content="GTA Guide to Platinum">
<link rel="icon" type="image/png" href="/favicon.png"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Overpass:wght@400;700&family=Monoton&family=Tajawal:wght@400;700;900&display=swap">%s<style>%s</style></head><body>
<header><a href="/">GTA Guide to Platinum</a><span class="lg">%s</span></header><main><div class="inner"><p style="font-size:14px;margin:0"><a href="%s">%s</a> › %s</p><h1>%s</h1>%s
<p style="margin-top:36px"><a href="/">%s</a></p></div></main>
<footer>%s<br>%s<br>%s: <bdi>%s</bdi> · <a href="mailto:%s">%s</a></footer></body></html>""" % (
        L, t["dir"], e(title), '<meta name="robots" content="noindex">' if "/" in slug else "", e(desc), url(L, slug), alt, url(L, slug), e(title), e(desc), SITE, ld, CSS,
        lg, home, t["home"], e(t["nav"].get(slug, t["nav"]["premium"])), e(title), body, t["back"], foot, t["foot"], t["updated"], UPDATED, EMAIL, EMAIL)


def main():
    urls = []
    for L in LANGS:
        for slug in SLUGS + ("premium/done",):
            d = os.path.join(ROOT, slug) if L == "en" else os.path.join(ROOT, L, slug)
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(render(L, slug))
            if "/" not in slug: urls.append(url(L, slug))
    sm = os.path.join(ROOT, "sitemap.xml")
    s = open(sm, encoding="utf-8").read()
    today = datetime.date.today().isoformat()
    add = "".join("<url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (u, today) for u in urls if "<loc>%s</loc>" % u not in s)
    s = s.replace("</urlset>", add + "</urlset>")
    open(sm, "w", encoding="utf-8").write(s)
    print("legal pages:", len(urls))


if __name__ == "__main__":
    main()
