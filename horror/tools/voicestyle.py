import json,urllib.request,urllib.parse,subprocess,re
op=urllib.request.build_opener(urllib.request.ProxyHandler({})); urllib.request.install_opener(op)
TXT=open("/tmp/claude-0/mos/txt3.txt").read().strip()
N=len(re.sub(r"[、。…「」\s]","",TXT))
V=[("1 阿井田 茂 Calm（男性・30〜40代）",1310138977),("2 にせ（男性・若め）",1937616896),("3 澤原 玄二郎（男性・阿井田と同じ声優）",2029042368),("4 kokuren（男性・とても低い）",417974880),("5 morioki（大人の女性）",497929760),("6 ほのか（20代女性）",808373280)]
def post(u,d=None): return urllib.request.urlopen(urllib.request.Request(u,data=d,method="POST",headers={"Content-Type":"application/json"})).read()
def dur(p): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True).stdout)
out=[]
for name,sid in V:
    q0=json.loads(post(f"http://127.0.0.1:10101/audio_query?text={urllib.parse.quote(TXT)}&speaker={sid}"))
    sp=0.85
    for _ in range(3):
        q=dict(q0); q.update(speedScale=sp,intonationScale=1.2,tempoDynamicsScale=1.2,pauseLengthScale=1.7,postPhonemeLength=0.6)
        p=f"/tmp/claude-0/mos/w3/{sid}.wav"; open(p,"wb").write(post(f"http://127.0.0.1:10101/synthesis?speaker={sid}",json.dumps(q).encode()))
        rate=N/dur(p)*60
        if abs(rate-300)<12: break
        sp=round(sp*300/rate,3)
    print(name,sid,"speed",sp,"rate",round(rate))
    out.append((name,p))
json.dump(out,open("/tmp/claude-0/mos/w3/list.json","w"),ensure_ascii=False)
