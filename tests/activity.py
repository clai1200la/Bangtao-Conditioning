"""Run against a disposable local site using the same setup as smoke.py."""
from playwright.sync_api import sync_playwright
import os, shutil

base = os.environ.get('BANGTAO_TEST_URL','http://127.0.0.1:8000/').rstrip('/')+'/'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium'))
    ctx=browser.new_context(viewport={'width':360,'height':800},permissions=['clipboard-read','clipboard-write'])
    sender=ctx.new_page()
    sender.set_default_timeout(5000)
    sender.clock.install()
    errors=[]
    sender.on('pageerror',lambda e:errors.append(str(e)))
    for program,path in [('dad','dad/'),('lina','lina/'),('main','')]:
        sender.goto(base+path)
        sender.reload()
        if program=='main':
            sender.locator('[data-tab=progress]').click()
        sender.get_by_text('Page activity',exact=True).click()
        assert sender.inner_text('#week')=='1'
        assert sender.evaluate('document.documentElement.scrollWidth<=innerWidth')
    sender.clock.fast_forward(31*60*1000)
    sender.goto(base+'dad/')
    sender.goto(base+'activity/?page=dad')
    assert sender.inner_text('#week')=='2'
    sender.click('#share')
    sender.wait_for_function("document.querySelector('#info').textContent.includes('copied')")
    link=sender.evaluate('navigator.clipboard.readText()')
    viewer=browser.new_page()
    viewer.goto(link)
    assert viewer.inner_text('#week')=='2'
    assert viewer.inner_text('#mode')=='Snapshot'
    assert viewer.evaluate('localStorage.length')==0
    viewer.click('#back')
    assert viewer.inner_text('#week')=='0'
    viewer.goto(base+'activity/?page=dad#invalid')
    assert 'invalid' in viewer.inner_text('#info')
    sender.click('#toggle')
    sender.on('dialog',lambda d:d.accept())
    sender.click('#clear')
    sender.goto(base+'dad/')
    sender.goto(base+'activity/')
    assert sender.inner_text('#week')=='0'
    sender.click('#toggle')
    sender.goto(base+'dad/')
    sender.goto(base+'activity/')
    assert sender.inner_text('#week')=='1'
    assert not errors,errors
    browser.close()
    print('Activity passed')
