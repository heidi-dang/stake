"""Real browser smoke tests for desktop and mobile viewport emulations."""
import json
import os
import threading
import time
from unittest.mock import patch
from core.research_service import execute as real_execute
import subprocess
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from werkzeug.security import generate_password_hash
from werkzeug.serving import make_server
from the_gork_v2 import create_app

os.environ["GORK_USERNAME"] = "browser-test-user"
os.environ["GORK_PASSWORD_HASH"] = generate_password_hash("browser-test-only")
research_dir = tempfile.TemporaryDirectory()
os.environ['GORK_RESEARCH_DB'] = str(Path(research_dir.name)/'research.sqlite')
session_offset = 0
hold_job = threading.Event()

def controlled_execute(config, *, checkpoint=None):
    # Test-only gate ensures the browser can exercise a real cooperative checkpoint.
    while hold_job.is_set():
        checkpoint(0)
        time.sleep(.01)
    return real_execute(config, checkpoint=checkpoint)

app = create_app(session_clock=lambda: time.monotonic()+session_offset)

def exercise(browser, options, mobile=False, profile='default'):
    evidence = Path('browser-evidence') / profile
    evidence.mkdir(parents=True, exist_ok=True)
    context = browser.new_context(accept_downloads=True, ignore_https_errors=True, **options)
    page = context.new_page()
    errors, off_origin = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    origin = f"https://127.0.0.1:{server.server_port}"
    page.on("request", lambda req: off_origin.append(req.url) if not req.url.startswith(origin + "/") else None)
    page.goto(origin)
    expect(page.get_by_role("heading", name="Welcome to GORK.")).to_be_visible()
    page.get_by_label("Local username").fill("browser-test-user")
    page.get_by_label("Local password").fill("browser-test-only")
    page.get_by_role("button", name="Sign in", exact=True).click()
    expect(page.get_by_role("heading", name="Research overview")).to_be_visible()
    expect(page.get_by_text("Offline only", exact=True)).to_be_visible()

    def capture(name):
        page.screenshot(path=str(evidence / (name + ".png")), full_page=True)

    def check_overflow():
        diagnostics=page.evaluate("""() => ({width: innerWidth, scroll: document.documentElement.scrollWidth,
          elements: [...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right>innerWidth+1).slice(0,10).map(e=>({tag:e.tagName,id:e.id,className:String(e.className).slice(0,100)}))})""")
        if diagnostics["scroll"] > diagnostics["width"] + 1:
            capture("overflow-failure")
            raise AssertionError(f"{page.url} {diagnostics}")

    def nav(name):
        page.locator("#mobilenav" if mobile else "#desktopnav").get_by_role("button",name=name,exact=True).click()

    check_overflow()
    capture("overview")
    nav("Simulation")
    page.get_by_role("button",name="Run Legendary").click()
    expect(page.get_by_text("Cap violations",exact=True)).to_be_visible(timeout=15000)
    expect(page.locator("#lossChart")).to_be_visible()
    expect(page.locator("#drawChart")).to_be_visible()
    check_overflow()
    capture("simulation")
    with page.expect_download() as download:
        page.get_by_role("button",name="Export latest report").click()
    report=json.loads(Path(download.value.path()).read_text())
    assert report["loss_cap_violations"]==0
    assert len(report["drawdown_samples"])==100
    assert report["mode"]=="synthetic_offline"
    nav("Fairness")
    page.get_by_role("button",name="Load synthetic fixture").click()
    page.get_by_role("button",name="Compare record").click()
    expect(page.get_by_role("heading",name="experimental match")).to_be_visible()
    page.get_by_role("button",name="Load synthetic fixture").click()
    page.get_by_label("Recorded roll × 100").fill("10000")
    page.get_by_role("button",name="Compare record").click()
    expect(page.get_by_role("heading",name="roll mismatch")).to_be_visible()
    check_overflow()
    capture("fairness")
    nav("History")
    expect(page.get_by_role("row").filter(has_text="Legendary fixed study")).to_be_visible()
    page.get_by_role("button",name="Integrity",exact=True).click()
    expect(page.get_by_role("row").filter(has_text="Legendary fixed study")).to_have_count(0)
    page.get_by_label("Search records").fill("not-a-record")
    expect(page.get_by_text("No matching records.")).to_be_visible()
    check_overflow()
    capture("history")
    nav("More" if mobile else "Settings")
    page.get_by_role("button",name="Light",exact=True).click()
    expect(page.locator("html")).to_have_attribute("data-theme","light")
    page.get_by_role("button",name="Dark",exact=True).click()
    expect(page.locator("html")).to_have_attribute("data-theme","dark")
    check_overflow()
    capture("settings")
    page.get_by_role("button",name="Open research dashboard").click()
    expect(page.get_by_role("heading",name="Legendary V3 research",exact=True).first).to_be_visible()
    page.get_by_role("button",name="Submit experiment").click()
    expect(page.get_by_text("Verified experiment:", exact=False)).to_be_visible(timeout=15000)
    page.get_by_role("button",name="Refresh saved history").click()
    expect(page.locator("#v4-selected option").first).to_have_count(1)
    page.get_by_role("button",name="Analyse selected experiment").click()
    expect(page.get_by_text('"accounting_verified": true', exact=False)).to_be_visible(timeout=15000)
    check_overflow()
    expect(page.locator("#v4-balance-chart")).to_be_visible()
    expect(page.locator("#v4-drawdown-chart")).to_be_visible()
    page.locator("#v4-point").focus()
    page.locator("#v4-point").press("End")
    final_event=page.locator("#v4-point").get_attribute("max")
    expect(page.locator("#v4-point-summary")).to_contain_text("Event "+final_event+" ·")
    page.get_by_role("button",name="Zoom in",exact=True).click()
    page.get_by_role("button",name="Reset zoom",exact=True).click()
    expect(page.locator("#v4-point")).to_have_attribute("min","0")
    with page.expect_download() as verified_download:
        page.get_by_role("button",name="Export verified data",exact=True).click()
    verified=json.loads(Path(verified_download.value.path()).read_text())
    result=verified["experiment"]["result"]
    values=[int(p["value"]) for p in result["equity_curve"]]
    assert max(values)==int(result["peak_balance"])
    assert len(values)==result["wins"]+result["losses"]+1
    assert values[-1]==int(result["final_balance"])
    check_overflow()
    page.get_by_role("button",name="Refresh job journal").click()
    expect(page.locator("#v4-job-selected option").first).to_contain_text("complete")
    capture("v4-verified-research")
    page.get_by_role("button",name="Release finished job").click()
    expect(page.get_by_text("No active job", exact=True)).to_be_visible()
    page.get_by_role("button",name="Run fixed research").click()
    expect(page.get_by_role("button",name="Export research")).to_be_visible(timeout=15000)
    with page.expect_download() as research_download:
        page.get_by_role("button",name="Export research").click()
    assert json.loads(Path(research_download.value.path()).read_text())["result"]["events"]==10000
    check_overflow()
    nav("More" if mobile else "Settings")
    if mobile:
        page.locator("#view").get_by_role("button",name="Analysts",exact=True).click()
    else:
        nav("Analysts")
    page.get_by_role("button",name="Generate analysis").click()
    expect(page.locator("#analyst-editor")).not_to_have_value("",timeout=15000)
    page.locator("#analyst-editor").fill("Edited research")
    page.get_by_role("button",name="Save version").click()
    page.get_by_role("button",name="Clear editor").click()
    page.get_by_role("button",name="Restore version 1").click()
    expect(page.locator("#analyst-editor")).to_have_value("Edited research")
    check_overflow()
    capture("analysts")
    if mobile:
        nav("More")
        page.locator("#view").get_by_role("button",name="Audit centre",exact=True).click()
    else:
        nav("Audit centre")
    expect(page.get_by_role("heading",name="Audit centre",exact=True)).to_be_visible()
    check_overflow()
    capture("audit")
    nav("More" if mobile else "Settings")
    page.locator("#view").get_by_role("button",name="Research Studio",exact=True).click()
    expect(page.get_by_role("heading",name="Quick Simulation")).to_be_visible()
    page.get_by_label("Number of simulated events").fill("100")
    page.get_by_role("button",name="Start",exact=True).click()
    expect(page.locator("#studio-status")).to_contain_text("complete",timeout=15000)
    expect(page.locator("#v4-balance-chart")).to_be_visible(timeout=15000)
    with page.expect_download() as studio_download:
        page.get_by_role("button",name="Export experiment").click()
    studio=json.loads(Path(studio_download.value.path()).read_text())
    trace=studio["experiment"]["result"]
    assert studio["experiment"]["config"]["bets_to_simulate"]==100
    assert len(trace["equity_curve"])==trace["wins"]+trace["losses"]+1
    assert trace["equity_curve"][0]["value"]==trace["starting_balance"]
    assert trace["equity_curve"][-1]["value"]==trace["final_balance"]
    assert studio["report"]["accounting_verified"] and studio["report"]["limits_verified"]
    check_overflow()
    capture("studio")
    # Deterministic browser cancellation, using a test-only checkpoint gate.
    page.get_by_role("button",name="Release finished job").click()
    with patch("core.research_jobs.execute", side_effect=controlled_execute):
        hold_job.set()
        try:
            page.get_by_role("button",name="Start",exact=True).click()
            page.get_by_role("button",name="Cancel job").click()
            expect(page.locator("#studio-status")).to_contain_text("cancelled",timeout=15000)
            capture("studio-cancelled")
            page.get_by_role("button",name="Release finished job").click()
        finally:
            hold_job.clear()
    # A second local authentication revokes the first session server-side.
    replacement=browser.new_context(ignore_https_errors=True)
    try:
        response=replacement.request.post(origin+"/login",data={"username":"browser-test-user","password":"browser-test-only"})
        assert response.status==200
        nav("Simulation")
        page.get_by_role("button",name="Run Legendary").click()
        expect(page.get_by_role("heading",name="Welcome to GORK.")).to_be_visible(timeout=15000)
    finally:
        replacement.close()
    page.get_by_label("Local username").fill("browser-test-user")
    page.get_by_label("Local password").fill("browser-test-only")
    page.get_by_role("button",name="Sign in",exact=True).click()
    expect(page.get_by_role("heading",name="Research overview")).to_be_visible()
    # Advance only the injected server-side session clock, not the browser or OS.
    global session_offset
    session_offset = 901
    try:
        # An authenticated request must fail closed after the 900-second lifetime.
        nav("Simulation")
        page.get_by_role("button",name="Run Legendary").click()
        expect(page.get_by_role("heading",name="Welcome to GORK.")).to_be_visible(timeout=15000)
        capture("session-expired")
    finally:
        session_offset = 0
    page.get_by_label("Local username").fill("browser-test-user")
    page.get_by_label("Local password").fill("browser-test-only")
    page.get_by_role("button",name="Sign in",exact=True).click()
    expect(page.get_by_role("heading",name="Research overview")).to_be_visible()
    page.locator("#profile").click()
    expect(page.get_by_role("button",name="Sign out")).to_be_visible()
    page.get_by_role("button",name="Sign out").click()
    expect(page.get_by_role("heading",name="Welcome to GORK.")).to_be_visible()
    capture("signed-out")
    assert not errors, errors
    assert not off_origin, off_origin
    context.close()

if __name__=="__main__":
    certdir=tempfile.TemporaryDirectory()
    cert=Path(certdir.name)/"cert.pem"
    key=Path(certdir.name)/"key.pem"
    subprocess.run(["openssl","req","-x509","-newkey","rsa:2048","-nodes","-keyout",str(key),"-out",str(cert),"-days","1","-subj","/CN=localhost"],check=True,capture_output=True)
    server=make_server("127.0.0.1",0,app,threaded=True,ssl_context=(str(cert),str(key)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            profiles = {
                "desktop-chromium": ("chromium", {"viewport":{"width":1440,"height":900}}, False),
                "desktop-firefox": ("firefox", {"viewport":{"width":1440,"height":900}}, False),
                "desktop-webkit": ("webkit", {"viewport":{"width":1440,"height":900}}, False),
                "android": ("chromium", p.devices["Pixel 7"], True),
                "iphone": ("webkit", p.devices["iPhone 13"], True),
                "tablet": ("chromium", {"viewport":{"width":1024,"height":768},"has_touch":True}, False),
            }
            selected = os.environ.get("GORK_BROWSER_PROFILE")
            for profile in ([selected] if selected else ["desktop-chromium","android","iphone"]):
                engine, options, mobile = profiles[profile]
                browser = getattr(p, engine).launch()
                try:
                    exercise(browser, options, mobile=mobile, profile=profile)
                    print(f"{profile} passed", flush=True)
                finally:
                    browser.close()
    finally:
        server.shutdown()
        certdir.cleanup()
        research_dir.cleanup()
