from playwright.sync_api import sync_playwright
from PIL import Image
import math
def star(n=24,r1=50,r2=44):
    pts=[]
    for i in range(n*2):
        r=r1 if i%2==0 else r2;a=math.pi*i/n
        pts.append(f'{50+r*math.cos(a):.2f}% {50+r*math.sin(a):.2f}%')
    return 'polygon('+','.join(pts)+')'
CSS='''
*{margin:0;padding:0;box-sizing:border-box}
body{width:1280px;height:720px;overflow:hidden;font-family:Poppins,Mukta,"Noto Color Emoji",sans-serif;position:relative;background:#fff3df}
.ph{position:absolute;right:0;top:0;width:640px;height:720px}
.ph img{width:100%;height:100%;object-fit:cover;object-position:PHPOS}
.fade{position:absolute;left:0;top:0;width:900px;height:720px;background:linear-gradient(90deg,#fff6e6 0%,#fff6e6 62%,rgba(255,246,230,.85) 72%,rgba(255,246,230,0) 100%)}
.glow{position:absolute;left:-120px;top:-160px;width:620px;height:620px;border-radius:50%;background:radial-gradient(circle,rgba(255,168,64,.35),rgba(255,168,64,0) 70%)}
.topbar{position:absolute;left:0;right:0;top:0;height:12px;background:linear-gradient(90deg,#FF760A,#e11d48,#1d4ed8)}
.left{position:absolute;left:46px;top:40px;width:780px}
.pill{display:inline-flex;align-items:center;gap:10px;background:#022E54;color:#fff;font-weight:700;font-size:24px;padding:8px 24px 8px 10px;border-radius:40px;box-shadow:0 5px 0 #FF760A}
.pill i{font-style:normal;background:#FF760A;border-radius:50%;width:38px;height:38px;display:flex;align-items:center;justify-content:center;font-size:21px}
h1{margin-top:20px;font-weight:800;line-height:1.02;letter-spacing:-1.5px}
h1 .a{display:block;font-size:76px;color:#022E54;text-shadow:3px 3px 0 #fff}
h1 .b{display:block;font-size:86px;color:#e8590c;text-shadow:3px 3px 0 #fff,6px 6px 0 rgba(2,46,84,.18)}
.rib{position:relative;display:inline-block;margin-top:18px;padding:12px 46px 12px 30px;font-weight:800;font-size:36px;color:#fff;background:linear-gradient(180deg,#e11d48,#be123c);clip-path:polygon(0 0,100% 0,94% 50%,100% 100%,0 100%);text-shadow:2px 2px 0 rgba(0,0,0,.25)}
.rib2{display:block;width:fit-content;margin-top:12px;padding:9px 40px 9px 26px;font-weight:800;font-size:29px;color:#022E54;background:linear-gradient(180deg,#fde047,#facc15);clip-path:polygon(0 0,100% 0,95% 50%,100% 100%,0 100%)}
.chips{display:flex;gap:14px;margin-top:24px}
.chip{display:flex;align-items:center;gap:10px;background:#fff;border-radius:16px;padding:10px 18px 10px 10px;border:3px solid var(--c);box-shadow:0 8px 18px rgba(2,46,84,.18)}
.chip .ic{width:54px;height:54px;border-radius:12px;background:var(--c);display:flex;align-items:center;justify-content:center;font-size:30px}
.chip b{display:block;font-size:17px;font-weight:600;color:#475569;line-height:1.25;white-space:nowrap}
.chip strong{display:block;font-size:26px;font-weight:800;color:#022E54;line-height:1.25;white-space:nowrap}
.seal{position:absolute;right:40px;top:40px;width:200px;height:200px;background:#FF760A;clip-path:STAR;display:flex;align-items:center;justify-content:center}
.seal div{width:168px;height:168px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#ef4444,#b91c1c);border:4px dashed #fde68a;color:#fff;text-align:center;display:flex;flex-direction:column;justify-content:center}
.seal i{font-style:normal;font-size:19px;font-weight:700}
.seal strong{font-size:40px;line-height:1.02;font-weight:800}
.seal em{font-style:normal;font-size:20px;font-weight:700;color:#fde68a}
.band{position:absolute;left:0;right:0;bottom:0;height:88px;background:linear-gradient(90deg,#022E54 0%,#0b4a85 60%,#022E54 100%);display:flex;align-items:center;padding-left:46px;color:#fff;font-size:27px;font-weight:700;border-top:5px solid #FF760A}
.band .k{color:#FF9a3c;margin:0 14px}
.logo{position:absolute;right:26px;bottom:10px;background:#fff;border-radius:14px;padding:6px 12px;height:80px;display:flex;align-items:center;gap:10px;box-shadow:0 0 0 4px #FF760A}
.logo img.l{height:60px}.logo img.q{height:66px}
'''
COL=['#e11d48','#1d4ed8','#059669','#7c3aed']
def render(c,out):
    css=CSS.replace('STAR',star()).replace('PHPOS',c.get('pos','center'))
    chips=''.join(f'<div class="chip" style="--c:{COL[i%4]}"><div class="ic">{ic}</div><div><b>{a}</b><strong>{b}</strong></div></div>' for i,(ic,a,b) in enumerate(c['chips']))
    seal=f'<div class="seal"><div><i>{c["seal"][0]}</i><strong>{c["seal"][1]}</strong><em>{c["seal"][2]}</em></div></div>' if c.get('seal') else ''
    rib2=f'<div class="rib2">{c["rib2"]}</div>' if c.get('rib2') else ''
    band=' <span class="k">●</span> '.join(c['band'])
    h=f'''<html><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="ph"><img src="{c['photo']}"></div><div class="fade"></div><div class="glow"></div><div class="topbar"></div>{seal}
<div class="left"><div class="pill"><i>{c.get('icon','🏛️')}</i>{c['pill']}</div><h1><span class="a">{c['t1']}</span><span class="b">{c['t2']}</span></h1><div class="rib">{c['rib']}</div>{rib2}<div class="chips">{chips}</div></div>
<div class="band">{band}</div><div class="logo"><img class="l" src="logo.webp"><img class="q" src="qr.png"></div></body></html>'''
    for k,v in c.get('size',{}).items(): h=h.replace(k,v)
    open('/home/claude/fi2/tmp.html','w').write(h)
    with sync_playwright() as p:
        b=p.chromium.launch();pg=b.new_page(viewport={'width':1280,'height':720})
        pg.goto('file:///home/claude/fi2/tmp.html');pg.wait_for_timeout(900);pg.screenshot(path='/tmp/fi2.png');b.close()
    Image.open('/tmp/fi2.png').convert('RGB').save(out,'WEBP',quality=88)
