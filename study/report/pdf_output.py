"""Print only the local, self-contained report, with all network requests blocked."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--disable-dev-shm-usage','--disable-background-networking'])
    tab=b.new_page(offline=True)
    tab.set_content(Path('../paper-evidence.html').read_text(),wait_until='load')
    tab.evaluate("document.fonts.ready")
    tab.emulate_media(media='print')
    print('page clearance',tab.evaluate("Array.from(document.querySelectorAll('article'),a=>Math.floor(a.querySelector('footer').getBoundingClientRect().top-a.querySelector('main').getBoundingClientRect().bottom))"))
    tab.pdf(path='../paper-evidence.pdf',prefer_css_page_size=True,print_background=True,display_header_footer=False)
    b.close()
