"""Render checked-in HTML with Chromium, verify geometry, and attach PDF metadata.
Install playwright and pymupdf; set CHROME_BIN or run playwright install chromium.
"""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import fitz
from playwright.sync_api import sync_playwright

BASE=Path(__file__).resolve().parent
def render(src,dst,browser):
    page=browser.new_page()
    try:
        page.goto(src.as_uri())
        page.emulate_media(media='print')
        page.evaluate('document.fonts.ready')
        issues=page.evaluate("""() => [...document.querySelectorAll('.page')].flatMap((p,i)=>{
          let f=p.querySelector('footer').getBoundingClientRect(),box=p.getBoundingClientRect();
          let nodes=[...p.querySelectorAll('main, main *, h1, h2')].filter(e=>e instanceof HTMLElement);
          return nodes.flatMap(e=>{let r=e.getBoundingClientRect();
            return r.bottom>f.top-5 || r.right>box.right-12 || r.left<box.left+10 ||
               (e.clientWidth && e.scrollWidth>e.clientWidth+2) ? [[i+1,e.tagName,e.innerText.slice(0,24), Math.round(r.bottom-f.top)]] : []})
        })""")
        if issues: raise ValueError(f'{src.name} layout: {issues[:8]}')
        meta=page.evaluate("""() => [document.title,...['description','keywords'].map(n=>document.querySelector('meta[name='+n+']').content)]""")
        data=page.pdf(print_background=True,prefer_css_page_size=True,display_header_footer=False)
        with fitz.open(stream=data,filetype='pdf') as doc:
            assert len(doc)==page.locator('.page').count()
            doc.set_metadata(dict(title=meta[0],author='Eric Kang, BeatAPI',subject=meta[1],
                                  keywords=meta[2],creator='BeatAPI Research',producer='Chromium / PyMuPDF'))
            dst.parent.mkdir(exist_ok=True,parents=True)
            with TemporaryDirectory(dir=dst.parent) as td:
                f=Path(td)/dst.name
                doc.save(f,garbage=4,deflate=True)
                f.replace(dst)
            print(dst,len(doc),'pages')
    finally:page.close()

if __name__=='__main__':
    with sync_playwright() as pw:
        mac=Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
        binary=os.environ.get('CHROME_BIN') or (str(mac) if mac.exists() else None)
        browser=pw.chromium.launch(executable_path=binary,headless=True)
        try:
            render(BASE/'src/paper.html',BASE/'effective-cost-audit-multimodal-apis-2026.pdf',browser)
        finally:browser.close()
