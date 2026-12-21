# 台本の各セリフを、エンジンがどう読むか（カナ）を出す。使い方: NO_PROXY=127.0.0.1 python3 tools/kana_check.py scripts/<作品>.md
import re,sys,json,urllib.request,urllib.parse
s=open(sys.argv[1]).read()
for l in s.splitlines():
    m=re.match(r"^([^\s\[#>-][^>]*?)(\{.*?\})?> (.*)$",l)
    if not m: continue
    t=re.sub(r"《(.+?)\|(.+?)》",r"\2",m.group(3))
    q=urllib.request.Request("http://127.0.0.1:10101/audio_query?"+urllib.parse.urlencode({"text":t,"speaker":1310138977}),method="POST")
    d=json.load(urllib.request.urlopen(q))
    k="".join(mo["text"] for ap in d["accent_phrases"] for mo in ap["moras"])
    print(m.group(3),"\t",k)
