"""Dad's app: disposable-browser workflow, media, timer and storage isolation checks."""
import json
import os
import shutil
import time
import hashlib
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from playwright.sync_api import sync_playwright, expect

URL = os.environ.get('DAD_TEST_URL', 'http://127.0.0.1:8765/dad/')
ROOT = URL.rsplit('dad/', 1)[0]
KEY = 'dad_workouts_v1'
ORIGINAL = {
    'bangtao12': json.dumps({'week': 2, 'slots': ['mon', 'wed', 'fri'], 'days': [], 'weekDone': {}, 'choice': {}}),
    'bangtao12_active_session': '{"drafts":{}}',
    'strength_conditioning_v1': json.dumps({'version': 1, 'selectedWorkout': 'powerPull', 'sessions': [], 'drafts': {}, 'lastSaved': {}}),
    'conditioning_active_program': 'strength',
}
ARTIFACTS = Path(os.environ.get('DAD_TEST_ARTIFACTS', '/tmp/dad-qa'))
ARTIFACTS.mkdir(parents=True, exist_ok=True)
errors = []
warnings = []

BROWSER = os.environ.get('DAD_TEST_BROWSER', 'chromium')
HEADED = os.environ.get('DAD_TEST_HEADED') == '1'
IGNORE_HTTPS = os.environ.get('DAD_TEST_IGNORE_HTTPS_ERRORS') == '1'
contexts = []
cases = []
started = time.monotonic()


def report(status='running', error=None):
    data = {'status': status, 'url': URL, 'browser': BROWSER,
            'elapsed_seconds': round(time.monotonic() - started, 2),
            'cases': cases, 'runtime_errors': errors, 'console_warnings': warnings}
    if error:
        data['error'] = error
    (ARTIFACTS / 'results.json').write_text(json.dumps(data, indent=2) + '\n')


def checkpoint(name):
    if cases:
        assert not errors, errors
        cases[-1]['status'] = 'passed'
        print('PASS: ' + cases[-1]['name'], flush=True)
    cases.append({'name': name, 'status': 'running'})
    print('RUN: ' + name, flush=True)
    report()


@contextmanager
def checked_browser(playwright):
    browser = None
    checkpoint('Browser launch and isolated test setup')
    try:
        executable = (shutil.which('chromium') or shutil.which('chromium-browser')) if BROWSER == 'chromium' else None
        browser = getattr(playwright, BROWSER).launch(headless=not HEADED, **({'executable_path': executable} if executable else {}))
        yield browser
        assert not errors, errors
        cases[-1]['status'] = 'passed'
        print('PASS: ' + cases[-1]['name'], flush=True)
        report('passed')
    except BaseException as error:
        cases[-1]['status'] = 'failed'
        cases[-1]['error'] = str(error)
        # Capture before Playwright closes the browser. Never use a user's existing profile.
        for index, ctx in enumerate(reversed(contexts)):
            try:
                if not ctx.pages:
                    continue
                for number, page in enumerate(ctx.pages):
                    if not page.is_closed():
                        page.screenshot(path=str(ARTIFACTS / f'failure-{index}-{number}.png'), timeout=5000)
                        (ARTIFACTS / f'failure-{index}-{number}.html').write_text(page.content())
                ctx.tracing.stop(path=str(ARTIFACTS / f'failure-{index}.zip'))
                break
            except Exception:
                pass
        report('failed', str(error))
        raise
    finally:
        if browser:
            browser.close()


def act(page, action):
    page.locator(f'[data-action="{action}"]').first.click()

def options(page):
    details = page.locator('.workout-options')
    if details.get_attribute('open') is None:
        details.locator('summary').click()

def phase(page, name):
    options(page)
    page.locator(f'[data-action="phase"][data-phase="{name}"]').click()

def start(page, which='a'):
    page.goto(URL)
    page.locator(f'[data-action="start-workout"][data-id="{which}"]').click()
    expect(page.locator('#exerciseTitle')).to_be_visible()

def read(page):
    return page.evaluate('DadStore.state')

def originals_unchanged(page):
    assert page.evaluate('(keys)=>Object.fromEntries(keys.map(k=>[k,localStorage.getItem(k)]))', list(ORIGINAL)) == ORIGINAL

def media_loaded(page):
    page.wait_for_function('document.getElementById("demoImage").complete && document.getElementById("demoImage").naturalWidth > 0')
    expect(page.locator('#demoFailure')).to_be_hidden()

def context(browser, viewport=None, extra='', expected_media_failure=False):
    ctx = browser.new_context(viewport=viewport or {'width': 1194, 'height': 834}, timezone_id='America/Los_Angeles', reduced_motion='reduce', ignore_https_errors=IGNORE_HTTPS)
    ctx.add_init_script('if (location.protocol === "http:" || location.protocol === "https:") { (entries => { for (const [k,v] of Object.entries(entries)) localStorage.setItem(k,v); })(' + json.dumps(ORIGINAL) + ');' + extra + '}')
    ctx.tracing.start(screenshots=True, snapshots=True)
    contexts.append(ctx)
    def watch(page):
        page.on('pageerror', lambda error: errors.append(str(error)))
        def console(message):
            if message.type == 'warning':
                warnings.append(message.text)
            elif message.type == 'error' and not (expected_media_failure and 'Failed to load resource' in message.text):
                errors.append(message.text)
        page.on('console', console)
    ctx.on('page', watch)
    return ctx

with sync_playwright() as p, checked_browser(p) as browser:
    checkpoint('App identity, exercise lists and deployed asset versions')
    ctx = context(browser, extra="""
      window.testOffset=0; const realNow=Date.now(); Date.now=()=>realNow+window.testOffset;
      window.testPings=0;
      window.AudioContext=class { constructor(){this.state='running';this.currentTime=0;} async resume(){} createOscillator(){return {frequency:{value:0},connect(){},start(){window.testPings++;},stop(){}};} createGain(){return {gain:{setValueAtTime(){},linearRampToValueAtTime(){},exponentialRampToValueAtTime(){}},connect(){}};} };
    """)
    page = ctx.new_page()
    page.goto(URL)
    expect(page).to_have_title('Dad’s workouts')
    expect(page.locator('h1')).to_have_text('Let’s move today')
    assert page.evaluate('localStorage.getItem("dad_workouts_v1")') is None
    page.screenshot(path=str(ARTIFACTS / 'home-ipad.png'), full_page=True)
    assets = page.evaluate("""async filenames => Promise.all(filenames.map(async filename => {
      const response = await fetch(filename, {cache: 'reload'});
      const digest = await crypto.subtle.digest('SHA-256', await response.arrayBuffer());
      return {filename, status: response.status,
        sha256: Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, '0')).join('')};
    }))""", ['index.html', 'app.js', 'workouts.js', 'storage.js', 'styles.css'])
    for asset in assets:
        filename = asset['filename']
        assert asset['status'] == 200, f"{filename}: HTTP {asset['status']}"
        local = Path(__file__).resolve().parents[1] / filename
        assert asset['sha256'] == hashlib.sha256(local.read_bytes()).hexdigest(), f'{filename}: deployed app differs from this checkout'
    act(page, 'plan')
    expect(page.locator('#plan-a')).to_be_visible()
    assert 'Easy walk' not in page.locator('#plan-a').inner_text()
    checkpoint('Warm-up demonstrations, rep instructions and movement timer')
    page.locator('[data-action="start-workout"][data-id="a"]').click()
    assert len(read(page)['drafts']['a']['exercises']) == 16
    assert page.evaluate('DadStore.valid(DadStore.state)')
    media_loaded(page)
    expect(page.locator('#demoStep')).to_have_text('Lift one knee and foot')
    act(page, 'demo')
    expect(page.locator('#demoStep')).to_have_text('Both feet on the floor')
    act(page, 'demo')
    act(page, 'hold-timer')
    expect(page.locator('#timerCount')).to_have_text('02:00')
    act(page, 'timer-dismiss')
    act(page, 'done')
    expect(page.locator('.set-label')).to_contain_text('Set 2 of 2')
    act(page, 'done')
    expect(page.locator('#exerciseTitle')).to_have_text('Shoulder rolls')
    media_loaded(page)
    expect(page.locator('#demoStep')).to_have_text('Lift shoulders toward your ears')
    act(page, 'demo')
    expect(page.locator('#demoStep')).to_have_text('Roll back and relax shoulders down')
    act(page, 'demo')
    checkpoint('One-tap sets, double-tap guard, rest timer, reload and corrections')
    phase(page, 'strength')
    expect(page.locator('#exerciseTitle')).to_have_text('Wall push-up')
    media_loaded(page)
    assert page.locator('.exercise-nav').bounding_box()['y'] + page.locator('.exercise-nav').bounding_box()['height'] <= 834
    page.screenshot(path=str(ARTIFACTS / 'strength-ipad.png'), full_page=True)
    original_left = page.locator('#demoImage').evaluate('(i)=>i.style.left')
    act(page, 'demo')
    expect(page.locator('#demoButton')).to_have_text('Pause demo')
    assert page.locator('#demoImage').evaluate('(i)=>i.style.left') != original_left
    act(page, 'demo')
    frame = page.locator('#demoImage').evaluate('(i)=>i.style.left')
    page.wait_for_timeout(1750)
    assert page.locator('#demoImage').evaluate('(i)=>i.style.left') == frame
    act(page, 'rep-plus')
    expect(page.locator('#repValue')).to_have_value('7')
    act(page, 'sound')
    expect(page.locator('#soundButton')).to_have_text('Mute sound')
    page.locator('#setDone').dblclick(delay=70)
    expect(page.locator('.set-label')).to_contain_text('Set 2 of 2')
    assert [r['done'] for r in read(page)['drafts']['a']['exercises'][5]['records']] == [True, False]
    expect(page.locator('#timerLabel')).to_contain_text('Rest')
    expect(page.locator('#timerCount')).to_have_text('01:00')
    act(page, 'timer-add')
    expect(page.locator('#timerCount')).to_have_text('01:30')
    act(page, 'timer-pause')
    page.evaluate('window.testOffset+=100000')
    page.wait_for_timeout(300)
    expect(page.locator('#timerCount')).to_have_text('01:30')
    act(page, 'timer-pause')
    before_ping = page.evaluate('window.testPings')
    page.evaluate('window.testOffset+=91000')
    expect(page.locator('#timerLabel')).to_have_text('Rest complete')
    assert page.evaluate('window.testPings') > before_ping
    assert sum(r['done'] for r in read(page)['drafts']['a']['exercises'][5]['records']) == 1
    page.reload()
    expect(page.locator('#repValue')).to_have_value('6')
    expect(page.locator('.set-label')).to_contain_text('Set 2 of 2')
    expect(page.locator('#soundButton')).to_have_text('Enable sound')
    assert read(page)['drafts']['a']['exercises'][5]['records'][0]['done']
    options(page)
    act(page, 'add-set')
    assert read(page)['drafts']['a']['exercises'][5]['sets'] == 3
    options(page)
    page.locator('[data-action="record"][data-index="0"]').click()
    expect(page.locator('#repValue')).to_have_value('7')
    options(page)
    act(page, 'undo')
    assert not read(page)['drafts']['a']['exercises'][5]['records'][0]['done']
    act(page, 'done')
    expect(page.locator('.set-label')).to_contain_text('Set 2 of 3')
    act(page, 'next')
    expect(page.locator('#exerciseTitle')).to_have_text('Outward shoulder press')
    media_loaded(page)
    expect(page.locator('.set-label')).to_contain_text('Left')
    act(page, 'done')
    expect(page.locator('.set-label')).to_contain_text('Right')
    checkpoint('Cooldown stretching, side labels and independent hold timers')
    phase(page, 'cooldown')
    expect(page.locator('#exerciseTitle')).to_have_text('Gentle butterfly stretch')
    act(page, 'next')
    expect(page.locator('#exerciseTitle')).to_have_text('Hamstring stretch')
    expect(page.locator('#exerciseSide')).to_have_text('Left leg')
    expect(page.locator('#targetValue')).to_contain_text('2 sets per side · 4 sets total')
    act(page, 'hold-timer')
    expect(page.locator('#timerCount')).to_have_text('00:30')
    act(page, 'timer-dismiss')
    act(page, 'next')
    expect(page.locator('#exerciseTitle')).to_have_text('Calf stretch')
    act(page, 'hold-timer')
    expect(page.locator('#timerCount')).to_have_text('00:30')
    page.evaluate('window.testOffset+=31000')
    expect(page.locator('#timerLabel')).to_have_text('Hold complete')
    assert not read(page)['drafts']['a']['exercises'][14]['records'][0]['done']
    options(page)
    act(page, 'review')
    checkpoint('Partial workout review, notes, history, backup and original-app isolation')
    page.locator('#sessionNotes').fill('First workout <b>safe text</b>')
    act(page, 'finish')
    expect(page.locator('#confirmDialog')).to_be_visible()
    page.locator('#dialogCancel').click()
    assert len(read(page)['history']) == 0
    act(page, 'finish')
    page.locator('#dialogConfirm').click()
    expect(page.locator('h1')).to_have_text('History & Backup')
    assert len(read(page)['history']) == 1
    assert read(page)['history'][0]['partial']
    assert page.locator('.history-detail b').count() == 0
    # Walk can be logged after leaving the iPad at home.
    page.goto(URL + '#walk')
    page.locator('#walkMinutes').fill('12')
    act(page, 'walk-log')
    expect(page.locator('.history-list')).to_contain_text('Walk · 12 minutes')
    originals_unchanged(page)
    assert page.evaluate('DadStore.valid(DadStore.state)')
    with page.expect_download() as download:
        act(page, 'export')
    backup_path = ARTIFACTS / 'backup.json'
    download.value.save_as(str(backup_path))
    backup = json.loads(backup_path.read_text())
    assert backup['app'] == 'dad-workouts' and len(backup['data']['history']) == 2
    assert not any(k in json.dumps(backup) for k in ORIGINAL)
    page.locator('#restoreFile').set_input_files(str(backup_path))
    expect(page.locator('#backupStatus')).to_contain_text('empty')
    # Original app loads on the same origin and leaves Dad's records intact.
    dad_raw = page.evaluate('(k)=>localStorage.getItem(k)', KEY)
    page.goto(ROOT)
    expect(page.locator('#todayTitle')).to_have_text('Strength & Conditioning')
    assert page.evaluate('(k)=>localStorage.getItem(k)', KEY) == dad_raw
    page.goto(URL + '#history')
    originals_unchanged(page)
    ctx.close()

    checkpoint('Restore validation, empty-history restore and original-app storage')
    # Restore is allowed with existing OTHER-app data. Bad backups do not overwrite it.
    ctx = context(browser)
    page = ctx.new_page()
    page.goto(URL + '#history')
    page.locator('#restoreFile').set_input_files({'name': 'bad.json', 'mimeType': 'application/json', 'buffer': b'{"app":"dad-workouts","schemaVersion":1,"data":null}'})
    expect(page.locator('#backupStatus')).to_contain_text('not a valid')
    assert page.evaluate('(k)=>localStorage.getItem(k)', KEY) is None
    page.locator('#restoreFile').set_input_files(str(backup_path))
    expect(page.locator('.history-list')).to_contain_text('Walk · 12 minutes')
    assert read(page)['timer'] is None
    originals_unchanged(page)
    ctx.close()

    checkpoint('Routes, invalid reps, target separation, skipping and video-search shortcut')
    ctx = context(browser)
    page = ctx.new_page()
    page.goto(URL + '#not-a-real-route')
    expect(page.locator('h1')).to_have_text('Let’s move today')
    start(page)
    phase(page, 'strength')
    target = page.locator('#targetValue').inner_text()
    raw = page.evaluate('(k)=>localStorage.getItem(k)', KEY)
    for invalid in ['0', '-1', '2.5', '1000', '']:
        page.locator('#repValue').fill(invalid)
        page.locator('#repValue').press('Tab')
        expect(page.locator('#repValue')).to_have_value('6')
        expect(page.locator('#actionStatus')).to_contain_text('whole number')
        assert page.evaluate('(k)=>localStorage.getItem(k)', KEY) == raw
    page.locator('#repValue').fill('8')
    page.locator('#repValue').press('Tab')
    expect(page.locator('#targetValue')).to_have_text(target)
    act(page, 'previous')
    expect(page.locator('#exerciseTitle')).to_have_text('Pelvic tilt')
    act(page, 'next')
    expect(page.locator('#repValue')).to_have_value('8')
    act(page, 'skip')
    expect(page.locator('#exerciseTitle')).to_have_text('Outward shoulder press')
    assert read(page)['drafts']['a']['exercises'][5]['skipped']
    assert not any(r['done'] for r in read(page)['drafts']['a']['exercises'][5]['records'])
    # Verify the external destination without depending on YouTube availability or opening a user's session.
    ctx.route('https://www.youtube.com/**', lambda route: route.fulfill(status=200, body='Video search destination test'))
    with page.expect_popup() as popup:
        page.get_by_role('link', name='YouTube search').click()
    video = popup.value
    video.wait_for_load_state()
    assert urlsplit(video.url).hostname == 'www.youtube.com'
    assert 'shoulder' in parse_qs(urlsplit(video.url).query)['search_query'][0].lower()
    video.close()
    originals_unchanged(page)
    ctx.close()

    checkpoint('Every static-stretch side and set has a fresh hold timer; expiry never logs a set')
    ctx = context(browser, extra='window.testOffset=0; const n=Date.now(); Date.now=()=>n+window.testOffset;')
    page = ctx.new_page()
    start(page)
    phase(page, 'cooldown')
    for exercise_id, expected_sides in [
        ('butterfly', ['both', 'both']),
        ('hamstring', ['left', 'right', 'left', 'right']),
        ('calfstretch', ['left', 'right', 'left', 'right']),
        ('shoulderstretch', ['left', 'right', 'left', 'right']),
    ]:
        e = page.evaluate('()=>{const s=DadStore.state.drafts.a;return s.exercises[s.index]}')
        assert e['id'] == exercise_id
        assert [r['side'] for r in e['records']] == expected_sides
        for done_count, side in enumerate(expected_sides):
            if side != 'both':
                expect(page.locator('#exerciseSide')).to_contain_text(side.title())
            act(page, 'hold-timer')
            expect(page.locator('#timerCount')).to_have_text('00:30')
            if side != 'both':
                expect(page.locator('#timerLabel')).to_contain_text(side.title())
            if done_count == 0:
                act(page, 'timer-pause')
                page.evaluate('window.testOffset+=60000')
                expect(page.locator('#timerCount')).to_have_text('00:30')
                act(page, 'timer-pause')
            page.evaluate('window.testOffset+=31000')
            expect(page.locator('#timerLabel')).to_have_text('Hold complete')
            saved = next(item for item in read(page)['drafts']['a']['exercises'] if item['id'] == exercise_id)
            assert sum(r['done'] for r in saved['records']) == done_count
            act(page, 'done')
        if exercise_id != 'shoulderstretch':
            expect(page.locator('#exerciseTitle')).not_to_have_text(e['name'])
    expect(page.locator('h1')).to_have_text('Review your workout')
    assert read(page)['history'] == []
    originals_unchanged(page)
    ctx.close()

    # Complete both workouts, check every picture, every set/side, and saved records.
    ctx = context(browser)
    page = ctx.new_page()
    for which in ['a', 'b']:
        checkpoint(f'Complete Day {which.upper()}: every exercise, side, set and picture')
        start(page, which)
        definitions = read(page)['drafts'][which]['exercises']
        assert {e['id'] for e in definitions if e['phase'] == 'cooldown'} == {'butterfly', 'hamstring', 'calfstretch', 'shoulderstretch'}
        required_sides = {'shoulder', 'sideleg', 'birddog', 'hamstring', 'calfstretch', 'shoulderstretch'}
        for e in definitions:
            if e['id'] in required_sides:
                assert [r['side'] for r in e['records']] == ['left', 'right', 'left', 'right']
            else:
                assert len(e['records']) == 2 and all(r['side'] == 'both' for r in e['records'])
        while page.locator('#exerciseTitle').count():
            media_loaded(page)
            exercise = page.evaluate('(which)=>DadStore.state.drafts[which].exercises[DadStore.state.drafts[which].index]', which)
            assert exercise['sets'] >= 2
            assert len(exercise['records']) == exercise['sets'] * (2 if exercise.get('sides') else 1)
            assert 'prescribed' not in page.locator('#main').inner_text().lower()
            if exercise['phase'] == 'cooldown':
                assert exercise['mode'] == 'time' and exercise['seconds'] == 30
                for r in exercise['records']:
                    assert r['value'] == 30
                act(page, 'hold-timer')
                expect(page.locator('#timerCount')).to_have_text('00:30')
                act(page, 'timer-dismiss')
            if exercise['id'] == 'birddog':
                assert exercise['mode'] == 'reps' and exercise['sets'] == 2
                assert [(r['set'], r['side'], r['value']) for r in exercise['records']] == [(1, 'left', 10), (1, 'right', 10), (2, 'left', 10), (2, 'right', 10)]
                expect(page.locator('.set-label')).to_contain_text('Left arm + right leg')
                page.screenshot(path=str(ARTIFACTS / 'bird-dog-ipad.png'), full_page=True)
            previous_index = read(page)['drafts'][which]['index']
            for count, _ in enumerate(exercise['records'], 1):
                act(page, 'done')
                saved = read(page)['drafts'][which]
                assert sum(r['done'] for r in saved['exercises'][previous_index]['records']) == count
                assert saved['index'] == previous_index + (count == len(exercise['records']))
            page.wait_for_function("""which => {
              const s=window.DadStore.state.drafts[which], title=document.getElementById('exerciseTitle');
              return s.index === s.exercises.length ? !title : title?.textContent === s.exercises[s.index].name;
            }""", arg=which)
        act(page, 'finish')
        expect(page.locator('h1')).to_have_text('History & Backup')
        assert not read(page)['history'][-1]['partial']
    assert len(read(page)['history']) == 2
    originals_unchanged(page)
    ctx.close()

    checkpoint('Older Day A plan update from review without losing records')
    # Older Day A records stay untouched until an explicit one-tap plan update.
    ctx = context(browser)
    page = ctx.new_page()
    start(page)
    page.evaluate("""() => {
      const s=DadStore.state.drafts.a, e=s.exercises.find(e=>e.id==='butterfly');
      Object.assign(e,{id:'walkout',name:'Easy walk',seconds:60,sets:1,target:'1 easy minute',
        media:{sheet:'warmup',row:0,still:true},steps:['Walk slowly.']});
      e.records=[{...e.records[0],value:60}];
      s.exercises[0].records[0].done=true; s.exercises[0].records[0].value=89;
      s.notes='Keep my completed work'; DadStore.save();
    }""")
    old = read(page)['drafts']['a']
    raw = page.evaluate('(k)=>localStorage.getItem(k)', KEY)
    page.goto(URL + '#review-a')
    expect(page.locator('h1')).to_have_text('Updated workout ready')
    assert 'Easy walk' not in page.locator('#main').inner_text()
    assert page.evaluate('(k)=>localStorage.getItem(k)', KEY) == raw
    act(page, 'update-workout')
    expect(page.locator('#exerciseTitle')).to_have_text('Easy marching')
    updated = read(page)
    assert updated['history'][0]['exercises'] == old['exercises']
    assert updated['history'][0]['notes'] == old['notes']
    assert updated['history'][0]['partial']
    assert updated['drafts']['a']['id'] != old['id']
    assert all(e['id'] != 'walkout' and e['sets'] >= 2 for e in updated['drafts']['a']['exercises'])
    assert page.evaluate('DadStore.valid(DadStore.state)')
    originals_unchanged(page)
    ctx.close()

    checkpoint('Walking pause/resume, elapsed minutes and backup consistency')
    # Walking elapsed time survives reload, panel pause also pauses the walk, backup freezes elapsed time.
    ctx = context(browser, extra='window.testOffset=0; const n=Date.now(); Date.now=()=>n+window.testOffset;')
    page = ctx.new_page()
    page.goto(URL + '#walk')
    act(page, 'walk-toggle')
    page.evaluate('window.testOffset+=65000')
    act(page, 'timer-pause')
    frozen = read(page)['walkDraft']['elapsed']
    page.evaluate('window.testOffset+=120000')
    assert page.evaluate('DadStore.backup().data.walkDraft.elapsed') == frozen
    expect(page.locator('#walkElapsed')).to_have_text('01:05')
    act(page, 'timer-pause')
    page.evaluate('window.testOffset+=60000')
    act(page, 'walk-save-timed')
    assert read(page)['history'][-1]['minutes'] == 2
    assert read(page)['walkDraft'] is None
    originals_unchanged(page)
    ctx.close()

    checkpoint('Corrupt saved data preserved with exportable in-memory changes')
    # Corrupt data and write failures stay untouched while changes remain exportable.
    ctx = context(browser, extra='localStorage.setItem("dad_workouts_v1","not-json");')
    page = ctx.new_page()
    page.goto(URL)
    expect(page.locator('#storageNotice')).to_contain_text('left untouched')
    page.locator('[data-action="start-workout"][data-id="a"]').click()
    assert page.evaluate('(k)=>localStorage.getItem(k)', KEY) == 'not-json'
    assert page.evaluate('DadStore.backup().preservedStorage') == 'not-json'
    originals_unchanged(page)
    ctx.close()
    checkpoint('Storage write failures preserve old data and allow backup')
    ctx = context(browser)
    page = ctx.new_page()
    page.goto(URL)
    page.evaluate('() => { Storage.prototype.setItem=function(){throw new Error("quota");}; }')
    page.locator('[data-action="start-workout"][data-id="a"]').click()
    expect(page.locator('#storageNotice')).to_contain_text('could not save')
    assert read(page)['drafts']['a']
    originals_unchanged(page)
    ctx.close()

    checkpoint('Concurrent tabs cannot overwrite another workout')
    # A second tab cannot silently overwrite the first tab's draft.
    ctx = context(browser)
    first, second = ctx.new_page(), ctx.new_page()
    start(first)
    second.goto(URL + '#workout-a')
    act(first, 'rep-plus')
    expect(second.locator('#storageNotice')).to_contain_text('another tab')
    saved = first.evaluate('(k)=>localStorage.getItem(k)', KEY)
    act(second, 'rep-plus')
    assert second.evaluate('(k)=>localStorage.getItem(k)', KEY) == saved
    originals_unchanged(second)
    ctx.close()

    # Mobile, desktop, native concept size, larger text, missing-media fallback.
    for width, height in [(390, 844), (1024, 768), (1448, 1086), (1536, 960)]:
        checkpoint(f'Responsive layout, controls and enlarged text at {width}×{height}')
        ctx = context(browser, {'width': width, 'height': height})
        page = ctx.new_page()
        start(page)
        phase(page, 'strength')
        media_loaded(page)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert page.locator('#setDone').bounding_box()['height'] >= 56
        page.screenshot(path=str(ARTIFACTS / f'strength-{width}.png'), full_page=True)
        page.evaluate('document.documentElement.style.fontSize="28px"')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        originals_unchanged(page)
        ctx.close()
    checkpoint('Missing-picture fallback keeps written instructions usable')
    ctx = context(browser, expected_media_failure=True)
    page = ctx.new_page()
    page.route('**/assets/*.webp*', lambda route: route.abort())
    start(page)
    expect(page.locator('#demoFailure')).to_be_visible()
    expect(page.locator('.steps')).to_contain_text('Start slowly')
    ctx.close()
assert not errors, errors
print('PASS: both complete workouts, bird dog, media, rep corrections, third sets, timers/ping, reload, walks, backup/restore, storage isolation/failures/conflicts, layouts and enlarged text.')
