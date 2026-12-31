"""Run against a locally served build with pretty URLs and Playwright Chromium."""
import sys
from urllib.parse import urlsplit
from xml.etree import ElementTree

from playwright.sync_api import sync_playwright

base = sys.argv[1].rstrip('/')
if urlsplit(base).hostname not in ('127.0.0.1', 'localhost'):
    raise SystemExit('Use a local preview URL')

# These headers use solid or nearly opaque colors. Measure after each state change.
contrast = r"""button => {
  const lum = color => {
    const [r,g,b] = color.match(/[\d.]+/g).slice(0,3).map(x => {
      x /= 255;
      return x <= .04045 ? x/12.92 : ((x+.055)/1.055)**2.4;
    });
    return .2126*r + .7152*g + .0722*b;
  };
  const fg = lum(getComputedStyle(button).color);
  const bg = lum(getComputedStyle(button.closest('nav')).backgroundColor);
  return (Math.max(fg,bg)+.05)/(Math.min(fg,bg)+.05);
}"""

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 390, 'height': 844}, service_workers='block')
    page.set_default_timeout(5000)
    page.route('**/*', lambda r: r.continue_() if r.request.method == 'GET'
               and r.request.url.startswith(base + '/') else r.abort())
    page.add_init_script("localStorage.setItem('ud_cookie_consent','declined')")
    xml = page.request.get(base + '/sitemap.xml', max_redirects=0).body()
    paths = {urlsplit(e.text).path for e in ElementTree.fromstring(xml).findall('.//{*}loc')}
    paths.update(['/review', '/qr', '/cheese-test'])
    failures = []
    for path in sorted(paths):
        try:
            assert page.goto(base + path).ok
            page.add_style_tag(content='* {transition:none!important}')
            toggle = page.locator('.nav-toggle')
            ratios = []
            for opened in (False, True, False):
                if ratios:
                    toggle.click()
                assert toggle.is_visible() and page.locator('.nav-left').is_visible() == opened
                ratios.append(round(toggle.evaluate(contrast), 2))
            print(path, ratios, flush=True)
            if min(ratios) < 4.5:
                failures.append(path)
        except Exception as error:
            print(path, type(error).__name__, flush=True)
            failures.append(path)
    browser.close()
    print('Checked', len(paths), 'Failed', failures)
    sys.exit(bool(failures))
