import sys
from playwright.sync_api import sync_playwright

url = sys.argv[1]
out = sys.argv[2]
w = int(sys.argv[3]) if len(sys.argv) > 3 else 430
h = int(sys.argv[4]) if len(sys.argv) > 4 else 932

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
    pg.goto(url, wait_until="networkidle")
    pg.wait_for_timeout(1200)
    m = pg.evaluate("({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, sh: document.documentElement.scrollHeight})")
    print(m)
    if m["sw"] > m["cw"]:
        # find widest elements
        bad = pg.evaluate("""() => {
          const out=[];
          const cw=document.documentElement.clientWidth;
          document.querySelectorAll('*').forEach(el=>{
            const r=el.getBoundingClientRect();
            if(r.right>cw+1||r.width>cw+1) out.push([el.tagName+'.'+(el.className||''), Math.round(r.left), Math.round(r.right), Math.round(r.width)]);
          });
          return out.slice(0,25);
        }""")
        for x in bad: print(x)
    pg.screenshot(path=out, full_page=True)
    b.close()
