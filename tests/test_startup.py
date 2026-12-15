import json, re, shutil, subprocess, unittest
from html.parser import HTMLParser
from app import render_index, WEB

class Markup(HTMLParser):
    def __init__(self, html):
        super().__init__(); self.ids={}; self.labels=[]; self.controls=[]; self.feed(html)
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if 'id' in a:self.ids[a['id']]=a
        if 'data-t' in a:self.labels.append(a)
        if tag in ('input','select','button'):self.controls.append(a)

class StartupTests(unittest.TestCase):
    def test_visible_text_without_javascript(self):
        for lang, title in [('de-DE','USB-Stick bereitlegen'),('en-US','Get a USB stick ready'),('ja-JP','Get a USB stick ready')]:
            h=render_index('test-token',lang)
            self.assertIn(title,h)
            self.assertNotRegex(h,r'data-t="[^"]+"[^>]*>\s*</')
            self.assertIn('role="alert"',h)
            self.assertIn('Deutsch</option>',h)
            self.assertTrue(all('disabled' in x for x in Markup(h).controls))
    def test_embedded_locales(self):
        h=render_index('test-token','de-DE')
        d=json.loads(re.search(r'id="locale-data">(.*?)</script>',h,re.S)[1]);self.assertEqual(d['default'],'de')
        for code in ('en','de'):
            self.assertEqual(d['dictionaries'][code],json.loads((WEB/'locales'/f'{code}.json').read_text(encoding='utf-8')))
    @unittest.skipUnless(shutil.which('node'),'Node.js optional for JavaScript smoke test')
    def test_js_initialization_and_language_switch_without_fetch(self):
        h=render_index('test-token','de-DE'); m=Markup(h)
        bundle=re.search(r'id="locale-data">(.*?)</script>',h,re.S)[1]
        payload={'ids':m.ids,'labels':m.labels,'bundle':bundle}
        harness=r'''
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const input=JSON.parse(fs.readFileSync(0,'utf8'));
function element(a={}){return {dataset:{t:a['data-t'],placeholder:a['data-placeholder']},hidden:'hidden' in a,disabled:'disabled' in a,textContent:'',value:'',classList:{toggle(){}},addEventListener(){},replaceChildren(){},removeAttribute(){}}}
const ids=Object.fromEntries(Object.entries(input.ids).map(([id,a])=>[id,element(a)]));
ids['locale-data'].textContent=input.bundle;
const labels=input.labels.map(element);const controls=Object.values(ids).filter(e=>e.disabled);
const document={getElementById:id=>ids[id]||null,querySelector:()=>({content:'test-token'}),querySelectorAll:q=>q==='[data-t]'?labels:q==='[data-startup-disabled]'?controls:[],documentElement:{}};
const context={document,console,localStorage:{getItem(){return null},setItem(){}},window:{addEventListener(){}},fetch(){throw new Error('Startup must not fetch locales')}};
vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),context);
setImmediate(async()=>{assert(ids.startupStatus.hidden);assert(!ids.chooseDb.disabled);assert(ids.saveDb.disabled);assert.equal(document.documentElement.lang,'de');assert(labels.some(e=>e.textContent==='USB-Stick bereitlegen'));ids.language.value='en';await ids.language.onchange();assert.equal(document.documentElement.lang,'en');assert(labels.some(e=>e.textContent==='Get a USB stick ready'));});
'''
        p=subprocess.run(['node','-e',harness,str(WEB/'app.js')],input=json.dumps(payload),text=True,capture_output=True,timeout=10)
        self.assertEqual(p.returncode,0,p.stderr)
