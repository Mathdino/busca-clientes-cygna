import csv, re, json
csv.field_size_limit(10**8)
def reg_cep(a):
    m=re.search(r'(\d{5})-?\d{3}',a)
    if not m: 
        if re.search('Guarulhos',a): return 'Guarulhos'
        return None
    c=int(m.group(1))
    if 7000<=c<=7399: return 'Guarulhos'
    if 2000<=c<=2999: return 'Zona Norte'
    if 3000<=c<=3999 or 8000<=c<=8499: return 'Zona Leste'
    return None
CONDO_CAT=re.compile(r'condom|apartment|apartament|residencial|housing|conjunto habitacional|edif',re.I)
TERM=re.compile(r'market ?4 ?u|mercado aut[oô]nomo|minimercado aut[oô]nomo|mini ?mercado|minimercado|mercadinho|mini ?market|minimarket|smart ?store|market small|honest market|lojinha|mercado (?:interno|24 ?h)|loja de conveni[eê]ncia|conveni[eê]ncia',re.I)
STRONG=re.compile(r'market ?4 ?u|aut[oô]nomo|market small|smart ?store|honest market|mini ?market|minimarket',re.I)
INSIDE=re.compile(r'dentro|intern|no condom[ií]nio|do condom[ií]nio|no pr[eé]dio|do pr[eé]dio|na portaria|no t[eé]rreo|condom[ií]nio (?:tem|possui|conta)|tem (?:um |uma )?(?:mini|mercad|lojinha|market)|possui|conta com|lazer|estrutura|academia|piscina|24 ?h',re.I)
NEAR=re.compile(r'perto|pr[oó]xim|ao lado|em frente|redondeza|regi[aã]o|bairro|arredor|vizinh|rua de tr[aá]s|esquina|a poucos|minutos|caminhando|localiza',re.I)
NEG=re.compile(r'n[aã]o tem (?:um |nenhum )?(?:mini|mercad|lojinha)|falta (?:um )?(?:mini|mercad)|poderia ter|deveria ter',re.I)
def sentences(t): return re.split(r'(?<=[.!?\n])\s+',t)
def evidence(x):
    texts=[]
    try:
        for rv in json.loads(x.get('user_reviews') or '[]') or []:
            texts.append(rv.get('Description') or '')
    except Exception: pass
    texts+= [x.get('descriptions',''), x.get('about','')]
    strong=[];med=[]
    for t in texts:
        for s in sentences(t):
            m=TERM.search(s)
            if not m or NEG.search(s): continue
            win=s[max(0,m.start()-120):m.end()+120]
            if STRONG.search(s): strong.append(s.strip()); continue
            if INSIDE.search(win) and not NEAR.search(win): med.append(s.strip())
    return strong,med
rows=[]
for f in ['cond-gru.csv','cond-zl.csv','cond-zn.csv','mk-guarulhos.csv','mk-zl.csv','mk-zn.csv']:
    for x in csv.DictReader(open(f,encoding='utf-8')): x['_src']=f; rows.append(x)
seen={}; 
for x in rows: seen.setdefault(x['place_id'],x)
out=[]
for x in seen.values():
    a=x['address']; reg=reg_cep(a)
    if not reg: continue
    t=x['title']; c=x['category']
    is_condo= bool(CONDO_CAT.search(c)) or bool(re.match(r'(condom[ií]nio|residencial|cond\.|edif[ií]cio|conjunto residencial)',t,re.I))
    ev=None; conf=None
    if is_condo:
        s,m=evidence(x)
        if TERM.search(t): ev=t; conf='Alta'
        elif s: ev=s[0]; conf='Alta'
        elif m: ev=m[0]; conf='Média'
    else:
        # minimercado listado com nome de condominio no titulo/endereco
        if TERM.search(t) and re.search(r'condom[ií]nio [A-Z]|cond\.? edif|residencial [A-Z]',t+' | '+a) and not re.search(r'para condom|em condom|de condom',t,re.I):
            ev='Minimercado listado no Google Maps: '+t; conf='Alta'
    if not ev: continue
    em=x.get('emails','')
    out.append({'Região':reg,'Condomínio':t,'Confiança':conf,'Evidência do minimercado':ev[:300],
      'Telefone (portaria/adm)':x['phone'],'E-mail':em,'Site':x['website'],'Endereço':a,
      'Responsável listado no Google':(json.loads(x['owner']).get('name','') if x.get('owner','').startswith('{') else ''),
      'Link Google Maps':x['link']})
out.sort(key=lambda o:(o['Região'],o['Confiança']!='Alta',o['Condomínio']))
with open('condominios-com-minimercado.csv','w',encoding='utf-8-sig',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(out[0].keys()),delimiter=';'); w.writeheader(); w.writerows(out)
from collections import Counter
print(len(out),Counter((o['Região'],o['Confiança']) for o in out))
print(sum(1 for o in out if o['Telefone (portaria/adm)']),'com tel;',sum(1 for o in out if o['E-mail']),'com email')
for o in out: print(o['Região'][:3],o['Confiança'][:1],'|',o['Condomínio'][:45],'|',o['Telefone (portaria/adm)'],'|',o['Evidência do minimercado'][:110])
