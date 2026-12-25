from playwright.sync_api import sync_playwright
import sys
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':800})
    pg.route('https://**/*', lambda r: r.abort())  # the demo must work with no server at all
    pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:8099/index.html'); pg.wait_for_timeout(500)
    pg.click('#demoBtn'); pg.wait_for_selector('#demoBar:not([hidden])'); pg.wait_for_timeout(1200)
    txt=pg.inner_text('#insightsPanel'); assert 'Learners' in txt and '34' in txt, txt[:200]
    assert 'Early warning' in txt, 'early warning tile missing'
    pg.click('[data-stfilter="early_warning"]'); pg.wait_for_timeout(300)
    assert 'if the trend continues' in pg.inner_text('#rosterCard') or pg.locator('#rosterCard details').count()>0
    assert pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), 'overflow'
    pg.screenshot(path='/tmp/shots/demo_insights.png')
    pg.click('#wsTabs [data-ws="interventions"]'); pg.wait_for_timeout(600)
    assert len(pg.inner_text('#ivPanel'))>50
    pg.click('#demoExit'); pg.wait_for_timeout(300)
    assert pg.is_visible('#demoBtn')
    pg.click('[data-legal-open="privacy"]'); pg.wait_for_selector('#legalModal.open')
    assert 'POPIA' in pg.inner_text('#legalBody')
    for t in ['terms','security','data']:
        pg.click(f'#legalTabs [data-legal="{t}"]')
    pg.screenshot(path='/tmp/shots/legal.png')
    # regressions from the UI review: no shortcuts icon, logo links home, translations, dark-mode demo bar
    pg.goto('http://127.0.0.1:8099/index.html'); pg.wait_for_timeout(300)
    assert pg.locator('#keysBtn').count()==0, 'shortcuts button still present'
    assert pg.get_attribute('#logoLink','href')=='#home'
    pg.select_option('#langSel','af'); pg.wait_for_timeout(200)
    assert 'lewendige' in pg.inner_text('#demoBtn').lower(), pg.inner_text('#demoBtn')
    pg.select_option('#langSel','zu'); pg.wait_for_timeout(200)
    assert pg.inner_text('#demoBtn')!='See a live demo'
    pg.select_option('#langSel','tn'); pg.wait_for_timeout(200)
    assert pg.inner_text('#demoBtn')!='See a live demo'
    pg.select_option('#langSel','en')
    # server-written text is translated in the demo
    for lg,word,absent in [('af','leerders','Action plan'),('zu','abafundi','Action plan'),('tn','baithuti','Action plan')]:
        pg.goto('http://127.0.0.1:8099/index.html'); pg.select_option('#langSel',lg); pg.click('#demoBtn'); pg.wait_for_selector('#demoBar:not([hidden])'); pg.wait_for_timeout(900)
        t=pg.inner_text('#insightsPanel'); assert word in t and absent not in t and 'Learner status' not in t, (lg, t[:300])
    pg.goto('http://127.0.0.1:8099/index.html'); pg.select_option('#langSel','en')
    pg.emulate_media(color_scheme='dark'); pg.reload(); pg.wait_for_timeout(300)
    pg.click('#demoBtn'); pg.wait_for_selector('#demoBar:not([hidden])'); pg.wait_for_timeout(800)
    c=pg.evaluate("(()=>{const b=document.querySelector('#demoReg');const s=getComputedStyle(b);return [s.color,s.backgroundColor]})()")
    assert c[0]!=c[1] and c[1]!='rgb(255, 255, 255)', c
    pg.click('#logoLink'); pg.wait_for_timeout(300)
    assert pg.is_visible('#demoBtn'), 'logo did not leave demo / return home'
    b.close()
bad=[e for e in errs if 'favicon' not in e and 'ERR_' not in e]
print('console errors:',bad); sys.exit(1 if bad else 0)
