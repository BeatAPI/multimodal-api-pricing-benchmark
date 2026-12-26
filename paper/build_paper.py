"""Render checked-in HTML with Chromium, verify geometry, and attach PDF metadata.
Install playwright and pymupdf; set CHROME_BIN or run playwright install chromium.
Set ZENODO_VERSION_DOI (env var or constant below) to stamp a reserved v2.0 Zenodo DOI in one rebuild.
"""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import fitz
from playwright.sync_api import sync_playwright

BASE = Path(__file__).resolve().parent
ZENODO_CONCEPT_DOI = '10.5281/zenodo.24916392'
ZENODO_VERSION_DOI = os.environ.get('ZENODO_VERSION_DOI', '').strip()


def render(src, dst, browser):
    page = browser.new_page()
    try:
        page.goto(src.as_uri())
        if ZENODO_VERSION_DOI:
            page.evaluate(
                """(vdoi) => {
                  document.getElementById('footnote-version-doi').textContent = ' Version DOI ' + vdoi + '.';
                  const m = document.querySelector('meta[name="citation_doi"]');
                  if (m) m.content = vdoi;
                }""",
                ZENODO_VERSION_DOI,
            )
        page.emulate_media(media='print')
        page.evaluate('document.fonts.ready')
        # Chromium may emit unnamed Type 3 subsets for STIX OTF. Inspect the
        # actual glyph sources during layout, before the PDF loses font names.
        session = page.context.new_cdp_session(page)
        session.send('DOM.enable')
        session.send('CSS.enable')
        root = session.send('DOM.getDocument')['root']['nodeId']
        nodes = session.send('DOM.querySelectorAll', dict(nodeId=root, selector='.page *'))['nodeIds']
        fonts = {}
        for node in nodes:
            for face in session.send('CSS.getPlatformFontsForNode', dict(nodeId=node))['fonts']:
                name = face['familyName']
                fonts[name] = fonts.get(name, 0) + face['glyphCount']
        print('Rendered glyphs', fonts)
        assert set(fonts) == {'STIXGeneral'}, fonts
        issues = page.evaluate("""() => [...document.querySelectorAll('.page')].flatMap((p,i)=>{
          let f=p.querySelector('footer').getBoundingClientRect(),box=p.getBoundingClientRect();
          let nodes=[...p.querySelectorAll('main, main *, h1, h2')].filter(e=>e instanceof HTMLElement);
          return nodes.flatMap(e=>{let r=e.getBoundingClientRect();
            return r.bottom>f.top-5 || r.right>box.right-12 || r.left<box.left+10 ||
               (e.clientWidth && e.scrollWidth>e.clientWidth+2) ? [[i+1,e.tagName,e.innerText.slice(0,24), Math.round(r.bottom-f.top)]] : []})
        })""")
        if issues:
            raise ValueError(f'{src.name} layout: {issues[:8]}')
        meta = page.evaluate("""() => [document.title,...['description','keywords'].map(n=>document.querySelector('meta[name='+n+']').content)]""")
        subject = meta[1] + (f' Version DOI: {ZENODO_VERSION_DOI}' if ZENODO_VERSION_DOI else '')
        data = page.pdf(print_background=True, prefer_css_page_size=True, display_header_footer=False)
        with fitz.open(stream=data, filetype='pdf') as doc:
            assert len(doc) == page.locator('.page').count()
            links = {link.get('uri','').rstrip('/') for sheet in doc for link in sheet.get_links()}
            assert links == {'https://beatapi.io', 'https://beatapi.io/docs'}, links

            doc.set_metadata(dict(
                title=meta[0],
                author='Eric Kang · BeatAPI',
                subject=subject,
                keywords=meta[2],
                creator='BeatAPI Research',
                producer='Chromium / PyMuPDF',
            ))
            dst.parent.mkdir(exist_ok=True, parents=True)
            with TemporaryDirectory(dir=dst.parent) as td:
                f = Path(td) / dst.name
                doc.save(f, garbage=4, deflate=True)
                f.replace(dst)
            print(dst, len(doc), 'pages', f'(version_doi={ZENODO_VERSION_DOI or "concept-only"})')
    finally:
        page.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        mac = Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
        binary = os.environ.get('CHROME_BIN') or (str(mac) if mac.exists() else None)
        browser = pw.chromium.launch(executable_path=binary, headless=True)
        try:
            render(BASE / 'src/paper.html', BASE / 'effective-cost-audit-multimodal-apis-2026.pdf', browser)
        finally:
            browser.close()
