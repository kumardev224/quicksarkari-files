"""Renders logo, icons, share image and story cards with Chrome. card(headline,label,out)"""
import html,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
R=Path(__file__).parent; F=(R/'static/fonts').as_uri()
CSS=''.join(f"@font-face{{font-family:M;font-weight:{w};src:url({F}/mukta-{s}-{w}.woff2);unicode-range:{u}}}" for w in (600,800) for s,u in (('devanagari','U+0900-097F,U+200C-200D'),('latin','U+0000-00FF,U+2000-206F')))+"*{box-sizing:border-box}body{margin:0;font:800 40px/1.25 M;color:#16181d}.lg{display:inline-flex;align-items:center;line-height:1}.lg b{background:#c4161c;color:#fff;padding:.23em .33em .1em;margin-left:.26em;border-radius:.1em}.lg span{padding-top:.13em}"
import glob,shutil
CHROME=next((c for c in [shutil.which('google-chrome'),shutil.which('chromium'),*glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'),*glob.glob(str(Path.home()/'.cache/ms-playwright/chromium-*/chrome-linux*/chrome'))] if c),None)   # none found: playwright install chromium

def shot(items):
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=CHROME,args=['--allow-file-access-from-files'])
        for body,w,h,out,tr in items:
            t=R/'_t.html'; t.write_text(f'<meta charset=utf-8><style>{CSS}</style><body>{body}','utf-8'); g=b.new_page(viewport={'width':w,'height':h}); g.goto(t.as_uri()); g.evaluate('document.fonts.ready'); g.wait_for_timeout(150)
            png=str(out).rsplit('.',1)[0]+'.png'; g.screenshot(path=png,omit_background=tr); g.close(); t.unlink()
            if str(out).endswith('.webp'): Image.open(png).convert('RGB').save(out,quality=84,method=6); Path(png).unlink()
        b.close()
LG='<span>प्रदेश</span><b>एजेंडा</b>'
def cardhtml(head,label):
    n=len(head); s=84 if n<38 else 72 if n<60 else 60
    return f'<div style="width:1280px;height:720px;background:#16181d;color:#fff;padding:64px 76px;display:flex;flex-direction:column;justify-content:space-between"><div style="font-size:36px;color:#ff8d90">{html.escape(label)}</div><div style="font-size:{s}px;line-height:1.32;text-wrap:balance">{html.escape(head)}</div><div class=lg style="font-size:44px;align-self:flex-start">{LG}</div></div>'
def card(head,label,out): shot([(cardhtml(head,label),1280,720,out,False)])
def photohtml(photo,head,label,pos='50% 50%',zoom=1,flip=False):
    """photo = stock name or path (1280x720). Short headline sits on a dark band at the bottom."""
    f=Path(photo) if '/' in str(photo) else R/'stock'/f'{photo}.webp'; s=62 if len(head)<42 else 52
    return f'<div style="width:1280px;height:720px;position:relative;overflow:hidden;background:#16181d;color:#fff"><img src="{f.resolve().as_uri()}" style="position:absolute;width:1280px;height:720px;object-fit:cover;object-position:{pos};transform:scale({zoom}{",1" if 0 else ""}){" scaleX(-1)" if flip else ""};transform-origin:{pos}"><div style="position:absolute;inset:auto 0 0 0;padding:150px 52px 40px;background:linear-gradient(transparent,rgba(16,18,24,.82) 45%,rgba(16,18,24,.95))"><div style="display:flex;justify-content:space-between;align-items:center;font-size:32px;line-height:1.2"><span style="background:#c4161c;padding:10px 16px 3px;border-radius:4px">{html.escape(label)}</span><span class=lg style="font-size:32px">{LG}</span></div><div style="font-size:{s}px;line-height:1.3;margin-top:16px;text-wrap:balance">{html.escape(head)}</div></div></div>'
def photocards(items): shot([(photohtml(*i[:3],**(i[4] if len(i)>4 else {})),1280,720,R/'media'/i[3],False) for i in items])   # items: (photo, headline, label, outfile.webp, {pos,zoom,flip})
THEME={'maroon':('#7a0c17','#b3121d'),'navy':('#0d1b4c','#1b3a8f'),'green':('#0b3d24','#14713f'),'purple':('#33104f','#6a1f93'),'teal':('#063b45','#0b6f7d'),'brown':('#3d1f08','#8a4a12')}
def posterhtml(photo,lines,strip,label,theme='maroon',pos='50% 50%',zoom=1,flip=False,split=54):
    """Main story design: coloured panel left, bright photo right. lines: 2-3 short lines, start a line with * for yellow. strip: one short fact."""
    f=Path(photo) if '/' in str(photo) else R/'stock'/f'{photo}.webp'; a,b=THEME[theme]; x=split*12.8
    L=''.join(f'<div style="color:{"#ffe11a" if l[0]=="*" else "#fff"};white-space:nowrap;width:max-content">{html.escape(l.lstrip("*"))}</div>' for l in lines)
    return f"""<div style="width:1280px;height:720px;position:relative;overflow:hidden;background:{a}">
<div style="position:absolute;right:0;top:0;width:{113-split}%;height:720px;overflow:hidden"><img src="{f.resolve().as_uri()}" style="width:100%;height:100%;object-fit:cover;object-position:{pos};transform:scale({zoom}){" scaleX(-1)" if flip else ""};transform-origin:{pos};filter:saturate(1.12) contrast(1.04)"></div>
<svg width=1280 height=720 style="position:absolute;inset:0"><defs><linearGradient id=g x1=0 y1=0 x2=1 y2=1><stop offset=0 stop-color="{b}"/><stop offset=1 stop-color="{a}"/></linearGradient><pattern id=d width=26 height=26 patternUnits=userSpaceOnUse><circle cx=3 cy=3 r=2 fill="#fff" opacity=.09 /></pattern></defs>
<polygon points="0,0 {x+92},0 {x-28},720 0,720" fill="#ffd400"/><polygon points="0,0 {x+74},0 {x-46},720 0,720" fill="url(#g)"/><polygon points="0,0 {x+74},0 {x-46},720 0,720" fill="url(#d)"/></svg>
<div style="position:absolute;left:46px;top:40px;background:#ffd400;color:#16181d;font-size:32px;line-height:1.1;padding:13px 20px 6px;border-radius:8px">{html.escape(label)}</div>
<div id=h data-w="{int(x-86)}" style="position:absolute;left:46px;top:118px;height:400px;display:flex;flex-direction:column;justify-content:center;font-size:112px;line-height:1.22;text-shadow:0 4px 0 rgba(0,0,0,.28)">{L}</div>
<div style="position:absolute;left:0;bottom:46px;background:#fff;color:{a};padding:20px 40px 12px 46px;border-radius:0 16px 16px 0;box-shadow:0 8px 24px rgba(0,0,0,.35)"><div id=s style="font-size:50px;line-height:1.2;white-space:nowrap">{html.escape(strip)}</div></div>
<div style="position:absolute;right:30px;top:32px;background:#fff;padding:10px 14px;border-radius:10px;box-shadow:0 4px 14px rgba(0,0,0,.3);color:#16181d"><span class=lg style="font-size:34px">{LG}</span></div>
<script>document.fonts.ready.then(()=>{{let h=document.getElementById('h'),z=112;const w=()=>Math.max(...[...h.children].map(c=>c.offsetWidth)),t=()=>[...h.children].reduce((a,c)=>a+c.offsetHeight,0);while(z>40&&(w()>+h.dataset.w||t()>400))h.style.fontSize=--z+'px';let s=document.getElementById('s'),y=50;while(y>28&&s.offsetWidth>860)s.style.fontSize=--y+'px'}})</script></div>"""
def posters(items):
    """items: (photo, [lines], strip, label, theme, 'slug.webp', {pos,zoom,flip,split}). Also saves slug-photo.webp, the clean photo Google Discover reads (field `photo:`)."""
    shot([(posterhtml(*i[:5],**(i[6] if len(i)>6 else {})),1280,720,R/'media'/i[5],False) for i in items])
    for i in items:
        f=Path(i[0]) if '/' in str(i[0]) else R/'stock'/f'{i[0]}.webp'; Image.open(f).convert('RGB').resize((1280,720)).save(R/'media'/(i[5][:-5]+'-photo.webp'),quality=82,method=6)
if __name__=='__main__':
    I=R/'static/img'; ic=lambda n,out:(f'<div style="width:{n}px;height:{n}px;background:#c4161c;color:#fff;display:grid;place-items:center;font-size:{n*.62}px;line-height:1"><span style="padding-top:.16em">प्र</span></div>',n,n,out,False)
    shot([(f'<div class=lg style="font-size:84px;width:600px;height:120px;justify-content:center;background:#fff">{LG}</div>',600,120,I/'logo.png',False),ic(192,I/'icon-192.png'),ic(180,I/'icon-180.png'),
      (f'<div style="width:1280px;height:720px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:44px;background:#fff;border-bottom:26px solid #c4161c"><div class=lg style="font-size:150px">{LG}</div><div style="font-size:46px;font-weight:600">हरियाणा और देश की ताज़ा खबरें</div></div>',1280,720,I/'share.png',False)])
    Image.open(I/'icon-192.png').save(R/'static/favicon.ico',sizes=[(16,16),(32,32),(48,48)])
