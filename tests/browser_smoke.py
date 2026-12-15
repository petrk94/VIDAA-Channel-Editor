"""Real browser smoke test for CI; requires playwright and Chromium."""
import subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

root=Path(__file__).resolve().parents[1]
p=subprocess.Popen([sys.executable,str(root/'app.py'),'--no-browser'],stdout=subprocess.PIPE,text=True)
try:
    print(p.stdout.readline().strip()); url=p.stdout.readline().strip()
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        page=browser.new_page(locale='de-DE'); errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url)
        expect(page.locator('#startupStatus')).to_be_hidden()
        expect(page.locator('[data-t="usbTitle"]')).to_have_text('USB-Stick bereitlegen')
        expect(page.locator('#chooseDb')).to_be_enabled()
        page.locator('#language').select_option('en')
        expect(page.locator('[data-t="usbTitle"]')).to_have_text('Get a USB stick ready')
        page.reload()
        expect(page.locator('#startupStatus')).to_be_hidden()
        expect(page.locator('[data-t="usbTitle"]')).to_have_text('Get a USB stick ready')
        assert not errors, errors
        browser.close()
finally:
    p.terminate(); p.wait(timeout=10)
