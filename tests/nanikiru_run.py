# 何切るテスト集を、実際のアプリ（mahjong.html）で解かせて一致率を出す
import sys, json, re, time
from playwright.sync_api import sync_playwright
src=open('/home/claude/mahjong.html').read()
src=src.replace("const S = {","const S = window.__S = {",1).replace("  function runSim(key","  window.__render = () => render();\n  function runSim(key",1)
src=re.sub(r"done\(m, o\); renderTable\(\); \};","window.__st = [...m].map(([k,v])=>[k,{win:v.win,pts:v.pts,n:v.n}]); done(m, o); window.__adv = advVal; renderTable(); };",src,count=1)
assert 'window.__adv = advVal' in src
open('/tmp/nk.html','w').write(src)
NAMES=[f"{n}{s}" for s in "mps" for n in range(1,10)]+list("東南西北白發中")
def P(s):
    o=[]
    for m in re.finditer(r'([1-9]+)([mps])|([東南西北白發中])',s):
        if m.group(3): o.append(27+"東南西北白發中".index(m.group(3)))
        else: o+= [int(d)-1+{'m':0,'p':9,'s':18}[m.group(2)] for d in m.group(1)]
    return o
import os
T=json.load(open(os.environ.get('NK','/home/claude/tests/nanikiru.json')))
only=sys.argv[1:]
ok=0; rows=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':595})
    pg.on("pageerror", lambda e: print("ERR", e))
    pg.goto('file:///tmp/nk.html'); pg.wait_for_timeout(600)
    for t in T:
        if only and t['id'] not in only: continue
        h=P(t['hand']); r=P(t['river']); ind=P(t.get('ind','')); assert len(h)==14,(t['id'],len(h))
        pg.evaluate("([h,r,jk,ind])=>{const S=window.__S;S.hand=h.slice(0,13);S.win=h[13];S.river=r.map(t=>({t}));S.doraInd=ind;S.bakaze=27;S.jikaze=jk;S.oya=jk===27;S.melds=[];S.groups=[];window.__st=null;window.__adv=null;window.__render();}",[h,r,t['jikaze'],ind])
        t0=time.time()
        for _ in range(600):
            if pg.evaluate("!!window.__adv"): break
            pg.wait_for_timeout(50)
        adv=pg.evaluate("window.__adv && window.__adv.items.map(x=>[x.tile,x.plans])") or []
        rec=[NAMES[x[0]] for x in adv if 'おすすめ' in x[1]]
        hi=[NAMES[x[0]] for x in adv if '高打点' in x[1]]
        good=bool(rec) and rec[0] in t['ok']; ok+=good
        if len(only)==1: print(pg.evaluate("window.__st.map(([k,v])=>[k,Math.round(v.pts/v.n),(v.win/v.n).toFixed(2),Math.round(v.pts/Math.max(1,v.win))])"))
        rows.append((t['id'],rec[:1],hi[:1],t['ok'],good,round(time.time()-t0,1)))
        print(('○' if good else '×'),t['id'],'おすすめ',rec[:1],'高打点',hi[:1],'正解',t['ok'],f'{time.time()-t0:.1f}秒',flush=True)
    b.close()
print(f'一致 {ok}/{len(rows)}')
