"""Browser end-to-end: header-less CSV upload, commit, multi-term Insights. Needs playwright."""
import os, sys, time, subprocess, json, urllib.request, tempfile
SP = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(SP, "..")
sys.argv = sys.argv[:1]
from playwright.sync_api import sync_playwright
API_PORT, PG, WEB = 8133, 9001, 8233
OUT = os.environ.get("SHOTS", "/tmp/shots")
def sa_id(yy, mm, dd, seq):
    base = f"{yy:02d}{mm:02d}{dd:02d}{seq:04d}08"
    odd = sum(int(d) for d in base[0::2]); ev = 0
    for d in base[1::2]:
        x = int(d) * 2; ev += x if x < 10 else x - 9
    return base + str((10 - (odd + ev) % 10) % 10)
def post(path, token, body, ctype, params=""):
    r = urllib.request.Request(f"http://127.0.0.1:{API_PORT}/api/v1{path}{params}", data=body, headers={"Content-Type": ctype, "X-Wrangler-Token": token}, method="POST")
    return json.loads(urllib.request.urlopen(r).read())
def mp(content):
    b = "XB"; return (f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="x.csv"\r\nContent-Type: text/csv\r\n\r\n'.encode() + content + f"\r\n--{b}--\r\n".encode(), f"multipart/form-data; boundary={b}")
env = dict(os.environ, SUPABASE_URL=f"http://127.0.0.1:{PG}", SUPABASE_KEY="k", PORT=str(API_PORT), PG_PORT=str(PG))
procs = [subprocess.Popen([sys.executable, os.path.join(SP, "fake_pg.py")], env=env),
         subprocess.Popen([sys.executable, os.path.join(ROOT, "app", "main.py")], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT),
         subprocess.Popen([sys.executable, "-m", "http.server", str(WEB), "-d", os.path.join(ROOT, "frontend")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)]
time.sleep(1.5)
fails = []
def check(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: fails.append(n)
try:
    reg = json.loads(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{API_PORT}/api/v1/register", data=json.dumps({"school_name": "Demo High"}).encode(), headers={"Content-Type": "application/json"}, method="POST")).read())
    TOK = reg["token"]
    A, B, C, D, E = sa_id(9, 3, 4, 1), sa_id(9, 5, 6, 2), sa_id(10, 7, 8, 3), sa_id(10, 9, 10, 4), sa_id(10, 1, 2, 5)
    def term(t):
        rows = []
        for lid, f, l, mk, att in [(A, "Thandi", "Nkosi", [28, 33, 35], 0.62), (B, "Sipho", "Dlamini", [38, 42, 44], 0.94),
                                   (C, "Lerato", "Mokoena", [72, 70, 75], 0.68 if t > 1 else 0.6), (D, "Jan", "Botha", [70, 66, 72], 0.96),
                                   (E, "Zinhle", "Cele", [75, 72, 74] if t < 3 else [52, 50, 49], 0.95)]:
            for sub, m in zip(["Mathematics", "Life Sciences", "English HL"], mk):
                rows.append(f"{lid},{f},{l},11,{sub},{m},{att}")
        return "\n".join(rows).encode()
    for t in (1, 2, 3):
        b, ct = mp(term(t)); post("/ingest", TOK, b, ct, f"?year=2026&term={t}")
    with sync_playwright() as p:
        br = p.chromium.launch(); ctx = br.new_context(bypass_csp=True, viewport={"width": 1280, "height": 900}, device_scale_factor=1)
        ctx.add_init_script(f"window.DW_API_URL='http://127.0.0.1:{API_PORT}/api/v1'")
        pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f"http://127.0.0.1:{WEB}/index.html"); pg.wait_for_timeout(600)
        pg.click("#navBtn"); pg.fill("#tokenInput", TOK); pg.click("#loginBtn"); pg.wait_for_timeout(1200)
        # 1. user's own header-less file, named by term
        csvp = os.path.join(tempfile.gettempdir(), "term4_2026_subject_marks_valid.csv")
        open(csvp, "w").write("0803145124084,Thabo,Mokoena,12,Technical Mathematics,74,0.92\n0803145124084,Thabo,Mokoena,12,Computer Applications Technology,79,0.92\n0803145124084,Thabo,Mokoena,12,Information Technology,76,0.92\n0809220481083,Lerato,van der Merwe,12,Technical Mathematics,81,0.95\n0809220481083,Lerato,van der Merwe,12,Computer Applications Technology,85,0.95\n0809220481083,Lerato,van der Merwe,12,Information Technology,84,0.95\n")
        pg.set_input_files("#fileInput", csvp); pg.wait_for_selector("#commitBtn", timeout=15000)
        check("term/year taken from file name", pg.eval_on_selector("#termSel", "e=>e.value") == "4" and pg.eval_on_selector("#yearSel", "e=>e.value") == "2026")
        check("no false header/duplicate issues for header-less file", pg.locator(".issue").count() == 0 and "dup" not in pg.content().split("donut")[0][-0:])
        pg.screenshot(path=f"{OUT}/1_upload_results.png")
        check("preview shows synthetic header", "SBA mark" in pg.content())
        # 2. insights multi-term (term 3 snapshot)
        pg.click('[data-ws="insights"]'); pg.wait_for_selector(".st-tiles", timeout=15000); pg.wait_for_timeout(500)
        txt = pg.inner_text("#insightsPanel")
        check("status tiles present", "Chronically failing" in txt or "Failing and absent" in txt)
        check("action plan leads with learners", "Action plan for the admin" in txt and "failing and missing school" in txt)
        pg.wait_for_timeout(7500); pg.screenshot(path=f"{OUT}/2_insights_top.png", full_page=False)
        # open first learner
        pg.wait_for_timeout(300)
        t2 = pg.inner_text("#rosterCard")
        check("evidence + next steps visible", "Why" in t2 and "What to do" in t2 and "Parent" in t2 or "parent" in t2)
        pg.locator("#rosterCard").screenshot(path=f"{OUT}/3_learner_detail.png")
        pg.click('[data-stfilter="chronic_absent"]'); pg.wait_for_timeout(300)
        check("filter by status", "Mokoena" in pg.inner_text("#rosterCard") and "Nkosi" not in pg.inner_text("#rosterCard"))
        pg.click('[data-stfilter="chronic_absent"]'); pg.wait_for_timeout(200)
        # 3. add support from learner
        pg.click("[data-sup2] >> nth=0"); pg.wait_for_timeout(300)
        check("support modal prefilled", len(pg.input_value("#ivNotes")) > 20)
        pg.screenshot(path=f"{OUT}/4_support_modal.png")
        pg.click("#ivSave"); pg.wait_for_timeout(1200)
        check("intervention saved (no 'not in your data' error)", "not in your school" not in pg.content())
        # mobile
        m = br.new_context(bypass_csp=True, viewport={"width": 390, "height": 844}, device_scale_factor=2); m.add_init_script(f"window.DW_API_URL='http://127.0.0.1:{API_PORT}/api/v1'")
        mp_ = m.new_page(); mp_.goto(f"http://127.0.0.1:{WEB}/index.html"); mp_.click("#navBtn"); mp_.fill("#tokenInput", TOK); mp_.click("#loginBtn"); mp_.wait_for_timeout(1200)
        mp_.click('[data-ws="insights"]'); mp_.wait_for_selector(".st-tiles"); mp_.wait_for_timeout(500)
        check("no horizontal overflow on phone", mp_.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
        mp_.wait_for_timeout(7500); mp_.screenshot(path=f"{OUT}/5_phone.png")
        # waking the server + duplicate school name
        w = br.new_context(bypass_csp=True, viewport={"width": 1000, "height": 800}); w.add_init_script(f"window.DW_API_URL='http://127.0.0.1:{API_PORT}/api/v1'")
        cnt = {"n": 0}
        def health(route):
            cnt["n"] += 1
            route.abort() if cnt["n"] <= 2 else route.continue_()
        w.route("**/api/v1/health", health)
        wp = w.new_page(); wp.goto(f"http://127.0.0.1:{WEB}/index.html"); wp.click("#navBtn"); wp.wait_for_timeout(800)
        check("shows waking message while server is asleep", "Waking up the server" in wp.inner_text("#loginModal"))
        wp.wait_for_function("!document.querySelector('#loginModal [data-srv]').textContent", timeout=20000)
        check("message disappears once server answers", True)
        wp.evaluate("openRegister()"); wp.fill("#schoolNameInput", "  demo   HIGH "); wp.click("#registerBtn"); wp.wait_for_timeout(1200)
        check("duplicate school name shows inline message", "already registered" in wp.inner_text("#regNameErr") and wp.is_visible("#regNameErr"))
        wp.screenshot(path=f"{OUT}/6_duplicate_name.png")
        check("no page errors", not errs)
        if errs: print(errs)
        br.close()
finally:
    for p_ in procs: p_.terminate()
print("FAILED:", fails) if fails else print("ALL OK"); sys.exit(1 if fails else 0)
