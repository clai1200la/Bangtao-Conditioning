"""Physical Therapy prescriptions, independent side tracking, and history safety."""
import json, os, shutil
from playwright.sync_api import sync_playwright, expect
URL=os.environ.get('BANGTAO_TEST_URL','http://127.0.0.1:8000/')
KEY='strength_conditioning_v1'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True, executable_path=shutil.which('chromium'))
    context=browser.new_context(viewport={'width':390,'height':844})
    page=context.new_page()
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
    page.on('dialog',lambda d:d.accept())
    assert page.goto(URL).status == 200
    # Save an existing strength record and seed untouched Bangtao records.
    page.locator('#notes').fill('Original strength history')
    page.locator('[data-action="finishWorkout"]').click()
    old=page.evaluate('(k)=>JSON.parse(localStorage.getItem(k)).sessions[0]',KEY)
    legacy=json.dumps({'days':[{'id':'old-legacy','notes':'Keep my legacy history'}]})
    page.evaluate('(v)=>localStorage.setItem("bangtao12",v)',legacy)
    page.get_by_role('button',name='Today',exact=True).click()
    page.locator('#workoutChoice').select_option('powerLegs')
    page.locator('#notes').fill('Original strength draft')
    page.locator('#programChoice').select_option('physicalTherapy')
    expect(page).to_have_title('Physical Therapy')
    expect(page.locator('#todayTitle')).to_have_text('Physical Therapy')
    expect(page.locator('#workoutSummary')).to_contain_text('6 exercises')
    assert page.locator('#workoutChoice option').count()==1
    assert page.locator('[data-block-card]').count()==6
    assert page.locator('#todayPlan input[data-prop="done"]').count()==33
    assert page.locator('#todayPlan [data-action="exerciseTimer"]').count()==21
    for block,count,value in [('pt-both',3,'45'),('pt-bent',6,'30'),('pt-straight',6,'30'),('pt-single-raise',6,'10'),('pt-inversion',6,'10'),('pt-eversion',6,'10')]:
        fields=page.locator(f'[data-block-card="{block}"] [data-prop="reps"]')
        assert fields.count()==count
        assert fields.evaluate_all('(xs)=>xs.every(x=>x.value==='+json.dumps(value)+')')
    expect(page.locator('[data-block-card="pt-both"]')).to_contain_text('45-second holds')
    expect(page.locator('#sessionStatus')).not_to_contain_text('previous plan')
    expect(page.locator('#todayPlan')).to_contain_text('4 times a week')
    for block in ('pt-inversion','pt-eversion'):
        expect(page.locator(f'[data-block-card="{block}"]')).to_contain_text('Green loop band')
    raise_card=page.locator('[data-block-card="pt-single-raise"]')
    expect(raise_card).to_contain_text('flat floor')
    expect(raise_card).not_to_contain_text('slant board')
    for stretch in ('pt-both','pt-straight','pt-bent'):
        expect(page.locator(f'[data-block-card="{stretch}"]')).to_contain_text('slant board')
    # Every guide has the correct pose(s), loads the local illustration, and fits mobile.
    for block in ('pt-both','pt-bent','pt-straight','pt-single-raise','pt-inversion','pt-eversion'):
        page.locator(f'[data-block-card="{block}"] summary').click()
    expect(page.locator('#todayPlan .pt-guides figure')).to_have_count(7)
    expect(page.locator('[data-block-card="pt-single-raise"] .pt-guides')).to_contain_text('heel lowered')
    expect(page.locator('[data-block-card="pt-single-raise"] .pt-guides')).to_contain_text('heel lifted')
    page.wait_for_function('Array.from(document.querySelectorAll("#todayPlan .pt-guides img")).every(i => i.complete && i.naturalWidth > 0)')
    assert page.locator('#todayPlan .photo-fallback').count()==0
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.locator('[data-block-card="pt-single-raise"] .pt-guides').screenshot(path='/tmp/pt-guide-raise-mobile.png')
    page.locator('[data-block-card="pt-bent"] .pt-guides').screenshot(path='/tmp/pt-guide-stretch-mobile.png')
    page.evaluate('window.scrollTo(0,0)')
    page.screenshot(path='/tmp/physical-therapy-mobile.png')
    page.get_by_role('button',name='Program',exact=True).click()
    expect(page.locator('#programList')).to_contain_text('3 sets')
    assert page.locator('#programList article').count()==1
    page.get_by_role('button',name='Exercises',exact=True).click()
    assert page.locator('#libraryList article').count()==6
    page.locator('#librarySearch').fill('raise')
    assert page.locator('#libraryList article:visible').count()==1
    page.get_by_role('button',name='Today',exact=True).click()
    # Each timer completes only its specific set and side.
    page.evaluate('window.testNow=Date.now(); Date.now=()=>window.testNow')
    for block,exercise,sides in [('pt-bent','wallCalfBent',['left','right']),('pt-straight','wallCalfStraight',['left','right'])]:
        for r in range(3):
            for side in sides:
                key=f'{block}:{r}:{exercise}:{side}'
                page.locator(f'[data-action="exerciseTimer"][data-key="{key}"]').click()
                expect(page.locator('#exerciseCount')).to_have_text('00:30')
                expect(page.locator('#exerciseLabel')).to_contain_text('both legs' if side=='both' else side)
                page.evaluate('window.testNow+=30001')
                expect(page.locator(f'[data-field="{key}"][data-prop="done"]')).to_be_checked()
                if side=='left':
                    expect(page.locator(f'[data-field="{block}:{r}:{exercise}:right"][data-prop="done"]')).not_to_be_checked()
    for r in range(3):
        key=f'pt-both:{r}:slantBothStretch:both'
        page.locator(f'[data-action="exerciseTimer"][data-key="{key}"]').click()
        expect(page.locator('#exerciseCount')).to_have_text('00:45')
        expect(page.locator('#exerciseLabel')).to_have_text('Slant-board calf stretch · both legs')
        page.evaluate('window.testNow+=45001')
        expect(page.locator(f'[data-field="{key}"][data-prop="done"]')).to_be_checked()
        assert page.locator('[data-block-card="pt-both"] [data-prop=done]:checked').count()==r+1
    for button in page.locator('[data-lowering]').all():
        button.click()
        expect(page.locator('#exerciseCount')).to_have_text('00:05')
        page.evaluate('window.testNow+=5001')
        expect(page.locator('#exerciseTimer')).to_be_hidden()
    assert page.locator('[data-block-card="pt-single-raise"] [data-prop=done]:checked').count()==0
    assert page.locator('#todayPlan [data-prop=done]:checked').count()==15
    left='pt-single-raise:0:floorHeelRaise:left'
    right='pt-single-raise:0:floorHeelRaise:right'
    page.locator(f'[data-field="{left}"][data-prop="reps"]').fill('8')
    page.locator(f'[data-field="{right}"][data-prop="reps"]').fill('9')
    page.locator(f'[data-field="{left}"][data-prop="done"]').check()
    expect(page.locator(f'[data-field="{right}"][data-prop="done"]')).not_to_be_checked()
    page.locator('#notes').fill('PT independent tracking')
    page.reload()
    expect(page.locator('#programChoice')).to_have_value('physicalTherapy')
    expect(page.locator('#notes')).to_have_value('PT independent tracking')
    expect(page.locator(f'[data-field="{left}"][data-prop="reps"]')).to_have_value('8')
    expect(page.locator(f'[data-field="{right}"][data-prop="reps"]')).to_have_value('9')
    # Switching saves both drafts and stops clocks.
    page.locator('[data-action="exerciseTimer"]').first.click()
    page.locator('#sessionToggle').click()
    page.locator('#programChoice').select_option('strength')
    expect(page.locator('#workoutChoice')).to_have_value('powerLegs')
    expect(page.locator('#notes')).to_have_value('Original strength draft')
    assert page.locator('#workoutChoice option').count()==6
    page.locator('#programChoice').select_option('physicalTherapy')
    expect(page.locator('#notes')).to_have_value('PT independent tracking')
    expect(page.locator('#exerciseTimer')).to_be_hidden()
    expect(page.locator('#sessionToggle')).to_have_attribute('aria-label','Start session timer')
    page.locator('[data-action="finishWorkout"]').click()
    page.get_by_role('button',name='Back to history',exact=True).click()
    expect(page.locator('#logged')).to_have_text('1')
    expect(page.locator('#history')).to_contain_text('PT independent tracking')
    expect(page.locator('#history')).not_to_contain_text('Original strength history')
    saved=page.evaluate('(k)=>JSON.parse(localStorage.getItem(k))',KEY)
    assert saved['sessions'][0]==old
    assert saved['drafts']['powerLegs']['notes']=='Original strength draft'
    assert page.evaluate('localStorage.getItem("bangtao12")')==legacy
    with page.expect_download() as download:
        page.locator('#exportData').click()
    download.value.save_as('/tmp/physical-therapy-backup.json')
    backup=json.load(open('/tmp/physical-therapy-backup.json'))
    assert backup['strength']['sessions'][0]==old
    assert backup['strength']['sessions'][-1]['workout']=='physicalTherapy'
    assert backup['bangtao']==legacy
    page.locator('#programChoice').select_option('strength')
    expect(page.locator('#history')).to_contain_text('Original strength history')
    page.locator('#programChoice').select_option('physicalTherapy')
    page.get_by_role('button',name='Today',exact=True).click()
    page.get_by_role('button',name='Start another session',exact=True).click()
    assert page.locator('#todayPlan input[data-prop="done"]:checked').count()==0
    for width,height in [(320,720),(390,844),(1440,900)]:
        page.set_viewport_size({'width':width,'height':height})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.screenshot(path='/tmp/physical-therapy-desktop.png')
    assert not errors,errors
    # Restore the same backup into an empty browser, including PT sessions.
    restored=browser.new_context()
    other=restored.new_page()
    other.goto(URL)
    other.get_by_role('button',name='Progress',exact=True).click()
    other.locator('#importData').set_input_files('/tmp/physical-therapy-backup.json')
    expect(other.locator('#notes')).to_have_value('Original strength draft')
    other.locator('#programChoice').select_option('physicalTherapy')
    other.get_by_role('button',name='Progress',exact=True).click()
    expect(other.locator('#history')).to_contain_text('PT independent tracking')
    assert other.evaluate('(k)=>JSON.parse(localStorage.getItem(k)).sessions[0]',KEY)==old
    # Storage failure keeps PT edits on screen when attempting to leave.
    page.set_viewport_size({'width':390,'height':844})
    page.locator('#notes').fill('Keep failed PT draft')
    page.evaluate('() => { Storage.prototype.setItem=function(){throw new Error("storage unavailable")}; }')
    page.locator('#programChoice').select_option('strength')
    expect(page.locator('#programChoice')).to_have_value('physicalTherapy')
    expect(page.locator('#notes')).to_have_value('Keep failed PT draft')
    # PT also survives a round trip through the isolated Bangtao app.
    separate=browser.new_context()
    third=separate.new_page()
    third.goto(URL)
    third.locator('#programChoice').select_option('physicalTherapy')
    third.locator('#notes').fill('PT through Bangtao')
    third.locator('[data-action="exerciseTimer"]').first.click()
    third.locator('#programChoice').select_option('bangtao')
    expect(third.frame_locator('#bangtaoFrame').locator('#today')).to_be_visible()
    third.locator('#programChoice').select_option('physicalTherapy')
    expect(third.locator('#notes')).to_have_value('PT through Bangtao')
    expect(third.locator('#exerciseTimer')).to_be_hidden()
    assert third.locator('iframe').count()==0
    # Preserve tracked sides on the previous six-exercise draft.
    third.evaluate("""key=>{
      const state=JSON.parse(localStorage.getItem(key))
      const d=state.drafts.physicalTherapy
      d.prescription.blocks[0].entries[0].exercise='heelRaiseSlow'
      d.fields['pt-single-raise:0:floorHeelRaise:left'].reps='7'
      d.fields['pt-single-raise:0:floorHeelRaise:right'].done=true
      localStorage.setItem(key,JSON.stringify(state).replaceAll(':floorHeelRaise:',':heelRaiseSlow:'))
    }""",KEY)
    third.reload()
    expect(third.locator(f'[data-field="{left}"][data-prop=reps]')).to_have_value('7')
    expect(third.locator(f'[data-field="{right}"][data-prop=done]')).to_be_checked()
    expect(third.locator('[data-block-card="pt-single-raise"]')).to_contain_text('flat floor')
    # Upgrade a five-exercise draft without dropping notes or prior set edits.
    third.evaluate("""key=>{
      const state=JSON.parse(localStorage.getItem(key))
      const d=state.drafts.physicalTherapy
      d.prescription.blocks=d.prescription.blocks.filter(b=>b.id!=='pt-both')
      for(const field of Object.keys(d.fields)) if(field.startsWith('pt-both:')) delete d.fields[field]
      d.fields['pt-bent:0:wallCalfBent:left'].done=true
      localStorage.setItem(key,JSON.stringify(state))
    }""",KEY)
    third.reload()
    expect(third.locator('[data-block-card="pt-both"] [data-prop=done]')).to_have_count(3)
    expect(third.locator('[data-field="pt-bent:0:wallCalfBent:left"][data-prop=done]')).to_be_checked()
    expect(third.locator('#notes')).to_have_value('PT through Bangtao')
    # A pre-update draft can still be archived without losing its original fields.
    third.evaluate("""key=>{
      const state=JSON.parse(localStorage.getItem(key))
      const d=state.drafts.physicalTherapy
      d.prescription.blocks=[{id:'pt-both',kind:'single',rounds:3,rest:0,isHold:true,entries:[{exercise:'slantBothStretch',target:45,timed:true}]}]
      d.fields={'pt-both:0:slantBothStretch:both':{reps:'45',done:true,weight:''}}
      localStorage.setItem(key,JSON.stringify(state))
    }""", KEY)
    third.on('dialog',lambda d:d.accept())
    third.reload()
    third.get_by_role('button',name='Start updated plan').click()
    expect(third.locator('[data-block-card]')).to_have_count(6)
    archived=third.evaluate('(key)=>JSON.parse(localStorage.getItem(key)).sessions.at(-1)', KEY)
    assert archived['notes']=='PT through Bangtao'
    assert archived['fields']['pt-both:0:slantBothStretch:both']['done']
    browser.close()
print('PASS: PT prescriptions, 15 holds and 6 lowering timers, independent reps, reload, switches, old history unchanged, backups/restore, 320/390/1440 layouts, storage failure, no JS errors.')
