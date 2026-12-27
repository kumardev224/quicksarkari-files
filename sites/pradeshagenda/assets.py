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
if __name__=='__main__':
    I=R/'static/img'; ic=lambda n,out:(f'<div style="width:{n}px;height:{n}px;background:#c4161c;color:#fff;display:grid;place-items:center;font-size:{n*.62}px;line-height:1"><span style="padding-top:.16em">प्र</span></div>',n,n,out,False)
    shot([(f'<div class=lg style="font-size:84px;width:600px;height:120px;justify-content:center;background:#fff">{LG}</div>',600,120,I/'logo.png',False),ic(192,I/'icon-192.png'),ic(180,I/'icon-180.png'),
      (f'<div style="width:1280px;height:720px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:44px;background:#fff;border-bottom:26px solid #c4161c"><div class=lg style="font-size:150px">{LG}</div><div style="font-size:46px;font-weight:600">हरियाणा और देश की खबरें, स्रोत के साथ</div></div>',1280,720,I/'share.png',False)])
    Image.open(I/'icon-192.png').save(R/'static/favicon.ico',sizes=[(16,16),(32,32),(48,48)])
