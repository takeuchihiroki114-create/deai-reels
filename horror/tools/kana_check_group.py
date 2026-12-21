# まとめ読み（数文を一度に読ませる）で、1文ずつのときと読みが変わる所を出す（例：「人柱。橋とか」の橋をキョウと読む）。使い方: NO_PROXY=127.0.0.1,localhost python3 tools/kana_check_group.py scripts/<作品>.md
import sys,json,urllib.request,urllib.parse
sys.path.insert(0,"tools")
from pathlib import Path
import build as B
def kana(t,sid,url):
    q=urllib.request.Request(f"{url}/audio_query?"+urllib.parse.urlencode({"text":t,"speaker":sid}),method="POST")
    d=json.load(urllib.request.urlopen(q))
    return "".join(m["text"] for ap in d["accent_phrases"] for m in ap["moras"])
ev=B.parse(Path(sys.argv[1]))
for first,idx in B.plan_groups(ev).items():
    sp=ev[first][1]; mods=ev[first][3]; sid=B.SPEAKERS[sp][0]; url=B.engine_url(sp)
    texts=[B.say_text(ev[j][2],mods) for j in idx]
    g=kana("".join(texts),sid,url)
    sep="".join(kana(t,sid,url) for t in texts)
    if g.replace(",","").replace(".","")!=sep.replace(",","").replace(".",""):
        # show differing region
        a=g.replace(",","").replace(".",""); b=sep.replace(",","").replace(".","")
        import difflib
        for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b).get_opcodes():
            if op!="equal": print(sp, "|", "".join(texts)[:40], "| group:",a[max(0,i1-6):i2+6]," single:",b[max(0,j1-6):j2+6])
