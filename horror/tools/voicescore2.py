import json,urllib.request,urllib.parse,subprocess
import numpy as np, onnxruntime as ort
op=urllib.request.build_opener(urllib.request.ProxyHandler({})); urllib.request.install_opener(op)
TXT="三年くらい前の話です。当時、私は町の郷土資料館で、収蔵庫の整理をする仕事をしていました。正直、あまり好きな仕事じゃなかったです。その日、一番下の箱から、黒い表紙のノートが出てきたんです。表紙には、鉛筆で小さく、言うな、とだけ書いてありました。……なんで、こんなものがここにあるんだろうって。その夜、家に帰ってズボンを脱いだら、膝のところに、白い布が縫い付けてあったんです。"
V=[("立神ケイ",87094656),("阿井田 茂 Calm",1310138977),("TANAKA",1628969216),("fumifumi",606865152),("morioki",497929760),("まい",1431611904),("猩々博士",5306848),
("花音",1325133120),("にせ",1937616896),("るな",345585728),("中2",604166016),("桜音",376644064),("Lux",2031733024),("ほのか",808373280),("かりん",2110072448),
("澤原 玄二郎",2029042368),("MarkN",258599616),("kokuren",417974880),("宗周定昌",1143949696)]
SET={"A":dict(speedScale=0.85,intonationScale=1.3,tempoDynamicsScale=1.3),"E":dict(speedScale=0.85,intonationScale=1.8,tempoDynamicsScale=1.5)}
def post(u,d=None): return urllib.request.urlopen(urllib.request.Request(u,data=d,method="POST",headers={"Content-Type":"application/json"})).read()
sess=ort.InferenceSession("/tmp/claude-0/mos/utmos.onnx")
def load(p):
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-ar","16000","-ac","1","-f","f32le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(raw,dtype=np.float32)
def f0var(x,sr=16000):
    n=640;h=160;f=[]
    for i in range(0,len(x)-n,h):
        fr=x[i:i+n]
        if np.sqrt(np.mean(fr**2))<0.02: continue
        fr=fr-fr.mean(); ac=np.correlate(fr,fr,'full')[n-1:]
        lo,hi=sr//400,sr//60; k=lo+np.argmax(ac[lo:hi])
        if ac[k]/ac[0]>0.5: f.append(sr/k)
    f=np.array(f); st=12*np.log2(f/np.median(f))
    return float(np.std(st[np.abs(st)<12]))
res=[]
for name,sid in V:
    for sn,ov in SET.items():
        out=f"/tmp/claude-0/mos/w2/{sid}_{sn}.wav"
        q=json.loads(post(f"http://127.0.0.1:10101/audio_query?text={urllib.parse.quote(TXT)}&speaker={sid}")); q.update(ov)
        open(out,"wb").write(post(f"http://127.0.0.1:10101/synthesis?speaker={sid}",json.dumps(q).encode()))
        x=load(out); m=float(sess.run(None,{"wave":x[None,:]})[0][0]); v=f0var(x)
        res.append(dict(mos=m,var=v,name=name,set=sn,path=out)); print(f"{m:.2f}\t{v:.2f}\t{name}\t{sn}",flush=True)
json.dump(res,open("/tmp/claude-0/mos/res2.json","w"),ensure_ascii=False)
