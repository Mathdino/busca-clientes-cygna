import subprocess, shutil
"""Coleta retomável de leads Cygna (beleza/estética) via scraper local do Google Maps.

Uso: python -X utf8 coletar.py            (retoma de onde parou; estado em estado.json)
Saída: leads-<fase>.csv por fase + leads-cygna-todos.csv (consolidado, sem duplicados).
"""
import csv, json, os, re, sys, time, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import scrape  # reusa _fetch_html/_find_socials do kit
from plano import NICHOS, locais

csv.field_size_limit(10**8)
DIR = os.path.dirname(os.path.abspath(__file__))
API = "http://localhost:8080/api/v1/jobs"
EST = os.path.join(DIR, "estado.json")
GEO = os.path.join(DIR, "geocache.json")
LOG = os.path.join(DIR, "coleta.log")
CAMPOS = ["fase", "uf", "cidade", "local_busca", "segmento", "nome", "instagram", "telefone", "celular_whatsapp",
          "endereco", "nota", "avaliacoes", "categoria", "website", "link_maps", "place_id"]

ALVO = re.compile(r"beleza|barbe|est[eé]tic|\bspa\b|unha|manicure|c[ií]lio|sobrancelha|depila|massag|cabele|"
                  r"maquia|micropig|podolog|sal[aã]o|nail|lash|esmalt|beauty|hair|barber|depil|bronze|"
                  r"dermato|harmoniza|laser", re.I)
SEG = [("Barbearia", r"barbe"), ("Clínica de estética", r"est[eé]tic|harmoniza|dermato|laser"),
       ("Nail designer / esmalteria", r"unha|manicure|nail|esmalt"), ("Lash designer", r"c[ií]lio|lash"),
       ("Sobrancelhas / micropigmentação", r"sobrancelha|micropig"), ("Depilação", r"depila"),
       ("Spa / massagem", r"\bspa\b|massag"), ("Salão de beleza", r"sal[aã]o|beleza|cabele|hair|beauty")]
IG_RE = re.compile(r"instagram\.com/([A-Za-z0-9_.]+)", re.I)


def log(msg):
    line = time.strftime("%d/%m %H:%M:%S ") + msg
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def api(method, url, body=None):
    for tent in range(5):
        try:
            r = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                       headers={"Content-Type": "application/json"}, method=method)
            return urllib.request.urlopen(r, timeout=120).read()
        except Exception as e:
            log(f"  api erro ({e}), tentativa {tent + 1}")
            time.sleep(30)
    raise RuntimeError("API indisponível")


def load(path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception:
        return default


def geocode(q, cache):
    if q in cache:
        return cache[q]
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({"format": "json", "limit": 1, "q": q})
    try:
        hits = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": scrape.UA}), timeout=30).read())
        time.sleep(1.1)
        cache[q] = [hits[0]["lat"], hits[0]["lon"]] if hits else None
    except Exception:
        cache[q] = None
    json.dump(cache, open(GEO, "w", encoding="utf-8"), ensure_ascii=False)
    return cache[q]


def handle_ig(url):
    m = IG_RE.search(url or "")
    if not m or m.group(1).lower() in scrape._SKIP_HANDLE:
        return ""
    return "@" + m.group(1).rstrip(".").lower()


def celular(tel):
    d = re.sub(r"\D", "", tel or "")
    if d.startswith("55") and len(d) in (12, 13):
        d = d[2:]
    return "sim" if len(d) == 11 and d[2] == "9" else ""


def segmento(cat, nome):
    for s, rx in SEG:
        if re.search(rx, cat or "", re.I):
            return s
    for s, rx in SEG:
        if re.search(rx, nome or "", re.I):
            return s
    return "Outro (beleza)"


def processar(rows, fase, cidade, uf, busca):
    out = []
    for x in rows:
        if not ALVO.search((x.get("category") or "") + " " + (x.get("title") or "")):
            continue
        site = x.get("website") or ""
        out.append({"fase": fase, "uf": uf, "cidade": cidade, "local_busca": busca,
                    "segmento": segmento(x.get("category"), x.get("title")), "nome": x.get("title", ""),
                    "instagram": handle_ig(site), "telefone": x.get("phone", ""), "celular_whatsapp": celular(x.get("phone")),
                    "endereco": x.get("address", ""), "nota": x.get("review_rating", ""), "avaliacoes": x.get("review_count", ""),
                    "categoria": x.get("category", ""), "website": site, "link_maps": x.get("link", ""), "place_id": x.get("place_id", "")})
    # Instagram pelo site (quando o site do Maps não é o próprio Instagram)
    todo = [r for r in out if r["website"] and not r["instagram"] and not re.search(r"facebook\.com|wa\.me|whatsapp|linktr", r["website"], re.I)]
    def work(r):
        r["instagram"] = handle_ig(scrape._find_socials(scrape._fetch_html(r["website"]))["instagram"])
    with ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(work, todo))
    # linktree/bio: tenta também
    for r in out:
        if not r["instagram"] and re.search(r"linktr|linklist|bio\.site|beacons", r["website"], re.I):
            r["instagram"] = handle_ig(scrape._find_socials(scrape._fetch_html(r["website"]))["instagram"])
    return out


def gravar(novos, fase, vistos):
    arq_fase = os.path.join(DIR, f"leads-{fase}.csv")
    arq_all = os.path.join(DIR, "leads-cygna-todos.csv")
    add = []
    for r in novos:
        if r["place_id"] and r["place_id"] in vistos:
            continue
        vistos.add(r["place_id"]); add.append(r)
    for arq in (arq_fase, arq_all):
        novo = not os.path.exists(arq)
        with open(arq, "a", encoding="utf-8-sig" if novo else "utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=CAMPOS, delimiter=";")
            if novo:
                w.writeheader()
            w.writerows(add)
    return len(add)


def main():
    est = load(EST, {"feitos": []})
    cache = load(GEO, {})
    vistos = set()
    arq_all = os.path.join(DIR, "leads-cygna-todos.csv")
    if os.path.exists(arq_all):
        vistos = {r["place_id"] for r in csv.DictReader(open(arq_all, encoding="utf-8-sig"), delimiter=";")}
    L = locais()
    falhas_seguidas = 0
    for i, (fase, busca, cidade, uf, geoq) in enumerate(L, 1):
        if busca in est["feitos"]:
            continue
        while shutil.disk_usage(DIR).free < 3 * 1024**3:
            log("  disco C: com menos de 3 GB livres: pausa de 10 min (libere espaço)")
            time.sleep(600)
        ll = geocode(geoq, cache) or geocode(f"{cidade}, {uf}, Brasil", cache) or ["-23.55", "-46.63"]
        kws = [f"{k} em {busca}" for _, k in NICHOS]
        log(f"[{i}/{len(L)}] {fase} | {busca} ({ll[0]},{ll[1]})")
        jid = json.loads(api("POST", API, {"name": "cygna-" + busca, "keywords": kws, "lang": "pt", "zoom": 14,
                                           "lat": str(ll[0]), "lon": str(ll[1]), "fast_mode": False, "radius": 8000,
                                           "depth": 4, "email": False, "max_time": 2400}))["id"]
        while True:
            s = json.loads(api("GET", f"{API}/{jid}"))["Status"]
            if s in ("ok", "failed"):
                break
            time.sleep(20)
        rows = []
        if s == "ok":
            raw = api("GET", f"{API}/{jid}/download").decode("utf-8", "replace")
            rows = list(csv.DictReader(raw.splitlines()))
        api("DELETE", f"{API}/{jid}")
        if s != "ok" or not rows:
            falhas_seguidas += 1
            log(f"  {s}, {len(rows)} linhas (falhas seguidas: {falhas_seguidas})")
            if falhas_seguidas >= 3:
                log("  3 falhas/vazios seguidos: possível bloqueio do Google, pausa de 30 min")
                time.sleep(1800); falhas_seguidas = 0
            continue
        falhas_seguidas = 0
        leads = processar(rows, fase, cidade, uf, busca)
        n = gravar(leads, fase, vistos)
        ig = sum(1 for r in leads if r["instagram"])
        est["feitos"].append(busca)
        json.dump(est, open(EST, "w", encoding="utf-8"), ensure_ascii=False)
        log(f"  {len(rows)} brutos -> {len(leads)} beleza ({ig} c/ IG) -> {n} novos | total {len(vistos)}")
        subprocess.run([sys.executable, "-X", "utf8", os.path.join(DIR, "planilha.py")], capture_output=True)
    log("FIM")


if __name__ == "__main__":
    main()
