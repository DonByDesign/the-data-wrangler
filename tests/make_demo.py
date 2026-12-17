"""Builds frontend/demo.json (fictional learners) by running the real API against the fake database.
Run: python tests/make_demo.py   (needs nothing but Python)"""
import os, sys, time, json, random, zlib, subprocess, urllib.request
SP = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(SP, "..")
API_PORT, PG = 8144, 9001
def sa_id(yy, mm, dd, seq):
    base = f"{yy:02d}{mm:02d}{dd:02d}{seq:04d}08"
    odd = sum(int(d) for d in base[0::2]); ev = 0
    for d in base[1::2]:
        x = int(d) * 2; ev += x if x < 10 else x - 9
    return base + str((10 - (odd + ev) % 10) % 10)
def call(method, path, token=None, body=None, raw=None, ctype="application/json"):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    h = {"Content-Type": ctype}
    if token: h["X-Wrangler-Token"] = token
    r = urllib.request.Request(f"http://127.0.0.1:{API_PORT}/api/v1{path}", data=data, headers=h, method=method)
    return json.loads(urllib.request.urlopen(r).read())
def mp(content):
    b = "XB"; return (f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="x.csv"\r\nContent-Type: text/csv\r\n\r\n'.encode() + content + f"\r\n--{b}--\r\n".encode(), f"multipart/form-data; boundary={b}")
FIRST = ["Thandi", "Sipho", "Lerato", "Jan", "Zinhle", "Pieter", "Naledi", "Tebogo", "Ayesha", "Kabelo", "Anele", "Ruan", "Palesa", "Mpho", "Fatima", "Sizwe", "Karabo", "Lindiwe", "Ethan", "Nomsa", "Bongani", "Chantel", "Thabo", "Amahle", "Dineo", "Johan", "Refilwe", "Sandile", "Mia", "Lwazi", "Keabetswe", "Aphiwe", "Tshepo", "Busisiwe"]
LAST = ["Nkosi", "Dlamini", "Mokoena", "Botha", "Cele", "van der Merwe", "Molefe", "Khumalo", "Naidoo", "Sithole", "Mahlangu", "Pretorius", "Maseko", "Zulu", "Patel", "Mthembu", "Radebe", "Ndlovu", "Smith", "Mabaso", "Tshabalala", "Jacobs", "Mohlala", "Ngcobo", "Motaung", "du Plessis", "Letsoalo", "Mazibuko", "Williams", "Dube", "Seboko", "Hadebe", "Maluleke", "Zwane"]
SUBJ = ["Mathematics", "English HL", "Life Sciences", "Geography", "Life Orientation"]
# (marks per term, attendance per term)
P = {"critical": [([34, 31, 30], [.66, .64, .62])] * 2, "chronic_failing": [([44, 42, 41], [.95, .93, .94])] * 3,
     "chronic_absent": [([68, 66, 70], [.74, .70, .68])] * 3, "new_concern": [([64, 66, 44], [.93, .94, .78])] * 2,
     "declining": [([78, 72, 58], [.96, .95, .93])] * 3, "improving": [([40, 44, 63], [.80, .88, .94])] * 3,
     "watch": [([53, 54, 52], [.88, .86, .87])] * 2}
order = [k for k, v in P.items() for _ in v]
order += ["on_track"] * (34 - len(order))
random.seed(7)
learners = []
for i, kind in enumerate(order):
    marks, att = P.get(kind, [([random.randint(62, 86)] * 3, [round(random.uniform(.93, .99), 2)] * 3)])[0]
    grade = 8 + i % 5
    learners.append((sa_id(8 + i % 9, 1 + i % 12, 1 + (i * 3) % 27, 100 + i), FIRST[i], LAST[i], grade, marks, att))
env = dict(os.environ, SUPABASE_URL=f"http://127.0.0.1:{PG}", SUPABASE_KEY="k", PORT=str(API_PORT), PG_PORT=str(PG), GEMINI_API_KEY="")
procs = [subprocess.Popen([sys.executable, os.path.join(SP, "fake_pg.py")], env=env),
         subprocess.Popen([sys.executable, os.path.join(ROOT, "app", "main.py")], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)]
time.sleep(1.5)
try:
    tok = call("POST", "/register", body={"school_name": "Demo Secondary School"})["token"]
    for t in (1, 2, 3):
        rows = []
        for lid, f, l, g, marks, att in learners:
            for sub, off in zip(SUBJ, (0, 3, -2, 2, 5)):
                m = max(5, min(98, marks[t - 1] + off + (zlib.crc32(f'{lid}{sub}{t}'.encode()) % 5 - 2)))
                rows.append(f"{lid},{f},{l},{g},{sub},{m},{att[t - 1]}")
        b, ct = mp("\n".join(rows).encode())
        call("POST", f"/ingest?year=2026&term={t}", tok, raw=b, ctype=ct)
    ids = {k: [x[0] for x, kk in zip(learners, order) if kk == k] for k in set(order)}
    call("POST", "/interventions", tok, body={"id_number": ids["critical"][0], "category": "Referral", "title": "Case plan: marks and attendance", "notes": "Principal: parent meeting booked. SBST referral submitted.", "due_date": "2026-12-15"})
    call("POST", "/interventions", tok, body={"id_number": ids["chronic_failing"][0], "category": "Academic", "title": "Maths catch-up lessons", "notes": "Tuesday and Thursday afternoons with the HOD.", "due_date": "2026-12-12"})
    call("POST", "/interventions", tok, body={"id_number": ids["chronic_absent"][0], "category": "Attendance", "title": "Attendance plan", "notes": "Parent contacted. Transport problem. Agreed a lift club.", "due_date": "2026-12-10"})
    out = {"school_name": "Demo Secondary School", "summary": {}, "interventions": call("GET", "/interventions", tok)}
    for t in (1, 2, 3):
        out["summary"][f"2026-{t}"] = call("GET", f"/analytics/summary?year=2026&term={t}", tok)
    out["report"] = call("GET", "/report?year=2026&term=3", tok)
    path = os.path.join(ROOT, "frontend", "demo.json")
    json.dump(out, open(path, "w"), separators=(",", ":"))
    c = out["summary"]["2026-3"]["learner_status"]["counts"]
    print("wrote", path, os.path.getsize(path), "bytes; term 3 status counts:", c)
finally:
    for p in procs: p.terminate()
