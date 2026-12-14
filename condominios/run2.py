import json, time, urllib.request, sys
B="http://localhost:8080/api/v1/jobs"
def call(m,u,b=None):
    r=urllib.request.Request(u,data=json.dumps(b).encode() if b else None,headers={"Content-Type":"application/json"},method=m)
    return urllib.request.urlopen(r,timeout=120).read()
for name,f,lat,lon in [("gru","kw2-guarulhos.txt","-23.4538","-46.5333"),("zl","kw2-zl.txt","-23.5400","-46.5000"),("zn","kw2-zn.txt","-23.4850","-46.6250")]:
    kws=[l.strip() for l in open(f,encoding='utf-8') if l.strip()]
    jid=json.loads(call("POST",B,{"name":"cond-"+name,"keywords":kws,"lang":"pt","zoom":14,"lat":lat,"lon":lon,"fast_mode":False,"radius":15000,"depth":5,"email":True,"max_time":5400}))["id"]
    print(name,jid,flush=True)
    while True:
        s=json.loads(call("GET",B+"/"+jid))["Status"]
        if s in("ok","failed"): break
        time.sleep(30)
    print(name,s,flush=True)
    open("cond-"+name+".csv","wb").write(call("GET",B+"/"+jid+"/download"))
print("ALLDONE")
