import json,urllib.request,urllib.parse,subprocess,os,sys
import numpy as np, onnxruntime as ort
op=urllib.request.build_opener(urllib.request.ProxyHandler({})); urllib.request.install_opener(op)
TXT=["三年くらい前の話です。","当時、私は町の郷土資料館で、収蔵庫の整理をする仕事をしていました。","古い段ボールを開けると、カビと湿った紙のにおいがして、正直あまり好きな仕事ではなかったです。","その日、一番下の箱から、黒い表紙のノートが出てきました。","表紙には、鉛筆で小さく、言うな、とだけ書いてありました。","なんだか嫌な感じがして、その日は、ノートを開かずに帰りました。"]
V=[("夜語トバリ","vv",118,dict(speedScale=0.78,pitchScale=-0.03,intonationScale=1.1)),
   ("青山龍星","vv",13,dict(speedScale=0.9)),
   ("阿井田 茂 Calm","av",1310138977),("fumifumi","av",606865152),("立神ケイ","av",87094656),
   ("すきやき馬太郎","av",1141110496),("yukyu","av",1099751712),("まい","av",1431611904),
   ("みちのくあいり 恐怖","av",1717361477),("みちのくあいり 標準","av",1717361472),("morioki","av",497929760),
   ("ろてじん インタビュー風","av",1805828384),("猩々博士 雑談","av",5306848),("観測症","av",1275216064),
   ("まお おちつき","av",888753763),("TANAKA","av",1628969216)]
SET={"A":dict(speedScale=0.80,intonationScale=1.3,tempoDynamicsScale=1.3),"B":dict(speedScale=0.90,intonationScale=1.0,tempoDynamicsScale=1.0)}
def post(u,d=None): return urllib.request.urlopen(urllib.request.Request(u,data=d,method="POST",headers={"Content-Type":"application/json"})).read()
sess=ort.InferenceSession("/tmp/claude-0/mos/utmos.onnx")
def mos(p):
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-ar","16000","-ac","1","-f","f32le","-"],capture_output=True,check=True).stdout
    x=np.frombuffer(raw,dtype=np.float32)[None,:]
    return float(sess.run(None,{"wave":x})[0][0])
res=[]
for v in V:
    name,eng,sid=v[:3]
    sets=[("-",v[3])] if eng=="vv" else list(SET.items())
    for sn,ov in sets:
        base="http://127.0.0.1:50021" if eng=="vv" else "http://127.0.0.1:10101"
        out=f"/tmp/claude-0/mos/w/{sid}_{sn}.wav"
        if eng=="vv":
            parts=[]
            for j,t in enumerate(TXT):
                q=json.loads(post(f"{base}/audio_query?text={urllib.parse.quote(t)}&speaker={sid}")); q.update(ov); q["postPhonemeLength"]=0.35
                p=f"/tmp/claude-0/mos/w/{sid}_{j}.wav"; open(p,"wb").write(post(f"{base}/synthesis?speaker={sid}",json.dumps(q).encode())); parts.append(p)
            l=out+".txt"; open(l,"w").write("".join(f"file '{p}'\n" for p in parts))
            subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",l,out],check=True)
        else:
            q=json.loads(post(f"{base}/audio_query?text={urllib.parse.quote(''.join(TXT))}&speaker={sid}")); q.update(ov)
            open(out,"wb").write(post(f"{base}/synthesis?speaker={sid}",json.dumps(q).encode()))
        s=mos(out); res.append((s,name,sn,out)); print(f"{s:.3f}\t{name}\t{sn}",flush=True)
res.sort(reverse=True)
json.dump(res,open("/tmp/claude-0/mos/res.json","w"),ensure_ascii=False)
print("----"); [print(f"{s:.3f}\t{n}\t{sn}") for s,n,sn,_ in res]
