"""Security behaviour: trusted-proxy client IP, fail-closed startup, clean SIGTERM, response headers."""
import os, signal, subprocess, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.update(SUPABASE_URL="http://127.0.0.1:1", SUPABASE_KEY="test")
sys.path.insert(0, ROOT)
from app import main as m

fails = []
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name, extra if not ok else "")
    if not ok:
        fails.append(name)

check("no header uses the peer address", m.client_ip(None, "10.0.0.9", 1) == "10.0.0.9")
check("default keeps previous behaviour", m.client_ip("1.1.1.1, 2.2.2.2", "p", 0) == "1.1.1.1")
check("spoofed first entry ignored with one trusted proxy", m.client_ip("6.6.6.6, 2.2.2.2", "p", 1) == "2.2.2.2")
check("two trusted proxies", m.client_ip("6.6.6.6, 2.2.2.2, 3.3.3.3", "p", 2) == "2.2.2.2")
check("short header falls back to peer", m.client_ip("6.6.6.6", "p", 3) == "p")

env = {k: v for k, v in os.environ.items() if not k.startswith("SUPABASE")}
r = subprocess.run([sys.executable, os.path.join(ROOT, "app", "main.py")], env=env, capture_output=True, text=True, timeout=20)
check("refuses to start without secrets", r.returncode != 0 and "Missing environment variables" in r.stderr)

srv = subprocess.Popen([sys.executable, os.path.join(ROOT, "app", "main.py")], env=dict(os.environ, PORT="8791"),
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    headers = None
    for _ in range(50):
        try:
            with opener.open("http://127.0.0.1:8791/api/v1/health", timeout=2) as res:
                headers = res.headers
            break
        except OSError:
            time.sleep(0.2)
    check("health answers", headers is not None)
    for h in ("Strict-Transport-Security", "X-Frame-Options", "Content-Security-Policy", "Referrer-Policy"):
        check("header " + h, headers is not None and headers.get(h) is not None)
    srv.send_signal(signal.SIGTERM)
    check("SIGTERM exits cleanly", srv.wait(timeout=10) == 0, str(srv.returncode))
finally:
    if srv.poll() is None:
        srv.kill()
print("FAILED: %s" % fails if fails else "ALL PASSED")
sys.exit(1 if fails else 0)
