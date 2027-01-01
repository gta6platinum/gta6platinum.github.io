#!/usr/bin/env python3
"""Build static, crawlable guide pages (one per collectible type) in English and Arabic,
plus sitemap.xml + robots.txt.

Reads the data arrays straight out of tools/master.html so the pages never drift from the app.
English pages live at /<slug>/, Arabic at /ar/<slug>/ (hreflang-linked).
Run from the repo root:  python3 tools/make_seo.py
"""
import hashlib
import json, os, html, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://gta6platinum.com"
M = open(os.path.join(ROOT, "tools/master.html"), encoding="utf-8").read()


def grab(name):
    i = M.index("var " + name + "=") + len(name) + 5
    return json.JSONDecoder().raw_decode(M[i:])[0]


FULL, TROPHIES, CARDS, MIS, WAINK, CHAPI, GARAGES, IMGS, IMGSUB, SETS, DT = [
    grab(k) for k in ["FULL", "TROPHIES", "CARDS", "MIS", "WAINK", "CHAPI", "GARAGES", "IMGS", "IMGSUB", "SETS", "DT"]]
CODES, MED, PEOPLE, VALL, WALL, CH2 = [grab(k) for k in ["CODES", "MED", "PEOPLE", "VALL", "WALL", "CH2"]]
AR = DT["ar"]
NEWL = ("es", "de", "fr", "pt")
LANGS = ("en", "ar") + NEWL
import re as _re
_SEOT_F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seo_i18n.json")
SEOT = json.load(open(_SEOT_F, encoding="utf-8")) if os.path.exists(_SEOT_F) else {}
MISSING = {}
_NUM = _re.compile(r"(?<!GTA )(?<![\w{])\d[\d,.]*\d(?!\w)|(?<!GTA )(?<![\w{])\d(?!\w)")


def TT(L, s):
    """Translate page copy for the newer languages. Numbers are swapped for {0},{1}... so counts can change."""
    if L in ("en", "ar") or not s:
        return s
    nums = []
    def _k(m):
        nums.append(m.group(0)); return "{%d}" % (len(nums) - 1)
    key = _NUM.sub(_k, s)
    v = SEOT.get(L, {}).get(key)
    if v is None:
        MISSING.setdefault(L, set()).add(key)
        return s
    for i, n in enumerate(nums):
        v = v.replace("{%d}" % i, n)
    return v


def pre(L):
    return "/" if L == "en" else "/%s/" % L
TODAY = datetime.date.today().isoformat()
e = lambda s: html.escape(str(s), quote=True)


def short(t, n=158):
    return t if len(t) <= n else t[:t.rfind(" ", 0, n - 1)].rstrip(",.;:") + "…"


def rest(t):
    # drop the lead's opening sentence (it repeats the title); keep the specific facts after it
    i = t.find(". ")
    return t[i + 2:] if i > 0 and len(t) > i + 20 else t


# Real "last updated" date per page: the date only moves when the page content changes.
DATES_F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seo_dates.json")
try:
    DATES = json.load(open(DATES_F))
except Exception:
    DATES = {}


def mdate(key, content):
    h = hashlib.sha1(content.encode("utf-8")).hexdigest()[:16]
    old = DATES.get(key)
    if not old or old[0] != h:
        DATES[key] = [h, TODAY]
    return DATES[key][1]

CSS = """*{box-sizing:border-box}body{margin:0;background:#121820;color:#e8edf2;font:16px/1.6 Overpass,"IBM Plex Sans Arabic",system-ui,-apple-system,Segoe UI,Tahoma,sans-serif}
a{color:#f2a93b}header{background:#0f6b46;padding:18px 20px;display:flex;justify-content:space-between;gap:12px}header a{color:#fff;text-decoration:none;font-weight:700}
main{max-width:860px;margin:0 auto;padding:22px 18px 60px}h1{font-size:30px;line-height:1.25;margin:8px 0 10px}
h2{font-size:21px;margin:30px 0 8px;border-bottom:2px solid #f2a93b;padding-bottom:4px}.lead{color:#b8c4cf;font-size:17px}
.cta{display:inline-block;background:#f2a93b;color:#121820;font-weight:800;padding:12px 18px;border-radius:8px;text-decoration:none;margin:10px 0 4px}
ol,ul{padding-inline-start:22px}li{margin:10px 0;padding-bottom:8px;border-bottom:1px solid #2b3846}li b{color:#fff}
.d{color:#b8c4cf;display:block}.pin{font-size:14px;margin-inline-end:10px}.tag{font-size:13px;color:#121820;background:#b8c4cf;border-radius:4px;padding:1px 6px;margin-inline-start:6px}
.th{display:block;margin:6px 0}.th img{width:200px;max-width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:6px;border:1px solid #2b3846;background:#0c1117}
.th span{display:block;font-size:12px;color:#8b98a5}nav.more{margin-top:40px;font-size:15px}nav.more a{display:inline-block;margin:4px 10px 4px 0}
footer{color:#8b98a5;font-size:13px;text-align:center;padding:20px}table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #2b3846;padding:8px;text-align:start;vertical-align:top}"""

THUMB_JS = """<script>(function(){var C={};function ch(id){var m=/^(.*)-(\\d+)$/.exec(id);return m[1]+'_'+Math.floor(+m[2]/40)}
var io=new IntersectionObserver(function(es){es.forEach(function(x){if(!x.isIntersecting)return;io.unobserve(x.target);var im=x.target,id=im.getAttribute('data-tid'),c=ch(id);
(C[c]=C[c]||fetch('/thumbs/'+c+'.json').then(function(r){return r.json()})).then(function(d){if(d[id])im.src='data:image/webp;base64,'+d[id];else im.parentNode.style.display='none'}).catch(function(){im.parentNode.style.display='none'})})},{rootMargin:'400px'});
document.querySelectorAll('img[data-tid]').forEach(function(i){io.observe(i)})})()</script>"""

UI = {
    "en": dict(pin="Map pin", photo="Photo: ", track="Track these in the free checklist →",
               saves="The checklist saves your progress on your phone, works in six languages, and has every other collectible too.",
               open="Open the full checklist →", more="More GTA 6 guides:", home="Home", updated="Updated",
               credit="Locations and photos credited to their GTABase contributors · Free, no ads", other="العربية", cards="cards",
               chapter="Chapter %s", trophy="Trophy", grade="Grade", how="How to unlock", garage="Garage", loc="Location", price="Price",
               get="How to get it", all_guides="All guides"),
    "ar": dict(pin="مكانه على الخريطة", photo="تصوير: ", track="تابعها في القائمة المجانية ←",
               saves="تحفظ القائمة تقدّمك على هاتفك، وتعمل بست لغات، وفيها كل المقتنيات الأخرى.",
               open="افتح القائمة الكاملة ←", more="أدلة GTA 6 أخرى:", home="الرئيسية", updated="آخر تحديث",
               credit="الأماكن والصور منسوبة إلى أصحابها في GTABase · مجاني وبلا إعلانات", other="English", cards="بطاقة",
               chapter="الفصل %s", trophy="الكأس", grade="الدرجة", how="طريقة الحصول عليه", garage="المرآب", loc="المكان", price="السعر",
               get="كيف تحصل عليه", all_guides="كل الأدلة"),
    "es": dict(pin="En el mapa", photo="Foto: ", track="Márcalos en la checklist gratis →",
               saves="La checklist guarda tu progreso en el móvil, funciona en seis idiomas y tiene todos los demás coleccionables.",
               open="Abrir la checklist completa →", more="Más guías de GTA 6:", home="Inicio", updated="Actualizado",
               credit="Ubicaciones y fotos con crédito a sus autores de GTABase · Gratis, sin anuncios", other="English", cards="cartas",
               chapter="Capítulo %s", trophy="Trofeo", grade="Tipo", how="Cómo conseguirlo", garage="Garaje", loc="Ubicación", price="Precio",
               get="Cómo conseguirlo", all_guides="Todas las guías"),
    "de": dict(pin="Auf der Karte", photo="Foto: ", track="In der kostenlosen Checkliste abhaken →",
               saves="Die Checkliste speichert deinen Fortschritt auf dem Handy, gibt es in sechs Sprachen und enthält alle anderen Sammelobjekte.",
               open="Komplette Checkliste öffnen →", more="Weitere GTA 6 Guides:", home="Start", updated="Aktualisiert",
               credit="Fundorte und Fotos mit Nennung der GTABase-Autoren · Kostenlos, ohne Werbung", other="English", cards="Karten",
               chapter="Kapitel %s", trophy="Trophäe", grade="Stufe", how="So bekommst du sie", garage="Garage", loc="Ort", price="Preis",
               get="So bekommst du sie", all_guides="Alle Guides"),
    "fr": dict(pin="Sur la carte", photo="Photo : ", track="Coche-les dans la checklist gratuite →",
               saves="La checklist sauvegarde ta progression sur ton téléphone, existe en six langues et contient tous les autres objets à collectionner.",
               open="Ouvrir la checklist complète →", more="Autres guides GTA 6 :", home="Accueil", updated="Mis à jour",
               credit="Emplacements et photos crédités à leurs auteurs sur GTABase · Gratuit, sans pub", other="English", cards="cartes",
               chapter="Chapitre %s", trophy="Trophée", grade="Type", how="Comment l'obtenir", garage="Garage", loc="Lieu", price="Prix",
               get="Comment l'obtenir", all_guides="Tous les guides"),
    "pt": dict(pin="No mapa", photo="Foto: ", track="Marque na checklist grátis →",
               saves="A checklist salva seu progresso no celular, funciona em seis idiomas e tem todos os outros colecionáveis.",
               open="Abrir a checklist completa →", more="Mais guias de GTA 6:", home="Início", updated="Atualizado",
               credit="Locais e fotos com crédito aos autores do GTABase · Grátis, sem anúncios", other="English", cards="cartas",
               chapter="Capítulo %s", trophy="Troféu", grade="Tipo", how="Como conseguir", garage="Garagem", loc="Local", price="Preço",
               get="Como conseguir", all_guides="Todos os guias"),
}
GR = {"en": {"P": "Platinum", "G": "Gold", "S": "Silver", "B": "Bronze"},
      "ar": {"P": "بلاتيني", "G": "ذهبي", "S": "فضي", "B": "برونزي"},
      "es": {"P": "Platino", "G": "Oro", "S": "Plata", "B": "Bronce"},
      "de": {"P": "Platin", "G": "Gold", "S": "Silber", "B": "Bronze"},
      "fr": {"P": "Platine", "G": "Or", "S": "Argent", "B": "Bronze"},
      "pt": {"P": "Platina", "G": "Ouro", "S": "Prata", "B": "Bronze"}}
REG = {"en": {"VC": "Vice City", "VB": "Vice Beach", "VD": "Vice-Dale County", "MA": "Mariana County", "LE": "Leonard County", "KE": "Kelly County", "LU": "Lummox County", "UN": ""},
       "ar": {"VC": "Vice City", "VB": "Vice Beach", "VD": "مقاطعة Vice-Dale", "MA": "مقاطعة Mariana", "LE": "مقاطعة Leonard", "KE": "مقاطعة Kelly", "LU": "مقاطعة Lummox", "UN": ""}}
for _L, _c in (("es", "Condado de %s"), ("de", "%s County"), ("fr", "Comté de %s"), ("pt", "Condado de %s")):
    REG[_L] = {"VC": "Vice City", "VB": "Vice Beach", "VD": _c % "Vice-Dale", "MA": _c % "Mariana", "LE": _c % "Leonard", "KE": _c % "Kelly", "LU": _c % "Lummox", "UN": ""}


ALIAS = {"Races": ["Unique races", "Race Challenges"]}


def sub(group, name):
    if name in ALIAS:
        out = []
        for a in ALIAS[name]:
            out += sub(group, a)
        return out
    for g in FULL:
        if g[0].endswith(group) or g[0] == group:
            for s in g[1]:
                if s[0] == name or s[0].startswith(name + " —"):
                    return s[1]
    raise KeyError(group + "/" + name)


# slug, group, sub, en keyword, en lead, ar keyword, ar lead
SIMPLE = [
    ("meteorites", "Luxury watches, treasure & hidden items", "Meteorites", "Meteorite Locations",
     "Every meteorite in GTA 6 with its exact map pin. Meteorites don't count toward 100% completion, but they sell for good money early on.",
     "أماكن النيازك", "كل نيزك في GTA 6 ومكانه الدقيق على الخريطة. لا تُحتسب النيازك في الـ 100%، لكنها تُباع بمبالغ جيدة منذ بداية اللعبة."),
    ("luxury-watches", "Luxury watches, treasure & hidden items", "Luxury Watches", "Luxury Watch Locations",
     "All luxury watches in GTA 6 and where to find them — several are inside safes or are key valuables in robberies like Hit Kingpin Bowling.",
     "أماكن الساعات الفاخرة", "كل الساعات الفاخرة في GTA 6 وأين تجدها. بعضها داخل خزنات، وبعضها من الغنائم الأساسية في سرقات مثل Hit Kingpin Bowling."),
    ("hidden-packages", "Luxury watches, treasure & hidden items", "Hidden Package", "Hidden Package Locations",
     "Every hidden package in GTA 6. Each one has a map pin, and many have a photo of the exact spot, so you can clear them area by area.",
     "أماكن المخابئ (Hidden Packages)", "كل المخابئ في GTA 6. لكل مخبأ دبوس على الخريطة، ولكثير منها صورة للمكان الدقيق، فتجمعها منطقةً بعد منطقة."),
    ("cocaine-flamingos", "Luxury watches, treasure & hidden items", "Cocaine Flamingos", "Cocaine Flamingo Locations",
     "Every mapped cocaine flamingo in GTA 6. Shoot the ones with a black-and-white beak to get the cocaine inside — 100 of the 125 count for 100% completion, and 50 unlock the Inflatable Flamingo cheat.",
     "أماكن طيور فلامنغو الكوكايين", "كل طيور فلامنغو الكوكايين المؤكدة في GTA 6. اضرب الطائر ذا المنقار الأبيض والأسود ليظهر لك الكوكايين. تحتاج إلى 100 من 125 للـ 100%، و50 منها تفتح لك غش Inflatable Flamingo."),
    ("scoop-containers", "Luxury watches, treasure & hidden items", "SCOOP Containers", "SCOOP Container Locations",
     "All SCOOP containers in GTA 6 with exact map pins. Most open with the Cut-Off Tool and the contents are random.",
     "أماكن حاويات SCOOP", "كل حاويات SCOOP في GTA 6 مع أماكنها الدقيقة. أغلبها يُفتح بأداة القطع، ومحتواها عشوائي."),
    ("unique-weapons", "Unique weapons", "Unique Weapons", "Unique Weapon Locations",
     "Every unique (collectible) weapon in GTA 6. Weapons count toward 100% completion, so this list is worth clearing.",
     "أماكن الأسلحة الفريدة", "كل الأسلحة الفريدة (المقتنيات) في GTA 6. تُحتسب الأسلحة في الـ 100%، لذا يستحق جمعها العناء."),
    ("standout-vehicles", "Standout vehicles", "Standout Vehicles", "Standout Vehicle Locations",
     "Every standout vehicle in GTA 6 with where it spawns.",
     "أماكن السيارات المميزة", "كل سيارة مميزة في GTA 6 وأين تظهر."),
    ("magazines-and-books", "Magazines, books & comics", "Magazines & Books", "Magazine & Book Locations",
     "All magazines and books in GTA 6 with map pins, including the ones that become missable when a chapter ends.",
     "أماكن المجلات والكتب", "كل المجلات والكتب في GTA 6 مع أماكنها، ومنها ما يفوتك إذا انتهى الفصل."),
    ("stunt-jumps", "Stunts", "Stunt Jumps", "Stunt Jump Locations",
     "Every stunt jump in GTA 6 with its map pin. Stunt jumps count toward Cunning Stunts: 250 of the 397 stunts (jumps, bridges, knife flights and BASE jumps) unlock the trophy, and 100% needs 300.", "أماكن القفزات الاستعراضية", "كل قفزة استعراضية في GTA 6 مع مكانها. القفزات تُحتسب في كأس Cunning Stunts: يكفي 250 من 397 تحدياً (قفزات وجسور وKnife Flights وقفزات BASE)، والـ 100% تحتاج إلى 300."),
    ("under-the-bridge", "Stunts", "Under the Bridge", "Under the Bridge Locations",
     "Every Under the Bridge challenge in GTA 6 with exact map pins. Each one counts toward the 250 stunts for Cunning Stunts.", "أماكن تحديات تحت الجسر", "كل تحديات Under the Bridge في GTA 6 مع أماكنها. كل تحدٍّ منها يُحتسب ضمن الـ 250 المطلوبة لكأس Cunning Stunts."),
    ("knife-flights", "Stunts", "Knife Flights", "Knife Flight Locations",
     "All knife flights in GTA 6 with map pins. Fly between the two buildings at each spot; every flight counts toward the 250 stunts for Cunning Stunts.", "أماكن الطيران بين المباني (Knife Flights)", "كل تحديات Knife Flight في GTA 6 مع أماكنها. مُرّ بالطائرة بين المبنيين في كل موقع، وكل واحد منها يُحتسب ضمن الـ 250 المطلوبة لكأس Cunning Stunts."),
    ("base-jumps", "Stunts", "BASE Jumps", "BASE Jump Locations",
     "Every BASE jump in GTA 6 with map pins. They count toward the 250 stunts for Cunning Stunts.", "أماكن قفزات BASE", "كل قفزات BASE في GTA 6 مع أماكنها. تُحتسب ضمن الـ 250 المطلوبة لكأس Cunning Stunts."),
    ("races", "Races & ranges", "Races", "Race Locations",
     "Every race in GTA 6 with its start point.", "أماكن السباقات", "كل سباق في GTA 6 ومكان بدايته."),
    ("drone-races", "Races & ranges", "Drone Races", "Drone Race Locations",
     "All drone races in GTA 6 with map pins.", "أماكن سباقات الدرون", "كل سباقات الدرون في GTA 6 مع أماكنها."),
    ("banks", "Robberies", "Banks", "Bank Robbery Locations",
     "Every bank you can rob in GTA 6. Vaults unlock with the Chapter 4 mission That's Where The Money Is, and robbing 5 of them unlocks Maximum Withdrawal.", "أماكن البنوك القابلة للسرقة", "كل بنك يمكنك سرقته في GTA 6. الخزنات الكبيرة تُفتح بعد مهمة الفصل 4 That's Where The Money Is، وسرقة 5 منها تفتح كأس Maximum Withdrawal."),
    ("illegal-operations", "Robberies", "Illegal Operations", "Illegal Operation (Gang Hit) Locations",
     "All illegal operations and gang hits in GTA 6, including the Kolt & Associates jobs from Chapter 2.",
     "أماكن العمليات غير القانونية", "كل العمليات غير القانونية وهجمات العصابات في GTA 6، ومنها عمليات Kolt & Associates في الفصل 2."),
    ("safes", "Safes", "Safes", "Safe Locations",
     "Every safe in GTA 6 with its map pin. Many need a code, and the codes are on the Safe & Door Codes page.",
     "أماكن الخزنات", "كل خزنة في GTA 6 مع مكانها على الخريطة. كثير منها يحتاج إلى رمز، وتجد الرموز في صفحة رموز الخزنات والأبواب."),
    ("treasures", "Luxury watches, treasure & hidden items", "Treasures", "Treasure Locations",
     "Every treasure in GTA 6 with its map pin, including the shipwreck treasures that come in several parts.",
     "أماكن الكنوز", "كل كنز في GTA 6 مع مكانه على الخريطة، ومنها كنوز السفن الغارقة المقسّمة إلى عدة أجزاء."),
    ("easter-eggs", "Hidden secrets & unlocks", "Easter eggs", "Easter Eggs",
     "GTA 6 easter eggs and secret encounters, such as the Bigfoot (Skunk Ape) encounter in the southern swamps, with where to find each one.",
     "الأسرار والمفاجآت (Easter Eggs)", "أسرار GTA 6 ولقاءاتها الخفية، مثل لقاء Bigfoot في المستنقعات الجنوبية، مع مكان كل واحد منها."),
    ("hidden-secrets", "Hidden secrets & unlocks", "Hidden secrets", "Hidden Secrets & Unlocks",
     "Hidden secrets and unlocks in GTA 6, such as the Hyde Island tranquilizer ambush that rewards a legendary sniper and $20,000.",
     "الأسرار المخفية", "الأسرار والمكافآت المخفية في GTA 6، مثل كمين المخدّر في جزيرة Hyde الذي يمنحك قناصة أسطورية و20,000 دولار."),
    ("vice-city-portal", "Hidden secrets & unlocks", "Vice City Portal", "Vice City Portal Steps",
     "The stops of the secret Vice City Portal quest, in order. It starts at the Badger R&D radio tower in Key Lento.",
     "خطوات بوابة Vice City", "محطات مهمة بوابة Vice City السرية بالترتيب. تبدأ من برج Badger R&D في Key Lento."),
    ("secret-money-spots", "Money finds", "Money finds", "Secret Money Spots",
     "Secret money spots players have found in GTA 6, such as the stilt house northeast of Corsair Key. Spots marked as reported are not confirmed yet.",
     "أماكن الأموال المخفية", "أماكن أموال مخفية وجدها اللاعبون في GTA 6، مثل البيت الخشبي شمال شرق Corsair Key. الأماكن المعلَّمة بأنها مُبلَّغ عنها لم تُؤكَّد بعد."),
    ("kitty-litter-labs", "Robberies", "Kitty Litter Labs", "Kitty Litter Lab Locations",
     "All Kitty Litter labs in GTA 6. Dook sends you the first one after Here, Kitty Kitty, and about 15 of the 20 trigger Tyrone's Spin On This.",
     "أماكن مختبرات Kitty Litter", "كل مختبرات Kitty Litter في GTA 6. يرسل لك Dook أولها بعد مهمة Here, Kitty Kitty، ونحو 15 من الـ 20 تفتح Spin On This الخاصة بـ Tyrone."),
    ("smash-n-grabs", "Robberies", "Smash 'n' Grabs", "Smash 'n' Grab Store Locations",
     "Every Smash 'n' Grab store in GTA 6 with its security level and how much the take is worth.",
     "أماكن متاجر Smash 'n' Grab", "كل متاجر Smash 'n' Grab في GTA 6 مع مستوى الحماية وقيمة الغنيمة في كل متجر."),
    ("fences", "Robberies", "Fences", "Fence (Pawn Shop) Locations",
     "Every fence (pawn shop) in GTA 6 with its map pin.",
     "أماكن محلات الرهن (Fences)", "كل محلات الرهن (Fences) في GTA 6 مع أماكنها على الخريطة."),
    ("shooting-range", "Races & ranges", "Shooting Range", "Shooting Range Courses",
     "All 12 shooting range courses in GTA 6: 6 at Griffin and 6 at Rodgers Ranch. Gold medals count toward The Shootist (42 golds).",
     "دورات ميدان الرماية", "كل دورات الرماية الـ 12 في GTA 6: ست في Griffin وست في Rodgers Ranch. الميداليات الذهبية تُحتسب في كأس The Shootist (42 ذهبية)."),
    ("race-challenges", "Races & ranges", "Race Challenges", "Race Challenge Locations",
     "Every race challenge in GTA 6. You need a gold medal in 10 of the 13.",
     "أماكن تحديات السباق", "كل تحديات السباق في GTA 6. تحتاج إلى ميدالية ذهبية في 10 من 13."),
    ("underwater-discoveries", "Luxury watches, treasure & hidden items", "Underwater Discoveries", "Underwater Discovery Locations",
     "All underwater discoveries in GTA 6. Every one of the 33 is needed for 100% completion, and scuba gear helps.",
     "أماكن الاكتشافات تحت الماء", "كل الاكتشافات تحت الماء في GTA 6. تحتاج إلى الـ 33 كلها للـ 100%، ومعدات الغوص تساعدك."),
    ("messages-in-a-bottle", "Luxury watches, treasure & hidden items", "Messages in a Bottle", "Message in a Bottle Locations",
     "Every message in a bottle in GTA 6 with its map pin.",
     "أماكن رسائل الزجاجات", "كل رسائل الزجاجات في GTA 6 مع أماكنها على الخريطة."),
    ("1010-murals", "Standout vehicles", "1010 Murals", "1010 Murals & Free Cheetah Locations",
     "The murals by the artist 1010 in GTA 6. Find all 5 and a free Grotti Cheetah appears in a garage.",
     "أماكن جداريات 1010 وسيارة Cheetah المجانية", "جداريات الفنان 1010 في GTA 6. اعثر على الخمس كلها لتظهر لك سيارة Grotti Cheetah مجانية في المرأب."),
    ("wymans-car-parts", "Standout vehicles", "Wyman's Classic Car Parts", "Wyman's Classic Car Part Locations",
     "Every Wyman's Classic Car part in GTA 6, car by car, with where each part is hidden.",
     "أماكن قطع سيارات Wyman الكلاسيكية", "كل قطع سيارات Wyman الكلاسيكية في GTA 6، سيارةً بعد سيارة، مع مكان كل قطعة."),
]


def build(L):
    u = UI[L]
    D = DT.get(L, {}) if L != "en" else {}
    tr = lambda s: D.get(s, s)
    X = lambda s: TT(L, s)
    P = []

    def pin(id_):
        return '<a class="pin" href="%s#pin=%s">%s</a>' % (pre(L), e(id_), u["pin"])

    def thumb(id_):
        if id_ not in IMGS:
            return ""
        who = IMGSUB[IMGS[id_]] or "GTABase"
        return '<span class="th"><img data-tid="%s" alt="%s" loading="lazy"><span>%s</span></span>' % (
            e(id_), e(id_), e(u["photo"] + who + ("" if who == "GTABase" else " / GTABase")))

    def items(lst):
        out = ["<ol>"]
        for it in lst:
            d = it[2] if len(it) > 2 and it[2] else ""
            out.append("<li><b>%s</b>%s%s%s</li>" % (e(it[1]), ('<span class="d">%s</span>' % e(tr(d))) if d else "", thumb(it[0]),
                                                     pin(it[0]) if not str(it[0]).startswith("?") else ""))
        out.append("</ol>")
        return "".join(out)

    def intro(lead):
        return '<p class="lead">%s</p><a class="cta" href="%s">%s</a><p class="lead" style="font-size:15px">%s</p>' % (
            e(lead), pre(L), u["track"], u["saves"])

    def add(slug, kw, h1, desc, body, lead):
        if L in NEWL:
            kw, h1, lead = X(kw), X(h1), X(lead)
            desc = short(lead)
        P.append((slug, kw, h1, desc, intro(lead) + body))

    for slug, grp, name, kw, lead, kwa, leada in SIMPLE:
        lst = sub(grp, name)
        n = len(lst)
        if L != "ar":
            add(slug, kw, "All %d GTA 6 %s" % (n, kw),
                short("All %d GTA 6 %s with map pins. %s" % (n, kw.lower(), rest(lead))), items(lst), lead)
        else:
            add(slug, kwa, "%s في GTA 6 — كل الـ %d" % (kwa, n),
                short("%s في GTA 6: كل الـ %d مع مكانها على الخريطة. %s" % (kwa, n, rest(leada))), items(lst), leada)

    hoops = [g for g in FULL if "Basketball" in g[0]][0][1][0][1]
    if L != "ar":
        add("basketball-hoops", "Basketball Hoop Locations", "All %d GTA 6 Basketball Hoop Locations" % len(hoops),
            "All %d GTA 6 basketball hoops with map pins — you need 90 of 100 for 100%% completion." % len(hoops),
            items(hoops), "Every basketball hoop in GTA 6. You need 90 of the 100 for 100% completion.")
    else:
        add("basketball-hoops", "أماكن سلال كرة السلة", "أماكن سلال كرة السلة في GTA 6 — كل الـ %d" % len(hoops),
            "كل سلال كرة السلة في GTA 6 (%d) مع أماكنها. تحتاج إلى 90 من 100 للـ 100%%." % len(hoops),
            items(hoops), "كل سلة كرة سلة في GTA 6. تحتاج إلى 90 من الـ 100 للـ 100%.")

    mc = sub("Magazines, books & comics", "Comics") + sub("Magazines, books & comics", "Book Swaps")
    if L != "ar":
        add("comics-and-book-swaps", "Comics & Book Swap Locations", "GTA 6 Comics & Book Swap Locations",
            "Every comic and book swap in GTA 6 with map pins.", items(mc), "All comics and book swaps in GTA 6.")
    else:
        add("comics-and-book-swaps", "أماكن القصص المصورة وتبادل الكتب", "أماكن القصص المصورة وتبادل الكتب في GTA 6",
            "كل القصص المصورة ونقاط تبادل الكتب في GTA 6 مع أماكنها.", items(mc), "كل القصص المصورة ونقاط تبادل الكتب في GTA 6.")

    # Strangers & Freaks
    sfa = [g for g in FULL if "Strangers" in g[0]][0][1][0][1]
    sfb = [g for g in FULL if "Other side strands" in g[0]][0][1][0][1]
    if L != "ar":
        body = "<h2>%s</h2>" % e(X("Strands that count for the trophy")) + items(sfa) + "<h2>%s</h2>" % e(X("Other side strands (not needed for the trophy)")) + items(sfb)
        add("strangers-and-freaks", "Strangers & Freaks Locations", "GTA 6 Strangers & Freaks — All %d Strands and Where They Start" % (len(sfa) + len(sfb)),
            short("Every Strangers & Freaks strand in GTA 6: the %d that count for the trophy, plus %d other side strands, with when and where each one starts." % (len(sfa), len(sfb))),
            body, "The Strangers & Freaks trophy in GTA 6 needs 8 strands. Here are the strands that count, with the chapter each one opens in, plus the other side strands that don't count but are worth doing.")
    else:
        body = "<h2>القصص التي تُحتسب في الكأس</h2>" + items(sfa) + "<h2>قصص جانبية أخرى (لا تُحتسب في الكأس)</h2>" + items(sfb)
        add("strangers-and-freaks", "مهام الغرباء وغريبي الأطوار", "مهام الغرباء وغريبي الأطوار في GTA 6 — كل الـ %d قصة وأين تبدأ" % (len(sfa) + len(sfb)),
            short("كل قصص Strangers & Freaks في GTA 6: الـ %d التي تُحتسب في الكأس، و%d قصة جانبية أخرى، مع متى وأين تبدأ كل واحدة." % (len(sfa), len(sfb))),
            body, "كأس Strangers & Freaks في GTA 6 يحتاج إلى 8 قصص. هذه القصص التي تُحتسب مع الفصل الذي تُفتح فيه، ومعها القصص الجانبية الأخرى التي لا تُحتسب لكنها تستحق اللعب.")

    # AHOL street art
    ah = sub("AHOL street art & other scans — not in the WAiNK 100", "AHOL street art (own Collections list — not in the WAiNK 100)")
    if L != "ar":
        add("ahol-street-art", "AHOL Street Art Locations", "All %d GTA 6 AHOL Street Art Locations" % len(ah),
            short("All %d AHOL street art pieces in GTA 6 with map pins. Scan them with WAiNK; they have their own collection list and don't count toward the WAiNK 100." % len(ah)),
            items(ah), "Every AHOL street art piece in GTA 6. You scan them with WAiNK, but they sit in their own Collections list and are not part of the 100 WAiNK photos.")
    else:
        add("ahol-street-art", "أماكن رسومات AHOL الجدارية", "أماكن رسومات AHOL الجدارية في GTA 6 — كل الـ %d" % len(ah),
            short("كل رسومات AHOL الجدارية في GTA 6 (%d) مع أماكنها على الخريطة. تصوّرها بـ WAiNK، ولها قائمة مقتنيات خاصة ولا تُحتسب في صور WAiNK المئة." % len(ah)),
            items(ah), "كل رسومات AHOL الجدارية في GTA 6. تصوّرها بتطبيق WAiNK، لكنها في قائمة مقتنيات خاصة بها وليست من صور WAiNK المئة.")

    # Style magazines
    sm = sub("Magazines, books & comics", "Style Magazines")
    if L != "ar":
        add("style-magazines", "Style Magazine Locations", "All %d GTA 6 Style Magazine Locations" % len(sm),
            short("All %d style magazines in GTA 6 with map pins." % len(sm)), items(sm), "Every style magazine in GTA 6 and where to pick it up.")
    else:
        add("style-magazines", "أماكن مجلات الأزياء", "أماكن مجلات الأزياء في GTA 6 — كل الـ %d" % len(sm),
            short("كل مجلات الأزياء في GTA 6 (%d) مع أماكنها على الخريطة." % len(sm)), items(sm), "كل مجلة أزياء في GTA 6 وأين تجدها.")

    # 100% completion
    REQ = [
        ("strangers-and-freaks", "Strangers & Freaks", "8 strands for the trophy", "قصص الغرباء", "8 قصص للكأس"),
        ("illegal-operations", "Illegal Operations", "39 count for 100%", "العمليات غير القانونية", "39 تُحتسب في الـ 100%"),
        ("races", "Unique races", "30 of 40", "السباقات الفريدة", "30 من 40"),
        ("race-challenges", "Race Challenges", "gold medal in 10 of 13", "تحديات السباق", "ذهبية في 10 من 13"),
        ("stunt-jumps", "Stunts (jumps, bridges, knife flights, BASE jumps)", "300 for 100%", "الاستعراضات (قفزات وجسور وKnife Flights وBASE)", "300 للـ 100%"),
        ("basketball-hoops", "Basketball hoops", "90 of 100", "سلال كرة السلة", "90 من 100"),
        ("waink", "WAiNK photos", "100 across 5 sets", "صور WAiNK", "100 من 5 مجموعات"),
        ("meditation-spots", "Meditations", "15 of 18", "التأمل", "15 من 18"),
        ("magazines-and-books", "Magazines & books", "30 of 34 unique titles", "المجلات والكتب", "30 من 34 عنواناً"),
        ("cocaine-flamingos", "Cocaine flamingos", "100 of 125", "طيور فلامنغو الكوكايين", "100 من 125"),
        ("underwater-discoveries", "Underwater discoveries", "all 33", "الاكتشافات تحت الماء", "كل الـ 33"),
        ("unique-weapons", "Unique weapons", "count toward 100%", "الأسلحة الفريدة", "تُحتسب في الـ 100%"),
    ]
    pp_ = pre(L)
    rb = ["<ol>"]
    for sl, en, en2, ar, ar2 in REQ:
        nm, req = (ar, ar2) if L == "ar" else (X(en), X(en2))
        rb.append('<li><b><a href="%s%s/">%s</a></b><span class="d">%s</span></li>' % (pp_, sl, e(nm), e(req)))
    rb.append("</ol>")
    if L != "ar":
        add("100-percent-completion", "100% Completion Checklist", "GTA 6 100% Completion Checklist — Everything You Need",
            short("What GTA 6's 100% completion (A Long Road) needs: strands, races, stunts, hoops, WAiNK photos, meditations, magazines, flamingos and more, each linked to its full map list."),
            "".join(rb), "The A Long Road trophy needs 100% completion. This is what counts and how many of each you need. Tap any line for the full list with map pins.")
    else:
        add("100-percent-completion", "قائمة الإنجاز 100%", "قائمة الإنجاز 100% في GTA 6 — كل ما تحتاج إليه",
            short("ما تحتاج إليه للإنجاز 100% في GTA 6 (كأس A Long Road): القصص والسباقات والاستعراضات والسلال وصور WAiNK والتأمل والمجلات والفلامنغو وغيرها، مع رابط لكل قائمة على الخريطة."),
            "".join(rb), "كأس A Long Road يحتاج إلى إنجاز 100%. هذا ما يُحتسب وكم تحتاج من كل نوع. اضغط أي سطر لترى القائمة كاملة مع أماكنها على الخريطة.")

    # WAiNK
    sep = "، " if L == "ar" else ", "
    wb = []
    for sect, rows in WAINK.items():
        wb.append("<h2>%s</h2><ol>" % e(tr(sect)))
        for r in rows:
            parts = [tr(r[1]) if len(r) > 1 else "", REG[L].get(r[2], r[2]) if len(r) > 2 else ""]
            wb.append("<li><b>%s</b><span class=\"d\">%s</span></li>" % (e(r[0]), e(sep.join(x for x in parts if x))))
        wb.append("</ol>")
    if L != "ar":
        add("waink", "WAiNK Photo Locations", "All GTA 6 WAiNK Photo Locations (Landmarks, Curiosities, Sculptures)",
            "Every WAiNK landmark, curiosity, sculpture and No Flusher tag in GTA 6 — the full photo-collectible list.",
            "".join(wb), "The WAiNK photo collectibles in GTA 6: landmarks, curiosities, sculptures and No Flusher tags.")
    else:
        add("waink", "أماكن صور WAiNK", "كل أماكن صور WAiNK في GTA 6 (المعالم والغرائب والمنحوتات)",
            "كل معالم WAiNK وغرائبها ومنحوتاتها وعلامات No Flusher في GTA 6 — قائمة صور المقتنيات كاملة.",
            "".join(wb), "مقتنيات WAiNK في GTA 6: المعالم والغرائب والمنحوتات وعلامات No Flusher.")

    # Cards
    cb, by = [], {}
    for c in CARDS:
        by.setdefault(c[0], []).append(c)
    for si, s in enumerate(SETS):
        rows = by.get(si, [])
        if not rows:
            continue
        cb.append("<h2>%s <span class=\"tag\">%d %s</span></h2>" % (e(s[0]), s[1], u["cards"]))
        if len(s) > 2:
            cb.append('<p class="d">%s</p>' % e(tr(s[2])))
        cb.append("<ol>")
        for c in rows:
            rg = REG[L].get(c[3], c[3]) if c[3] else ""
            cb.append("<li><b>%s</b>%s<span class=\"d\">%s%s</span></li>" % (
                e(c[1]), (' <span class="tag">%s</span>' % e(tr(c[2]))) if c[2] else "", e(tr(c[4])), (" — " + e(rg)) if rg else ""))
        cb.append("</ol>")
    nc, nl = sum(s[1] for s in SETS), len(CARDS)
    if L != "ar":
        add("collectible-cards", "Collectible Card Locations", "GTA 6 Collectible Card Locations — All %d Cards in %d Sets (%d Spots Mapped)" % (nc, len(SETS), nl),
            "Every GTA 6 collectible card by set — %d cards across %d sets, including the missable Starlet Motel cards." % (nc, len(SETS)),
            "".join(cb), "GTA 6 has %d collectible cards across %d sets. %d card spots are mapped (some cards turn up in more than one place). Some cards are missable: the Starlet Motel ones lock after Chapter 2." % (nc, len(SETS), nl))
    else:
        add("collectible-cards", "أماكن البطاقات", "أماكن بطاقات GTA 6 — كل الـ %d بطاقة في %d مجموعة (%d مكان معروف)" % (nc, len(SETS), nl),
            "كل بطاقات GTA 6 حسب المجموعة — %d بطاقة في %d مجموعة، ومنها بطاقات Starlet Motel القابلة للفوات." % (nc, len(SETS)),
            "".join(cb), "في GTA 6 توجد %d بطاقة في %d مجموعة. لدينا %d مكاناً معروفاً للبطاقات (تظهر بعض البطاقات في أكثر من مكان). وبعض البطاقات قد تفوتك: بطاقات Starlet Motel تُقفل بعد الفصل 2." % (nc, len(SETS), nl))

    # Trophies
    tb = ["<table><tr><th>%s</th><th>%s</th><th>%s</th></tr>" % (u["trophy"], u["grade"], u["how"])]
    for t in TROPHIES:
        tb.append("<tr><td><b>%s</b></td><td>%s</td><td>%s</td></tr>" % (e(t[0]), GR[L].get(t[1], t[1]), e(tr(t[3])) if len(t) > 3 else ""))
    tb.append("</table>")
    if L != "ar":
        add("trophies", "Trophy List", "GTA 6 Trophy List — All %d Trophies & How to Unlock Them" % len(TROPHIES),
            "The full GTA 6 trophy list: all %d trophies with how to unlock each one, including the hidden and missable ones." % len(TROPHIES),
            "".join(tb), "Every GTA 6 trophy and how to get it. Use the checklist to tick them off as you go.")
    else:
        add("trophies", "قائمة الكؤوس", "قائمة كؤوس GTA 6 — كل الـ %d كأساً وطريقة الحصول عليها" % len(TROPHIES),
            "قائمة كؤوس GTA 6 كاملة بالعربية: كل الـ %d كأساً وطريقة كل منها، ومنها المخفية وما قد يفوتك." % len(TROPHIES),
            "".join(tb), "كل كأس في GTA 6 وطريقة الحصول عليها. ضع عليها علامة في القائمة وأنت تلعب.")

    # Missables
    mb = []
    CHX = dict(CHAPI); CHX["2"] = [[r[0], r[1], ""] for r in CH2]
    for ch in sorted(CHX, key=int):
        mb.append("<h2>%s</h2><ol>" % (u["chapter"] % ch))
        for r in CHX[ch]:
            mb.append("<li><b>%s</b><span class=\"d\">%s</span>%s</li>" % (
                e(tr(r[0])), e(tr(r[1])), pin(r[2]) if len(r) > 2 and r[2] and not r[2].startswith("?") else ""))
        mb.append("</ol>")
    if L != "ar":
        add("missables", "Missables by Chapter", "GTA 6 Missables — Everything You Can Miss, Chapter by Chapter",
            "Every missable in GTA 6 by chapter: cards, meditations, garages and trophies that lock forever once a chapter ends.",
            "".join(mb), "GTA 6 has no mission replay, so some things are gone for good once you move on. Here is everything to clear before each chapter ends.")
    else:
        add("missables", "الأشياء القابلة للفوات", "الأشياء التي قد تفوتك في GTA 6 — فصلاً بفصل",
            "كل ما قد يفوتك في GTA 6 حسب الفصل: بطاقات وتأملات ومرائب وكؤوس تُقفل إلى الأبد إذا انتهى الفصل.",
            "".join(mb), "لا توجد إعادة للمهمات في GTA 6، لذا قد تفوتك بعض الأشياء إلى الأبد إذا تقدّمت. هذا كل ما يجب أن تُنهيه قبل نهاية كل فصل.")

    # Story missions
    sb = []
    for ch in MIS:
        sb.append("<h2>%s</h2><ol>" % e(tr(ch[0])))
        sb.extend("<li><b>%s</b></li>" % e(x) for x in ch[1])
        sb.append("</ol>")
    nm = sum(len(c[1]) for c in MIS)
    if L != "ar":
        add("story-missions", "Story Mission List", "GTA 6 Story Missions — Full List of All %d Main Missions in Order" % nm,
            "The full list of GTA 6 story missions in order, chapter by chapter (%d missions)." % nm,
            "".join(sb), "Every main story mission in GTA 6, in order, split by chapter.")
    else:
        add("story-missions", "قائمة مهمات القصة", "مهمات قصة GTA 6 — القائمة الكاملة لكل الـ %d مهمة بالترتيب" % nm,
            "قائمة مهمات قصة GTA 6 كاملة بالترتيب، فصلاً بفصل (%d مهمة)." % nm,
            "".join(sb), "كل مهمات القصة الرئيسية في GTA 6 بالترتيب، مقسّمة حسب الفصل.")

    # Garages
    gb = ["<table><tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr>" % (u["garage"], u["loc"], u["price"], u["get"])]
    for g in GARAGES:
        gb.append("<tr><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            e(tr(g[0])), e(tr(g[1])), e(tr(g[2])), e(" — ".join(tr(x) for x in g[3:] if x))))
    gb.append("</table>")
    if L != "ar":
        add("garages", "Garage Locations", "All GTA 6 Garages — Locations, Prices & How to Unlock",
            "Every garage in GTA 6 with location, price and how to unlock it. Each garage you buy adds parking space.",
            "".join(gb), "Every garage in GTA 6, what it costs and how to unlock it.")
    else:
        add("garages", "أماكن المرائب", "كل مرائب GTA 6 — أماكنها وأسعارها وطريقة فتحها",
            "كل مرآب في GTA 6 مع مكانه وسعره وطريقة فتحه. كل مرآب تشتريه يضيف لك مكاناً لسيارة.",
            "".join(gb), "كل مرآب في GTA 6، وكم سعره، وكيف تفتحه.")
    # Safe & door codes
    cdb = ["<table><tr><th>%s</th><th>%s</th><th>%s</th></tr>" % (tuple(X(x) for x in ("Code", "Where", "Notes")) if L != "ar" else ("الرمز", "المكان", "ملاحظات"))]
    for c in CODES:
        cdb.append("<tr><td><b>%s</b></td><td>%s</td><td>%s</td></tr>" % (e(tr(c[0])), e(tr(c[1])), e(tr(c[2])) + ((" — " + e(tr(c[3]))) if len(c) > 3 and c[3] else "")))
    cdb.append("</table>")
    if L != "ar":
        add("safe-codes", "Safe & Door Codes", "All GTA 6 Safe Codes & Door Codes (%d)" % len(CODES),
            "Every known GTA 6 safe code and keypad door code: Kingpin Bowling 0300, Brooks Boatworks 6823, La Cascara 6969 and more.",
            "".join(cdb), "Every safe and keypad code found in GTA 6 so far. Store, bank and jewelry safes change every robbery — look for a note or screen nearby.")
    else:
        add("safe-codes", "رموز الخزنات والأبواب", "كل رموز خزنات وأبواب GTA 6 (%d رمزاً)" % len(CODES),
            "كل رموز الخزنات والأبواب المعروفة في GTA 6: Kingpin Bowling 0300 و Brooks Boatworks 6823 و La Cascara 6969 وغيرها.",
            "".join(cdb), "كل رموز الخزنات والأبواب المعروفة في GTA 6. يتغير رمز خزنات المتاجر والبنوك والمجوهرات في كل سرقة — ابحث عن ورقة أو شاشة قريبة.")

    # Meditation spots
    mdb = ["<ol>"]
    for m in MED:
        mdb.append("<li><b>%s</b><span class=\"d\">%s — %s</span></li>" % (e(tr(m[0])), e(tr(m[1])), e(tr(m[4])) if len(m) > 4 else ""))
    mdb.append("</ol>")
    if L != "ar":
        add("meditation-spots", "Meditation Spots", "All GTA 6 Meditation Spots — 18 Meditations at 10 Locations",
            "Every GTA 6 meditation spot for the Positive Mental Attitude trophy: 10 locations, 18 meditations, and which ones need both Jason and Lucia.",
            "".join(mdb), "Meditate at every spot for the Positive Mental Attitude trophy. Most spots count once for Jason and once for Lucia; 100% needs 15 of 18.")
    else:
        add("meditation-spots", "أماكن التأمل", "كل أماكن التأمل في GTA 6 — 18 تأملاً في 10 أماكن",
            "كل أماكن التأمل في GTA 6 لكأس Positive Mental Attitude: 10 أماكن و18 تأملاً، وما يحتاج منها إلى Jason و Lucia.",
            "".join(mdb), "تأمّل في كل مكان لتحصل على كأس Positive Mental Attitude. تُحتسب أغلب الأماكن مرة لـ Jason ومرة لـ Lucia، وتحتاج الـ 100% إلى 15 من 18.")

    # Side missions (Strangers & Freaks)
    smb = []
    for pp in PEOPLE:
        smb.append("<h2>%s%s</h2>" % (e(tr(pp[1])), (' <span class="tag">%s</span>' % ("Strangers &amp; Freaks" )) if pp[4] else ""))
        if pp[7]:
            smb.append('<p class="d">%s</p>' % e(tr(pp[7])))
        if pp[8]:
            smb.append('<p class="d">⚠️ %s</p>' % e(tr(pp[8])))
        smb.append("<ol>" + "".join("<li><b>%s</b>%s</li>" % (e(m[0]), ('<span class="d">%s</span>' % e(tr(m[1]))) if m[1] else "") for m in pp[9]) + "</ol>")
    if L != "ar":
        add("side-missions", "Side Missions (Strangers & Freaks)", "All GTA 6 Side Missions — Strangers & Freaks, Where They Start",
            "Every GTA 6 side mission (Strangers & Freaks) with where it starts, which chapter, missable warnings and which 8 count for the trophy.",
            "".join(smb), "Every side questline in GTA 6, in the order they open, with where each one starts and what you can miss.")
    else:
        add("side-missions", "المهمات الجانبية", "كل المهمات الجانبية في GTA 6 — Strangers & Freaks وأين تبدأ",
            "كل مهمات GTA 6 الجانبية (Strangers & Freaks): أين تبدأ، وفي أي فصل، وما قد يفوتك، والـ 8 التي تُحتسب للكأس.",
            "".join(smb), "كل سلاسل المهمات الجانبية في GTA 6 بترتيب فتحها، مع مكان بداية كل منها وما قد يفوتك.")

    # All vehicles
    vb = ["<table><tr><th>%s</th><th>%s</th><th>%s</th></tr>" % (tuple(X(x) for x in ("Vehicle", "Class / maker", "Based on")) if L != "ar" else ("المركبة", "الفئة / الشركة", "مأخوذة من"))]
    for v in sorted(VALL, key=lambda x: (x[2], x[1])):
        vb.append("<tr><td><b>%s</b>%s</td><td>%s</td><td>%s</td></tr>" % (e(v[1]), ('<span class="d">%s</span>' % e(tr(v[10]))) if len(v) > 10 and v[10] else "", e(v[2] + " · " + v[3]), e(v[4])))
    vb.append("</table>")
    if L != "ar":
        add("all-vehicles", "All Vehicles", "Every GTA 6 Vehicle — All %d Cars, Bikes, Boats & Aircraft" % len(VALL),
            "The full GTA 6 vehicle list: all %d cars, bikes, boats, planes and helicopters with class, maker and the real car each is based on." % len(VALL),
            "".join(vb), "Every vehicle in GTA 6, sorted by class, with the real-life model it's based on and where to find the special ones.")
    else:
        add("all-vehicles", "كل المركبات", "كل مركبات GTA 6 — %d بين سيارة ودراجة نارية وقارب وطائرة" % len(VALL),
            "قائمة مركبات GTA 6 كاملة: كل الـ %d سيارة ودراجة نارية وقارب وطائرة مع الفئة والشركة والمركبة الحقيقية المأخوذة منها." % len(VALL),
            "".join(vb), "كل مركبة في GTA 6 مرتبة حسب الفئة، مع الموديل الحقيقي المأخوذة منه ومكان المميزة منها.")

    # All weapons
    wb2 = ["<table><tr><th>%s</th><th>%s</th><th>%s</th></tr>" % (tuple(X(x) for x in ("Weapon", "Class / maker", "How to get")) if L != "ar" else ("السلاح", "الفئة / الشركة", "كيف تحصل عليه"))]
    for w in sorted(WALL, key=lambda x: (x[2], x[1])):
        wb2.append("<tr><td><b>%s</b></td><td>%s</td><td>%s</td></tr>" % (e(w[1]), e(w[2] + (" · " + w[4] if w[4] else "")), e(tr(w[9])) if len(w) > 9 and w[9] else ""))
    wb2.append("</table>")
    if L != "ar":
        add("all-weapons", "All Weapons", "Every GTA 6 Weapon — All %d Guns, Unique Variants & Where to Get Them" % len(WALL),
            "The full GTA 6 weapon list: all %d weapons including unique variants, with the shop or spot where each one is found." % len(WALL),
            "".join(wb2), "Every weapon in GTA 6 — standard guns and unique variants — with the shop or spot for each one.")
    else:
        add("all-weapons", "كل الأسلحة", "كل أسلحة GTA 6 — %d سلاحاً والنسخ الفريدة وأين تجدها" % len(WALL),
            "قائمة أسلحة GTA 6 كاملة: كل الـ %d سلاحاً مع النسخ الفريدة، والمتجر أو المكان الذي تجد فيه كلاً منها." % len(WALL),
            "".join(wb2), "كل سلاح في GTA 6 — العادية والنسخ الفريدة — مع المتجر أو المكان لكل منها.")
    return P


def url(L, slug):
    return "%s%s%s/" % (SITE, pre(L), slug)


def render(L, P, slug, kw, h1, desc, body):
    u = UI[L]
    MD = mdate(url(L, slug), h1 + desc + body)
    me, other = url(L, slug), url("ar" if L == "en" else "en", slug)
    oth_l = "ar" if L == "en" else "en"
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc, "inLanguage": L,
          "dateModified": MD, "mainEntityOfPage": me, "publisher": {"@type": "Organization", "name": "GTA Guide to Platinum", "url": SITE + "/"}}
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "GTA Guide to Platinum", "item": SITE + pre(L)},
        {"@type": "ListItem", "position": 2, "name": kw, "item": me}]}
    nav = '<nav class="more"><b>%s</b><br>%s</nav>' % (u["more"], "".join(
        '<a href="%s">%s</a>' % (url(L, s), e(k)) for s, k, *_ in P if s != slug))
    alt = "".join('<link rel="alternate" hreflang="%s" href="%s">' % (x, url(x, slug)) for x in LANGS) + '<link rel="alternate" hreflang="x-default" href="%s">' % url("en", slug)
    return """<!DOCTYPE html><html lang="%s" dir="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s | GTA Guide to Platinum</title><meta name="description" content="%s"><link rel="canonical" href="%s">%s
<meta property="og:type" content="article"><meta property="og:url" content="%s"><meta property="og:title" content="%s"><meta property="og:description" content="%s">
<meta property="og:image" content="%s/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:type" content="image/jpeg"><meta property="og:site_name" content="GTA Guide to Platinum"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://gta6platinum.com/og.jpg">
<script type="application/ld+json">%s</script><script type="application/ld+json">%s</script><style>%s</style></head><body>
<header><a href="%s">GTA Guide to Platinum</a><a href="%s" hreflang="%s">%s</a></header><main><p style="font-size:14px;margin:0"><a href="%s">%s</a> › %s</p><h1>%s</h1>%s%s
<a class="cta" href="%s">%s</a></main>
<footer>%s %s · %s · <a href="/">gta6platinum.com</a></footer>%s</body></html>""" % (
        L, "rtl" if L == "ar" else "ltr", e(h1), e(desc), me, alt, me, e(h1), e(desc), SITE,
        json.dumps(ld, ensure_ascii=False), json.dumps(crumbs, ensure_ascii=False), CSS,
        pre(L), other, oth_l, u["other"], pre(L), u["home"], e(kw), e(h1), body, nav, pre(L), u["open"], u["updated"], MD, u["credit"], THUMB_JS)


urls = [SITE + "/"]
count = 0
for L in LANGS:
    P = build(L)
    base = ROOT if L == "en" else os.path.join(ROOT, L)
    u = UI[L]
    hub = "<ul>" + "".join('<li><a href="%s"><b>%s</b></a><span class="d">%s</span></li>' % (url(L, s), e(h), e(dd)) for s, k, h, dd, b in P) + "</ul>"
    hub_intro = '<p class="lead">%s</p><a class="cta" href="%s">%s</a>' % (
        e(TT(L, "Pick a guide below, or open the interactive checklist to track everything at once.") if L != "ar"
          else "اختر الدليل الذي تريده، أو افتح القائمة التفاعلية وتابع كل شيء دفعة واحدة."), pre(L), u["track"])
    title = TT(L, "Every GTA 6 Collectible & Trophy Guide") if L != "ar" else "كل أدلة GTA 6 بالعربية: المقتنيات والكؤوس"
    desc = (TT(L, "All GTA 6 collectible location guides in one place — meteorites, cards, watches, weapons, WAiNK, trophies and missables.") if L != "ar"
            else "كل أدلة أماكن المقتنيات في GTA 6 بمكان واحد — النيازك والبطاقات والساعات والأسلحة وWAiNK والكؤوس والأشياء التي قد تفوتك.")
    P.append(("guides", u["all_guides"], title, desc, hub_intro + hub))
    for slug, kw, h1, dsc, body in P:
        d = os.path.join(base, slug)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(render(L, P, slug, kw, h1, dsc, body))
        urls.append(url(L, slug))
        count += 1

open(os.path.join(ROOT, "sitemap.xml"), "w").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join("<url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (x, (DATES.get(x) or [0, TODAY])[1]) for x in urls) + "</urlset>\n")
json.dump(DATES, open(DATES_F, "w"), indent=0, sort_keys=True)
open(os.path.join(ROOT, "robots.txt"), "w").write("User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % SITE)
print("pages:", count)
json.dump({k: sorted(v) for k, v in MISSING.items()}, open("/tmp/seo_missing.json", "w"), ensure_ascii=False, indent=0)
print("missing:", {k: len(v) for k, v in MISSING.items()})
