"""Developer UI tests. No BLE or hardware operations. Build the Windows app first."""
from pathlib import Path
import csv
import io
import json
import sys
from playwright.sync_api import sync_playwright,expect

base=Path(__file__).resolve().parent
cached='544301030a0001020037270000ff000000007f37'
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge',headless=True)
    page=browser.new_page(viewport=dict(width=1170,height=740))
    page.set_default_timeout(4000)
    page.add_init_script("""
        window.requests=[]
        window.chrome.webview={
          postMessage(text){requests.push(text)},
          addEventListener(name,fn){window.receive=text=>fn({data:text})}
        }
    """)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    def load(ready):
        page.goto((base/'build/page.html').as_uri())
        page.evaluate("ready=>receive('ready '+ready)",ready)

    def switch(code):
        page.locator('#language').select_option(code)
        expect(page.locator('html')).to_have_attribute('lang',code)
        assert page.evaluate('requests.at(-1)')=='language '+code

    def export(ext):
        page.locator('#format').select_option(label=ext.upper())
        page.locator('#save').click()
        message=page.evaluate('requests.at(-1)')
        assert message.startswith('save '+ext+' ')
        page.evaluate("receive('saved ok')")
        return message.split(' ',2)[2]

    load('demo en')
    assert page.evaluate("Object.values(messages).every(m=>m.length===2&&m.every(s=>s.trim()))")
    for lang in ['en','de']:
        de=lang=='de'
        if de:
            switch('de')
        expect(page.locator('#language')).to_have_value(lang)
        expect(page.locator('#status')).to_have_text('Demo · Beispieldaten' if de else 'Demo · Sample data')
        expect(page.locator('#count')).to_have_text('5')
        expect(page.locator('#component')).to_have_text('Widerstand' if de else 'Resistor')
        expect(page.locator('#mainValue')).to_have_text('1,0039kΩ' if de else '1.0039kΩ')
        expect(page.locator('#circuit')).to_be_visible()
        expect(page.locator('#nominal')).to_contain_text('+0,39 %' if de else '+0.39 %')
        if '--screenshot' in sys.argv:
            file='windows-app-de.png' if de else 'windows-app.png'
            page.screenshot(path=base.parent/'docs/images'/file)
        for w,h in [(1170,740),(1024,600),(820,600),(680,600),(560,480)]:
            page.set_viewport_size(dict(width=w,height=h))
            assert page.evaluate('document.body.scrollWidth <= innerWidth+1')
            expect(page.locator('#language')).to_be_in_viewport()
        page.set_viewport_size(dict(width=1170,height=740))
        page.get_by_role('button',name='Hilfe und Lizenzen' if de else 'Help and licenses').click()
        expect(page.locator('#help')).to_contain_text('Dezimalkomma' if de else 'decimal point')
        page.locator('#dismiss').click()
    page.locator('#list button').nth(1).click()
    expect(page.locator('#component')).to_have_text('Kondensator')
    page.get_by_role('button',name='nF',exact=True).click()
    expect(page.locator('#mainValue')).to_have_text('9840nF')
    expect(page.locator('#extra')).to_contain_text('0,21 Ω')
    page.locator('#note').fill('Test µF')
    switch('en')
    expect(page.locator('#component')).to_have_text('Capacitor')
    expect(page.locator('#mainValue')).to_have_text('9840nF')
    expect(page.locator('#extra')).to_contain_text('0.21 Ω')
    expect(page.locator('#follow')).to_have_text('Show latest')
    expect(page.locator('#note')).to_have_value('Test µF')
    page.locator('#list button').last.click()
    expect(page.locator('#pins')).to_contain_text('Collector')
    switch('de')
    expect(page.locator('#pins')).to_contain_text('Kollektor')
    page.locator('#toggle').click()
    assert page.evaluate('requests.at(-1)')=='start'
    page.evaluate("receive('state live')")
    page.evaluate("p=>receive('read '+p)",cached)
    page.evaluate("p=>receive('read '+p)",cached)
    expect(page.locator('#count')).to_have_text('1')
    expect(page.locator('#source')).to_contain_text('C3-Speicher')
    page.evaluate("p=>receive('notify '+p)",cached)
    expect(page.locator('#count')).to_have_text('2')
    page.locator('#note').fill('=1+1')
    previous=None
    for de in [True,False]:
        if not de:
            switch('en')
            expect(page.locator('#msg')).to_have_text('2 readings saved.')
        expect(page.locator('#status')).to_have_text('Verbunden' if de else 'Connected')
        assert page.evaluate("requests.filter(x=>['start','stop'].includes(x))")==['stop','start']
        records=json.loads(export('json'))['timeline']
        assert len(records)==2 and records[0]['hex']==cached
        assert records[0]['result']['name']==('Widerstand' if de else 'Resistor')
        if previous:
            for a,b in zip(previous,records):
                for key in ['hex','source','received','clock']:
                    assert a[key]==b[key]
                assert a['result']['values']==b['result']['values']
        previous=records
        data=export('csv')
        assert data.startswith('\ufeff')
        lines=list(csv.reader(io.StringIO(data[1:]),delimiter=';' if de else ','))
        assert len(lines)==3 and all(len(line)==13 for line in lines)
        assert lines[0][0]==('Empfangen' if de else 'Received')
        assert lines[1][1]==('C3-Speicher' if de else 'C3 memory')
        assert lines[1][6]==('1003,9' if de else '1003.9') and lines[1][-1]=="'=1+1"
    page.evaluate("p=>receive('notify '+p)",cached[:-2]+'00')
    expect(page.locator('#component')).to_have_text('CRC error')
    switch('de')
    expect(page.locator('#component')).to_have_text('CRC-Fehler')
    page.once('dialog',lambda dialog:dialog.dismiss())
    page.evaluate("receive('close')")
    assert 'quit' not in page.evaluate('requests')
    load('live de')
    expect(page.locator('#status')).to_have_text('Suche läuft')
    expect(page.locator('#language')).to_have_value('de')
    assert page.evaluate('requests')==['ready','start']
    page.evaluate("receive('state unavailable')")
    switch('en')
    expect(page.locator('#status')).to_have_text('Check Bluetooth')
    page.evaluate("receive('language-error')")
    expect(page.locator('#preferenceError')).to_be_visible()
    switch('de')
    expect(page.locator('#preferenceError')).to_be_hidden()
    load('demo')
    expect(page.locator('#language')).to_have_value('en')
    assert not errors,errors
    browser.close()
    print('UI tests passed in English and German.')
