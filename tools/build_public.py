import re
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"sync_pink.py")).read())
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"linkgroups.py")).read().replace("if __name__=='__main__':","if False:"),{"__file__":__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"linkgroups.py"),"__name__":"x"})
s=open('tools/master.html').read()
s=re.sub(r'<script type="application/json" id="state">.*?</script>','<script type="application/json" id="state">{"t":0,"s":{}}</script>',s,count=1,flags=re.S)
def rep(o,n):
    global s; assert s.count(o)>=1,o[:60]; s=s.replace(o,n)
rep('<title>GTA 6 — Platinum Workspace</title>','<title>GTA Guide to Platinum</title>')
rep('GTA 6 — Platinum Workspace 🌴','GTA Guide to Platinum 🌴')
rep('var SKEY="gta6plat_v1"','var SKEY="gta6guide_public_v1"')
rep('syncMsg="Saved on this device"','syncMsg="Your progress is saved in this browser on this device"')
rep('if(window.claude&&window.claude.use){window.claude.use("db")','if(false&&window.claude&&window.claude.use){window.claude.use("db")')
rep('var DEFCHAP="2";','var DEFCHAP="";')
s=s.replace('MOBT=["ch2","gmap","more","full"];','MOBT=["ch2","gmap","cards","full"];')
rep('try{CHAP=localStorage.getItem("gta6chap")','try{CHAP=localStorage.getItem("gta6chap_pub")')
rep('try{localStorage.setItem("gta6chap",CHAP)','try{localStorage.setItem("gta6chap_pub",CHAP)')
rep("no email needed</a></footer>","no email needed</a><br>© 2026 GTA Guide to Platinum (our code, text & design). Videos © their creators. Official site: <a href=\"https://gta6platinum.com/\">gta6platinum.com</a><br><a href=\"/premium/\" data-lp=\"premium\" style=\"color:#f2a93b;font-weight:700\">Platinum Pass</a> · <a href=\"/terms/\" data-lp=\"terms\">Terms & Conditions</a> · <a href=\"/privacy/\" data-lp=\"privacy\">Privacy Policy</a> · <a href=\"/refund/\" data-lp=\"refund\">Refund Policy</a> · <a href=\"/contact/\" data-lp=\"contact\">Contact & Complaints</a></footer>")
open('index.html','w').write(s)
# --- footer translations (public-only strings) ---
import json,os
s=open('index.html').read()
FT={"Map pins & the full checklist link to ":("دبابيس الخريطة والقائمة الكاملة مرتبطة بموقع ","Los pines del mapa y la lista completa enlazan a "),
" — go show them some love.":(" — ادعموهم بزيارة."," — pásate a darles apoyo."),
"© 2026 GTA Guide to Platinum (our code, text & design). Videos © their creators. Official site: ":("© 2026 GTA Guide to Platinum (الشيفرة البرمجية والنصوص والتصميم ملك لنا). مقاطع الفيديو © لأصحابها. الموقع الرسمي: ","© 2026 GTA Guide to Platinum (nuestro código, textos y diseño). Videos © sus creadores. Sitio oficial: "),
"Platinum Pass":("باقة البلاتينيوم","Platinum Pass"),"Terms & Conditions":("الشروط والأحكام","Términos y condiciones"),"Privacy Policy":("سياسة الخصوصية","Política de privacidad"),"Refund Policy":("سياسة الاسترجاع","Política de reembolso"),"Contact & Complaints":("التواصل والشكاوى","Contacto y reclamaciones"),
". Fan-made, not affiliated with Rockstar Games or GTABase.":(". دليل من صنع معجب، غير تابع لـ Rockstar Games ولا GTABase.",". Hecho por fans, sin relación con Rockstar Games ni GTABase.")}
i=s.index('var DT=')+7;j=s.index(';\nfunction T(',i);DT=json.loads(s[i:j])
for k,(a,e) in FT.items():
    for kk in (k,k.strip()): DT['ar'][kk]=a if kk==k else a.strip(); DT['es'][kk]=e if kk==k else e.strip()
# footer strings for the newer languages live next to their translation extras
for _L in [x for x in DT if x not in ('ar','es')]:
    _fx={}
    _fp=os.path.join(os.path.dirname(os.path.abspath(__file__)),'i18n_ft_%s.json'%_L)
    if os.path.exists(_fp): _fx=json.load(open(_fp))
    for k,v in _fx.items():
        for kk in (k,k.strip()): DT[_L][kk]=v if kk==k else v.strip()
s=s[:i]+json.dumps(DT,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+s[j:]
open('index.html','w').write(s)

# --- share preview / SEO (public only) ---
s=open('index.html').read()
meta=('<meta name="description" content="Free GTA 6 platinum guide: every trophy, collectible, card, WAiNK spot, code and car, with a checklist that saves your progress. English, Arabic, Spanish, German, French and Portuguese.">'
 '<link rel="canonical" href="https://gta6platinum.com/">'
 '<meta property="og:type" content="website"><meta property="og:url" content="https://gta6platinum.com/">'
 '<meta property="og:title" content="GTA Guide to Platinum"><meta property="og:description" content="Every GTA 6 trophy, collectible, code and car in one free checklist — English · العربية · Español · Deutsch · Français · Português">'
 '<meta property="og:image" content="https://gta6platinum.com/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:type" content="image/jpeg"><meta property="og:site_name" content="GTA Guide to Platinum"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://gta6platinum.com/og.jpg">'
 '<link rel="icon" type="image/png" href="/favicon.png">')
if 'og:image' not in s:
    s=s.replace('<title>GTA Guide to Platinum</title>','<title>GTA Guide to Platinum</title>'+meta,1)
open('index.html','w').write(s)
# --- static crawlable links to the per-collectible guide pages (tools/make_seo.py) ---
import subprocess,sys
subprocess.run([sys.executable,'tools/make_seo.py'],check=True,stdout=subprocess.DEVNULL)
import re as _re,html as _html
_sm=[u.split('gta6platinum.com/')[1] for u in _re.findall(r'<loc>([^<]*)</loc>',open('sitemap.xml').read())]
_pages=[p for p in _sm if p and p.strip('/')]
_ENL={"collectible-cards":"Cards","waink":"WAiNK","guides":"All guides","safe-codes":"Safe & door codes","base-jumps":"BASE jumps","scoop-containers":"SCOOP containers"}
def _arlab(path):
    try:h=_html.unescape(_re.search(r'<h1[^>]*>([^<]*)',open(path.strip('/')+'/index.html').read()).group(1))
    except Exception:return None
    t=_re.split(r' في GTA 6| — |: | – | \(',h)[0]
    t=_re.sub(r'^(أماكن|مواقع|قائمة|كل)\s+','',t).replace(' GTA 6','').strip()
    return t
_en=[];_ar=[]
_ORDER=["missables","trophies","story-missions","side-missions","meteorites","collectible-cards","luxury-watches","hidden-packages","unique-weapons","waink","safe-codes","garages","all-vehicles","all-weapons","standout-vehicles"]
def _key(p):
    sl=p.strip('/').split('/')[-1]
    return (_ORDER.index(sl) if sl in _ORDER else 99, sl)
for p in sorted(_pages,key=_key):
    sl=p.strip('/').split('/')[-1]
    if p.split('/')[0] in ('es','de','fr','pt'): continue
    if p.startswith('ar/'):
        l=_arlab(p)
        if l:_ar.append('<a href="/%s" lang="ar">%s</a>'%(p,_html.escape(l)))
    else:
        _en.append('<a href="/%s">%s</a>'%(p,_html.escape(_ENL.get(sl,sl.replace('-',' ').capitalize()))))
_css=('<style>#seoGuides{max-width:860px;margin:0 auto;padding:16px 16px 130px;font:14px/1.5 Overpass,sans-serif;color:#b9c3cf}'
 '#seoGuides section{background:#0b0221f2;border:1px solid #3a2a55;border-radius:14px;padding:12px 14px;margin:0 0 12px}'
 '#seoGuides h2{font-size:15px;margin:0 0 8px;color:#fff;text-shadow:none}'
 '#seoGuides .gl{display:flex;flex-wrap:wrap;gap:6px 8px}'
 '#seoGuides .gl a{display:inline-flex;align-items:center;min-height:30px;padding:2px 10px;border-radius:999px;border:1px solid #3a2a55;color:#f2a93b;text-decoration:none;background:#160a2a;unicode-bidi:isolate}'
 '#seoGuides .gl a:hover{border-color:#f2a93b}</style>')
nav=(_css+'<nav id="seoGuides" aria-label="Guides">'
 '<section dir="ltr" lang="en"><h2>GTA 6 location guides</h2><div class="gl">'+''.join(_en)+'</div></section>'
 '<section dir="rtl" lang="ar"><h2>أدلة GTA 6 بالعربية</h2><div class="gl">'+''.join(_ar)+'</div></section>'
 '<section><h2>GTA 6 guides in more languages</h2><div class="gl"><a href="/es/guides/" lang="es">Guías en español</a><a href="/de/guides/" lang="de">Guides auf Deutsch</a><a href="/fr/guides/" lang="fr">Guides en français</a><a href="/pt/guides/" lang="pt">Guias em português</a></div></section>'
 '</nav><script>(function(){try{if((localStorage.getItem("gta6lang")||"")==="ar"){var n=document.getElementById("seoGuides");n.insertBefore(n.children[1],n.children[0])}}catch(e){}})()</script>')
s=open('index.html').read();i=s.rindex('</body>');s=s[:i]+nav+'\n'+s[i:];open('index.html','w').write(s)
# --- lighter page: move the ar/es translations out of index.html; only the visitor's language is loaded ---
import hashlib,os
s=open('index.html').read()
open('/tmp/index_full.html','w').write(s)  # full single-file copy for tools/t.js
k='var DT='
i=s.index(k)+len(k);dec=json.JSONDecoder();DT,end=dec.raw_decode(s[i:]);j=i+end
os.makedirs('i18n',exist_ok=True)
ver={}
for L in [x for x in DT if x!='en']:
    body='window.__DT'+L+'='+json.dumps(DT[L],ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+';'
    open('i18n/%s.js'%L,'w').write(body);ver[L]=hashlib.md5(body.encode()).hexdigest()[:8]
s=s[:i]+'{'+','.join('"%s":window.__DT%s||{}'%(L,L) for L in DT if L!='en')+'}'+s[j:]
loader=('<script>(function(){var L="en";try{L=localStorage.getItem("gta6lang")||""}catch(e){}if(!L){var m=/gta6lang=(\\w+)/.exec(window.name||"");L=m?m[1]:"en"}var q=/^\\/(ar|es|de|fr|pt)\\//.exec(location.pathname)||/[?&]lang=(en|ar|es|de|fr|pt)\\b/.exec(location.search);if(q)L=q[1];'
        'var V=%s;if(V[L])document.write(\'<script src="/i18n/\'+L+\'.js?v=\'+V[L]+\'"><\\/script>\')})();</script>')%json.dumps(ver)
s=s.replace('<head>','<head>'+loader,1)
open('index.html','w').write(s)

s=open('index.html').read();i=s.rindex('</body>');s=s[:i]+'<script>document.addEventListener("click",function(ev){var a=ev.target&&ev.target.closest&&ev.target.closest("a[data-lp]");if(!a)return;var L="en";try{L=(typeof LANG!=="undefined"&&LANG)||localStorage.getItem("gta6lang")||"en"}catch(e){}if(/^(ar|es|de|fr|pt)$/.test(L))a.href="/"+L+"/"+a.getAttribute("data-lp")+"/"},true)</script>'+s[i:];open('index.html','w').write(s)
# --- store + policy pages (en/ar/es), appended to sitemap after the guide nav is built ---
subprocess.run([sys.executable,'tools/make_legal.py'],check=True,stdout=subprocess.DEVNULL)

# --- per-language home pages (/ar/ /es/ /de/ /fr/ /pt/) so search engines and link previews see each language ---
HOMES={
 "ar":("دليل بلاتينيوم GTA 6 – كل التروفيات والمقتنيات | GTA Guide to Platinum","دليل بلاتينيوم GTA 6 بالعربي: كل التروفيات والمقتنيات والبطاقات والأكواد والسيارات، مع قائمة تحفظ تقدّمك.","ar_SA"),
 "es":("Guía de platino de GTA 6: todos los trofeos y coleccionables | GTA Guide to Platinum","Guía de platino de GTA 6 en español: todos los trofeos, coleccionables, cartas, códigos y coches, con una checklist que guarda tu progreso.","es_ES"),
 "de":("GTA 6 Platin-Guide: alle Trophäen und Sammelobjekte | GTA Guide to Platinum","GTA 6 Platin-Guide auf Deutsch: alle Trophäen, Sammelobjekte, Karten, Codes und Autos, mit einer Checkliste, die deinen Fortschritt speichert.","de_DE"),
 "fr":("Guide platine GTA 6 : tous les trophées et objets à collectionner | GTA Guide to Platinum","Guide platine GTA 6 en français : tous les trophées, objets à collectionner, cartes, codes et voitures, avec une checklist qui sauvegarde ta progression.","fr_FR"),
 "pt":("Guia de platina de GTA 6: todos os troféus e colecionáveis | GTA Guide to Platinum","Guia de platina de GTA 6 em português: todos os troféus, colecionáveis, cartas, códigos e carros, com uma checklist que salva seu progresso.","pt_BR"),
}
SITE="https://gta6platinum.com/"
alt='<link rel="alternate" hreflang="en" href="%s"><link rel="alternate" hreflang="x-default" href="%s">'%(SITE,SITE)+''.join('<link rel="alternate" hreflang="%s" href="%s%s/">'%(L,SITE,L) for L in HOMES)
root=open('index.html').read()
if 'hreflang="de"' not in root:
    root=root.replace('<link rel="canonical" href="https://gta6platinum.com/">','<link rel="canonical" href="https://gta6platinum.com/">'+alt,1)
    open('index.html','w').write(root)
import html as _h
for L,(ti,de,loc) in HOMES.items():
    t=root
    u=SITE+L+'/'
    t=t.replace('<title>GTA Guide to Platinum</title>','<title>%s</title>'%_h.escape(ti),1)
    t=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="%s">'%_h.escape(de),t,count=1)
    t=t.replace('<link rel="canonical" href="https://gta6platinum.com/">','<link rel="canonical" href="%s">'%u,1)
    t=t.replace('<meta property="og:url" content="https://gta6platinum.com/">','<meta property="og:url" content="%s"><meta property="og:locale" content="%s">'%(u,loc),1)
    t=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="%s">'%_h.escape(ti.split(' | ')[0]),t,count=1)
    t=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="%s">'%_h.escape(de),t,count=1)
    t=re.sub(r'<html([^>]*)\blang="[^"]*"',lambda m:'<html'+m.group(1)+'lang="%s"'%L,t,count=1)
    os.makedirs(L,exist_ok=True); open(os.path.join(L,'index.html'),'w').write(t)
sm=open('sitemap.xml').read()
add=''.join('<url><loc>%s%s/</loc><lastmod>%s</lastmod></url>\n'%(SITE,L,__import__('datetime').date.today().isoformat()) for L in HOMES if '<loc>%s%s/</loc>'%(SITE,L) not in sm)
if add: sm=sm.replace('</urlset>',add+'</urlset>'); open('sitemap.xml','w').write(sm)
