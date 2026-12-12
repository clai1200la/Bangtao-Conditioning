"""Run against a local server at the repository root."""
import os
import shutil
from playwright.sync_api import sync_playwright

url = os.environ.get("BANGTAO_TEST_URL", "http://127.0.0.1:8000/").rstrip("/") + "/lina/"
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=shutil.which("chromium"))
    page = browser.new_page(viewport={"width": 390, "height": 844})
    page.set_default_timeout(4000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    page.on("dialog", lambda d: d.accept())
    page.clock.install()
    assert page.goto(url).status == 200
    assert page.locator(".hero small").inner_text().lower() == "master benny’s training hall"
    assert "I’m Master Benny" in page.inner_text("main")
    page.evaluate("localStorage.setItem('strength_conditioning_v1','unchanged')")

    def click(action):
        page.locator(f'[data-do="{action}"]').first.click()

    def fits():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    for width in [320, 390, 768, 1280]:
        page.set_viewport_size({"width": width, "height": 844})
        fits()
    page.set_viewport_size({"width": 390, "height": 844})
    click("settings")
    page.select_option("#rest", "45")
    click("close")
    for day, count in enumerate([15, 18, 18]):
        click(f"view-{day}")
        fits()
        click("start-3")
        for i in range(count + 1):
            exercise = page.evaluate("step()")
            fits()
            assert page.locator(".move").evaluate("async img => {await img.decode();return img.naturalWidth>0}")
            assert "youtube.com/results" in page.locator("main a").get_attribute("href")
            if i == day == 0:
                page.fill("#weight", "15")
                page.fill("#reps", "11")
                click("home")
                click("keep-home")
                page.reload()
                click("resume")
                assert page.input_value("#reps") == "11"
            if exercise["id"] in (9, 15):
                click("toggle")
                page.clock.fast_forward(3000)
                click("toggle")
                paused = page.inner_text("#countdown")
                page.clock.fast_forward(2500)
                assert page.inner_text("#countdown") == paused
                click("reset")
                click("toggle")
                page.clock.fast_forward(1201000 if i == count else 26000)
                assert page.inner_text("#countdown") == "00:00"
            click("finish")
            if i == count:
                assert exercise["id"] == 15
                break
            rest = page.locator("[data-do=skip]").count()
            if exercise["id"] in (7, 12) or exercise["side"] == "Left":
                assert not rest
                if exercise["side"]:
                    assert page.evaluate("step().side") == "Right"
                else:
                    assert page.evaluate("step().id") == exercise["id"]+1
            else:
                assert rest
                if i == day == 0:
                    click("toggle")
                    click("add")
                    click("more")
                    assert page.inner_text("#countdown") == "01:30"
                    click("reset")
                    page.reload()
                    page.clock.fast_forward(46000)
                    assert page.input_value("#weight") == "15"
                else:
                    click("skip")
        assert "Well done" in page.inner_text("main")
        click("home")
    page.reload()
    assert page.input_value("#week") == "2"
    click("history")
    fits()
    assert page.locator("details").count() == 3
    assert "15 lb" in page.inner_text("main")
    assert page.evaluate("localStorage.strength_conditioning_v1") == "unchanged"
    click("settings")
    with page.expect_download() as download:
        click("backup")
    backup = download.value.path()
    page.evaluate("localStorage.removeItem('lina_workouts_v1')")
    page.reload()
    click("settings")
    page.set_input_files("#restore", str(backup))
    page.wait_for_selector("dialog", state="hidden")
    click("history")
    assert page.locator("details").count() == 3
    assert page.evaluate("localStorage.strength_conditioning_v1") == "unchanged"
    click("home")
    click("view-0")
    click("start-2")
    assert page.evaluate("steps().length") == 11
    page.go_back()
    click("close")
    assert page.locator("#reps").is_visible()
    click("finish")
    click("history")
    click("discard-history")
    assert page.locator("details").count() == 3
    page.reload()
    assert not page.locator('[data-do="resume"]').count()
    click("view-1")
    click("start-3")
    click("home")
    click("keep-home")
    click("end")
    assert page.evaluate("state.logs.length") == 3
    click("settings")
    click("resetall")
    click("close")
    assert page.evaluate("state.logs.length") == 3
    click("view-2")
    click("start-3")
    page.goto(url+"?reset=lina")
    click("erase")
    click("close")
    page.reload()
    assert page.evaluate("state") == dict(week=1,logs=[],rest=60,sound=True,session=None)
    assert page.evaluate("localStorage.strength_conditioning_v1") == "unchanged"
    assert not errors, errors
    browser.close()
    print("Lina passed")
