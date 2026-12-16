import json,urllib.request,urllib.parse,subprocess,os
TXT=["祖母の家の裏には、古い堰がありました。","子どもの頃、あの堰の上だけは、走るなと言われていました。","理由を聞くと、祖母は少し黙ってから、こう言いました。","あそこにはね、立ってる人がいるの。","今でも、水の音にまじって、ときどき、膝を叩くような音が、聞こえるんです。"]
V=[("1 夜語トバリ（いまの語り）","vv",118,dict(speedScale=0.78,pitchScale=-0.03,intonationScale=1.1)),
   ("2 阿井田 茂 Calm（前の語り）","av",1310138977,{}),
   ("3 fumifumi（落ち着いた青年）","av",606865152,{}),
   ("4 立神ケイ（低め・ぼそぼそ）","av",87094656,{}),
   ("5 すきやき馬太郎（落ち着いた話し方）","av",1141110496,{}),
   ("6 yukyu（男性）","av",1099751712,{}),
   ("7 まい（妖艶な女性）","av",1431611904,{}),
   ("8 みちのくあいり 恐怖","av",1717361477,{}),
   ("9 morioki（大人の女性）","av",497929760,{})]
def post(url,data=None,ctype="application/json"):
    req=urllib.request.Request(url,data=data,method="POST",headers={"Content-Type":ctype})
    return urllib.request.urlopen(req).read()
os.environ["NO_PROXY"]="127.0.0.1,localhost"
op=urllib.request.build_opener(urllib.request.ProxyHandler({})); urllib.request.install_opener(op)
for i,(name,eng,sid,ov) in enumerate(V):
    base="http://127.0.0.1:50021" if eng=="vv" else "http://127.0.0.1:10101"
    parts=[]
    for j,t in enumerate(TXT):
        q=json.loads(post(f"{base}/audio_query?text={urllib.parse.quote(t)}&speaker={sid}"))
        if eng=="av": q.update(speedScale=0.80,intonationScale=1.3,tempoDynamicsScale=1.3)
        q.update(ov); q["postPhonemeLength"]=0.45
        w=post(f"{base}/synthesis?speaker={sid}",json.dumps(q).encode())
        p=f"/tmp/claude-0/vs/{i}_{j}.wav"; open(p,"wb").write(w); parts.append(p)
    lst=f"/tmp/claude-0/vs/{i}.txt"; open(lst,"w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",lst,"-ar","44100","-ac","1",f"/tmp/claude-0/vs/v{i}.wav"],check=True)
    print(name,"ok")
json.dump([v[0] for v in V],open("/tmp/claude-0/vs/names.json","w"),ensure_ascii=False)
