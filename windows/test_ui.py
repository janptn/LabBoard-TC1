"""Developer UI tests. No BLE or hardware operations. Build the Windows app first."""
from pathlib import Path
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
    page.goto((base/'build/page.html').as_uri())
    page.evaluate("receive('ready demo')")
    expect(page.locator('#status')).to_contain_text('Demo')
    expect(page.locator('#count')).to_have_text('5')
    expect(page.locator('#mainValue')).to_have_text('1,0039kΩ')
    expect(page.locator('#circuit')).to_be_visible()
    if '--screenshot' in sys.argv:
        page.screenshot(path=base.parent/'docs/images/windows-app.png')
    for w,h in [(1170,740),(1024,600),(820,600),(680,600)]:
        page.set_viewport_size(dict(width=w,height=h))
        assert page.evaluate('document.body.scrollWidth <= innerWidth+1')
    page.set_viewport_size(dict(width=1170,height=740))
    page.locator('#list button').nth(1).click()
    expect(page.locator('#component')).to_have_text('Kondensator')
    page.get_by_role('button',name='nF',exact=True).click()
    expect(page.locator('#mainValue')).to_have_text('9840nF')
    expect(page.locator('#extra')).to_contain_text('0,21 Ω')
    page.locator('#toggle').click()
    assert page.evaluate('requests.at(-1)')=='start'
    page.evaluate("receive('state live')")
    page.evaluate("receive('read '+arguments[0])".replace('arguments[0]',repr(cached)))
    page.evaluate("p=>receive('read '+p)",cached)
    expect(page.locator('#count')).to_have_text('1')
    expect(page.locator('#source')).to_contain_text('C3-Speicher')
    page.evaluate("p=>receive('notify '+p)",cached)
    expect(page.locator('#count')).to_have_text('2')
    page.locator('#note').fill('=1+1')
    page.locator('#save').click()
    message=page.evaluate('requests.at(-1)')
    assert message.startswith('save json ') and len(json.loads(message[10:])['timeline'])==2
    page.evaluate("receive('saved ok')")
    page.locator('#format').select_option(label='CSV')
    page.locator('#save').click()
    message=page.evaluate('requests.at(-1)')
    assert message.startswith('save csv \ufeff') and "'=1+1" in message and '1003,9' in message
    page.evaluate("receive('saved ok')")
    page.evaluate("p=>receive('notify '+p)",cached[:-2]+'00')
    expect(page.locator('#component')).to_have_text('CRC-Fehler')
    page.once('dialog',lambda dialog:dialog.dismiss())
    page.evaluate("receive('close')")
    assert 'quit' not in page.evaluate('requests')
    assert not errors,errors
    browser.close()
    print('UI tests passed.')
