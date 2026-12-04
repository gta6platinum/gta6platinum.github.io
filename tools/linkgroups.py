# Builds var LINKS in tools/master.html: groups of checklist keys that are the SAME thing
# (one collectible found at several spots, or the same item listed in several tabs).
# Ticking one key ticks its whole group. Sources: GTABase same-name entries
# (tools/gtabase_dupes.json), our titles (magazines, cards), GTL/CARDS/PINK gid links.
# Card groups never merge two different colours of the same card.
import json,re,os,collections
D=os.path.dirname(os.path.abspath(__file__));p=os.path.join(D,'master.html');s=open(p).read()
def J(v):
  i=s.index(v)+len(v);return json.JSONDecoder().raw_decode(s,i)[0]
F=J('var FULL=');CARDS=J('var CARDS=');SETS=J('var SETS=');GTL=J('var GTL=');SYNCX=J('var SYNCX=')
PINK=J('var PINK=') if 'var PINK=' in s else {}
k0=s.index('"MAGS": [');MAGS=json.JSONDecoder().raw_decode(s,s.index('[',k0+6))[0]
title={};G2K=collections.defaultdict(list)
for g in F:
  for sec,items in g[1]:
    for it in items: title['z'+it[0]]=(g[0],sec,it[1]);G2K[it[0]].append('z'+it[0])
for i,c in enumerate(CARDS): title['c%d'%i]=('card',SETS[c[0]][0],'%s card: %s (%s)'%(SETS[c[0]][0],c[1],c[2]))
def cid(k):
  t=title.get(k)
  if not t: return None
  m=re.match(r'^(.*?) card: (.*?)(?: \(([^)]*)\))?\s*$',t[2])
  if not m or not ('card' in t[0].lower()): return None
  col=(m.group(3) or '').strip().lower()
  if col in ('','—','-'): col=None
  nm=re.sub(r'\s*#\d+$','',m.group(2).strip().lower())
  return (t[1].lower(),nm,col)
par={};ids={}
def f(x):
  par.setdefault(x,x)
  while par[x]!=x: par[x]=par[par[x]];x=par[x]
  return x
def ident(k):
  if k not in ids:
    c=cid(k);ids[k]={(c[0],c[1]):{c[2]}} if c and c[2] else {}
  return ids[k]
refused=[]
def u(a,b,why):
  ra,rb=f(a),f(b)
  if ra==rb: return
  A,B=ident(ra),ident(rb)
  for key in set(A)&set(B):
    if A[key]!=B[key] and A[key] and B[key]:
      refused.append((why,a,b,key,A[key],B[key]));return
  par[ra]=rb
  for key,v in A.items(): B.setdefault(key,set()).update(v)
# 1) our own titles: magazines and cards
def nmag(t):
  t=t.lower().strip();t=re.sub(r'^book:\s*','',t);t=re.sub(r'\(.*?\)','',t);t=re.sub(r'\s*#\s*\d+\s*$','',t);t=re.sub(r'\s+\d+\s*$','',t)
  if not t.startswith(('styling','tattoo')): t=re.sub(r'\bmagazine\b','',t)
  t=t.replace('driveshaft','drive shaft');t=re.sub(r'[^a-z0-9ê ]+',' ',t);return re.sub(r'\s+',' ',t).strip()
by=collections.defaultdict(list)
for g in F:
  if 'Magazine' not in g[0]: continue
  for sec,items in g[1]:
    if sec=='Book Swaps': continue
    for it in items:
      n=nmag(it[1])
      if n and not re.match(r'^(styling magazine|tattoo magazine)$',n) and not re.search(r'rack|magazines|magazine behind|comics ',it[1].lower()): by['m|'+n].append('z'+it[0])
for i,m in enumerate(MAGS): by['m|'+nmag(m[0])].append('b%d'%i)
for k in title:
  c=cid(k)
  if c: by[('c',)+c].append(k)
for L in by.values():
  for k in L[1:]: u(L[0],k,'title')
# 2) GTABase: same name = same collectible
for grp in json.load(open(os.path.join(D,'gtabase_dupes.json'))):
  ks=[k for g in grp for k in G2K.get(g,[])]
  for k in ks[1:]: u(ks[0],k,'gtabase')
# 3) the same pin/gid listed in other tabs
def J2(v):
  i=s.index(v)+len(v);return json.JSONDecoder().raw_decode(s,s.index('[',i-1))[0]
OT={}
for nm,pf,ix in (('var CARS=','v',0),('var GARAGES=','x',0),('var WEAP=','g',0)):
  for i,x in enumerate(J(nm)): OT[pf+str(i)]=str(x[ix])
for nm,pf in (('"RANDY": [','r'),('"MOSES": [','o')):
  k1=s.index(nm);
  for i,x in enumerate(json.JSONDecoder().raw_decode(s,s.index('[',k1+len(nm)-1))[0]): OT[pf+str(i)]=x[0]
for i,m in enumerate(MAGS): OT['b%d'%i]=m[0]
for gi,(gn,L) in enumerate(J('var WAINK=').items()):
  for i,w in enumerate(L): OT['w%d_%d'%(gi,i)]=w[0]
for i,m in enumerate(J('var MED=')): OT['m%d'%i]=m[0]+' meditation'
import difflib
STOP={'card','book','the','magazine','issue','of','a','in','is','to','and'}
def toks(t):
  t=re.sub(r'\(.*?\)','',(t or '').lower());t=t.split(' card: ')[-1]
  return {w for w in re.findall(r'[a-z0-9ê]+',t) if w not in STOP and not w.isdigit()}
def same(a,b):
  ta=toks(title[a][2] if a in title else OT.get(a,'')); tb=toks(title[b][2] if b in title else OT.get(b,''))
  if not ta or not tb: return False
  if len(ta&tb)/len(ta|tb)>=0.5 or ta<=tb or tb<=ta: return True
  return difflib.SequenceMatcher(None,' '.join(sorted(ta)),' '.join(sorted(tb))).ratio()>=0.8
def link(k,g,why):
  if not g or g[0]=='?' or g.endswith('*') or k[0]=='k': return
  for z in G2K.get(g,[]):
    if z.startswith('zfence'): continue
    ca,cb=cid(k),cid(z)
    if ca and cb and (difflib.SequenceMatcher(None,ca[1].replace('&','and'),cb[1].replace('&','and')).ratio()<0.85 or (ca[2] and cb[2] and ca[2]!=cb[2])):
      skipped.append((why+'-card',k,z));continue
    if same(k,z): u(k,z,why)
    else: skipped.append((why,k,z))
skipped=[]
for i,c in enumerate(CARDS):
  if len(c)>6 and c[6]: link('c%d'%i,c[6],'cards')
for k,g in GTL.items(): link(k,g,'gtl')
for k,g in SYNCX.items():
  for z in G2K.get(g,[]): u(k,z,'syncx')
for k,g in PINK.items():
  if isinstance(g,str) and k[0]!='p': link(k,g,'pin')

# 4) same thing listed in two tabs, matched by unique name
XDD=J('var XD=');CH2=J('var CH2=')
def nn(t):
  t=(t or '').lower().replace('’',"'");t=re.sub(r'\(.*?\)','',t);t=re.sub(r'^(card|book|magazine|comic):\s*','',t)
  t=re.sub(r'⚠️.*$','',t);t=re.sub(r'[^a-z0-9ê ]+',' ',t);return re.sub(r'\s+',' ',t).strip()
def zin(pred):
  return [k for k,t in title.items() if k.startswith('z') and pred(t)]
def match(src,tgt,why):
  tg=collections.defaultdict(set)
  for k in tgt: tg[nn(title[k][2] if k in title else OT.get(k,''))].add(k)
  for k,name in src:
    c=tg.get(nn(name))
    if not c: continue
    roots={f(x) for x in c}
    if len(roots)==1 or len(c)<=1:
      for x in c: u(k,x,why)
smash=zin(lambda t:"smash" in t[1].lower())
match([('j%d'%i,x[1]) for i,x in enumerate(XDD['ROB'])],smash,'rob')
match([('s%d'%i,x[0]) for i,x in enumerate(XDD['WRECK'])],zin(lambda t:'underwater' in t[1].lower()),'wreck')
uw=zin(lambda t:'unique weapon' in t[0].lower())
match([('g%d'%i,OT['g%d'%i]) for i in range(len(J('var WEAP=')))],uw,'weap')
byn=collections.defaultdict(list)
for k in uw: byn[nn(title[k][2])].append(k)
for L2 in byn.values():
  for k in L2[1:]: u(L2[0],k,'weap-name')
wl=zin(lambda t:'waink' in t[0].lower() and 'landmark' in t[1].lower())
byn=collections.defaultdict(list)
for k in wl: byn[nn(title[k][2])].append(k)
for L2 in byn.values():
  for k in L2[1:]: u(L2[0],k,'waink-name')
veh=zin(lambda t:"randy" in t[2].lower() or "moses" in t[2].lower())
cars=[('v%d'%i,OT['v%d'%i]) for i in range(len(J('var CARS=')))]
rk=[('r%d'%i,OT['r%d'%i]) for i in range(len(XDD['RANDY']))]
match(cars,[k for k,_ in rk],'cars-randy')
def nveh(t): return nn(re.sub(r"\(randy's list\)|\(moses'? ?(request)?\)",'',t.lower()))
tv=collections.defaultdict(set)
for k in veh: tv[nveh(title[k][2])].add(k)
for k,n in rk+[('o%d'%i,OT['o%d'%i]) for i in range(len(XDD['MOSES']))]:
  for x in tv.get(nveh(n),()): u(k,x,'veh')
# Chapter 2 to-dos that are a card or a magazine
cardz=[k for k in title if cid(k)]
for i,x in enumerate(CH2):
  m=re.match(r'^(card|book|magazine):\s*(.*)$',x[0].strip(),re.I)
  if not m: continue
  nm=nn(m.group(2))
  if m.group(1).lower()=='card': c=[k for k in cardz if cid(k)[1]==nm]
  else: c=[k for k,t in title.items() if 'Magazine' in t[0] and nmag(t[2])==nmag(m.group(2))]
  if c and len({f(k) for k in c})==1: u('h%d'%i,c[0],'ch2')
# cards written without a colour join the only colour that card has
byc=collections.defaultdict(list)
for k in cardz: byc[cid(k)[:2]].append(k)
for key,L2 in byc.items():
  # a card written without a colour is only the same as the Standard one (or another colourless entry)
  base=[k for k in L2 if cid(k)[2] in (None,'standard')]
  for k in base[1:]: u(base[0],k,'card-nocolour')

# hand-checked pairs the name test misses
for a,b in [('g10','zweapon-spawn-014'),('c216','zcard-backyard-wrestling-005'),('c243','zcard-legends-of-ratface-004'),('c244','zcard-legends-of-ratface-006'),('c248','zcard-legends-of-ratface-016'),('c323','zcollectible-card-120'),('c353','zcollectible-card-113'),('c375','zcollectible-card-122'),('c379','zhidden-package-004'),
  ('c441','zcard-ed-comics-005'),('c443','zcard-ed-comics-015'),('c224','c441'),('c476','zcard-right-wing-008'),('c235','c476'),
  ('c383','zcard-los-santos-pounders-016'),('c241','zcard-right-wing-002'),('c156','zcard-vice-city-club-de-futbol-003'),
  ('zhidden-package-213','zhidden-package-217'),   # same weed bag on the pallet by the box (2 submissions, 4 m apart)
  ('zhidden-package-018','zhidden-package-128'),('zhidden-package-018','zeaster-egg-036'),  # giant crab lab easter egg x3
  ('zhidden-package-016','zmagazine-050'),
  ('zluxury-watch-017','zluxury-watch-037'),       # Crowex 'Ratface' on the same penthouse floor
  ('zluxury-watch-005','zluxury-watch-041'),
  # Dec 4 duplicate audit (pins < ~10 m apart, same thing)
  ('zluxury-watch-015','zluxury-watch-036'),        # Belpoint sunken yacht safe watch (Moe confirmed)
  ('zhidden-package-029','zcocaine-flamingo-061'),  # Key Lento house-corner flamingo
  ('zhidden-package-034','zcocaine-flamingo-015'),  # Port Gellhorn trailer park flamingo
  ('zcocaine-flamingo-020','zcocaine-flamingo-022'),# small-island swamp camp flamingo by the chair
  ('zscoop-container-156','zscoop-container-163'),  # same SCOOP container (cocaine)
  ('zmeteorite-145','zmeteorite-149'),              # few metres east of the Leonida Bay carcass
  ('zeaster-egg-022','zeaster-egg-104'),            # Underwater Facility 1 = Underwater Base
  ('zbook-swap-007','zbook-swap-010'),              # Killer Prom turtle bookcase
  ('zstandout-vehicle-078','zstandout-vehicle-134'),# Leonida Man Seashark
  ('zcard-right-wing-014','zcard-right-wing-035'),  # Right Wing (Red), Bayside Apartments ground floor
  ('f3','zhidden-package-071')]:                    # Belpoint: flamingo inside the burning container      # watch by the safe, top floor (one entry unnamed)        # tattoo magazine on the UV-zapper shack
  ok=lambda x:x in title or x in OT or re.match(r'^f\d+$',x)
  if ok(a) and ok(b): u(a,b,'manual')
C=collections.defaultdict(list)
for k in list(par): C[f(k)].append(k)
groups=sorted(sorted(v) for v in C.values() if len(v)>1)
line='var LINKS='+json.dumps(groups,separators=(',',':'))+';'
# distinct spots per group (pins closer than ~80 m are the same spot), in checklist order
import math
PIN=json.load(open(os.path.join(D,'..','map','pins.json')))
ORD={};n0=0
for g in F:
  for sec,items in g[1]:
    for it in items: ORD['z'+it[0]]=n0;n0+=1
SP={}
for gi,grp in enumerate(groups):
  kept=[]
  for k in sorted(grp,key=lambda k:(0 if k.startswith('z') else 1,ORD.get(k,1e9))):
    pp=PIN.get(k)
    if not pp: continue
    if any(math.dist(pp[:2],PIN[x][:2])<2.5 for x in kept): continue
    kept.append(k)
  kept.sort(key=lambda k:ORD.get(k,1e9))
  if len(kept)>1: SP[gi]=kept
line+='\nvar SPOTS='+json.dumps(SP,separators=(',',':'))+';'

if 'var LINKS=' in s: s=re.sub(r'var LINKS=\[.*?\];\n(var SPOTS=\{.*?\};\n)?',lambda m:line+'\n',s,count=1)
else: s=s.replace('var PINGID=',line+'\nvar PINGID=',1)
open(p,'w').write(s)
if __name__=='__main__':
  print(len(groups),'groups,',sum(len(g) for g in groups),'keys; refused',len(refused))
  for r in refused[:40]: print(' refused',r)
  print('skipped',len(skipped))
  for r in skipped: print(' skip',r[0],r[1],OT.get(r[1],title.get(r[1],('','',''))[2])[:40],'|',r[2],title.get(r[2],('','',''))[2][:40])
