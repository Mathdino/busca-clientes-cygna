import csv, re, json, sys
csv.field_size_limit(10**8)
rows=[]
for reg,f in [('Guarulhos','mk-guarulhos.csv'),('Zona Leste','mk-zl.csv'),('Zona Norte','mk-zn.csv')]:
    for x in csv.DictReader(open(f,encoding='utf-8')):
        x['reg']=reg; rows.append(x)
seen=set(); U=[]
for x in rows:
    if x['place_id'] in seen: continue
    seen.add(x['place_id']); U.append(x)

AUTO=re.compile(r"market ?4 ?u|aut[oô]nom|smart ?market|mercado inteligente|mini ?market|minimarket|quitandinha|honest|yesymart|plug ?n|recomend[oô]|market gru|lojinha|self ?market|24 ?h|mercadinho do cond|condom[ií]nio|box ?market|uso? market|f[aá]cil market|natu|mercado de condom", re.I)
COND=re.compile(r"condom[ií]nio|\bcond\.|residencial|edif[ií]cio|\bed\.|torre|bloco|\bapto|t[eé]rreo|spazio|parque |vila |jardins? |reserva |vista |vivaz|plano&|helbor|cyrela|tenda|mrv|living|home|club|resort", re.I)
MENT=re.compile(r"mini ?mercado|minimercado|mercadinho|market ?4|mercado aut[oô]nomo|market|lojinha|conveni[eê]ncia", re.I)
BIG=re.compile(r"carrefour|assa[ií]|atacad|\bdia\b|extra|p[aã]o de a|sonda|hirota|oxxo|mambo|nagumo|ag[uú]ia|barbosa|rold[aã]o|tenda atac|makro|shibata|dav[oó]|semar|lopes|g barbosa|big bom|bergamini|ricoy|violeta|negreiros|joanin|andorinha|ssupermercado|supermercados|hortifruti|sacol", re.I)
SP=re.compile(r"Guarulhos|S[aã]o Paulo", re.I)

out=[]
for x in U:
    t,a,c=x['title'],x['address'],x['category']
    blob=' '.join([x.get('about',''),x.get('descriptions',''),x.get('user_reviews','')[:20000]])
    if not SP.search(a): continue
    is_condo_listing = c in ('Condominium complex','Apartment complex','Apartment building','Housing complex','Residential complex') or re.search(r'^(condom[ií]nio|residencial|edif[ií]cio|cond\.)',t,re.I)
    reason=None; tier=None
    if is_condo_listing:
        if MENT.search(t) :
            tier='A'; reason='Listagem do condomínio com minimercado no nome'
        elif MENT.search(blob):
            m=MENT.search(blob); tier='A'; reason='Avaliações/descrição do condomínio citam "%s"'%m.group(0)
        else:
            tier='C'; reason='Condomínio retornado na busca por mercado autônomo (sem confirmação textual)'
    elif AUTO.search(t) and not BIG.search(t):
        if re.search(r"condom[ií]nio|\bcond\b|residencial|edif[ií]cio|torre|bloco|t[eé]rreo",t+' '+a,re.I):
            tier='A'; reason='Minimercado com condomínio identificado no nome/endereço'
        elif re.search(r"para condom|franquead|unidade|^market ?4 ?u (s[aã]o paulo|guarulhos)$",t,re.I) and not re.search(r"cond",a,re.I):
            tier='X'; reason='Escritório/franquia da marca (não é um condomínio)'
        else:
            tier='B'; reason='Minimercado autônomo; condomínio a confirmar pelo endereço'
    else:
        continue
    out.append(dict(regiao=x['reg'],tier=tier,motivo=reason,nome=t,categoria=c,endereco=a,telefone=x['phone'],
        site=x['website'],avaliacao=x['review_rating'],n_aval=x['review_count'],link=x['link'],place_id=x['place_id'],
        lat=x['latitude'],lon=x['longitude']))
json.dump(out,open('classificados.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
from collections import Counter
print(Counter((o['regiao'],o['tier']) for o in out))
for o in out:
    if o['tier'] in 'AB': print(o['tier'],o['regiao'],'|',o['nome'][:55],'|',o['endereco'][:80],'|',o['telefone'],'|',o['motivo'][:50])
