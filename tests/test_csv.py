"""CSV layouts: long (original), long with header, and wide (one column per subject)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.update(SUPABASE_URL="http://unused.invalid", SUPABASE_KEY="test")
sys.path.insert(0, ROOT)
from app import main as m

def sa_id(n):
    base = f"100304{n:04d}08"
    ev = sum(x if x < 10 else x - 9 for x in (int(d) * 2 for d in base[1::2]))
    return base + str((10 - (sum(map(int, base[0::2])) + ev) % 10) % 10)

fails = []
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name, "" if ok else extra)
    if not ok:
        fails.append(name)

def run(text):
    return m.validate_rows(m.read_csv_rows(text))

wide = "ID Number,First Name,Last Name,Grade,Mathematics,Life Sciences,English Home Language,Attendance\n"
wide += "".join(f"{sa_id(i)},A{i},B{i},10,{50+i},60,70,0.9\n" for i in range(12))
r, e, layout = run(wide)
check("12 learners x 3 subjects = 36 records", len(r) == 36 and not e, (len(r), e))
check("layout reported", layout == {"format": "wide", "learners": 12, "subjects": ["Mathematics", "Life Sciences", "English Home Language"]}, layout)
check("values land in the right fields", r[0]["subject"] == "Mathematics" and r[0]["sba_mark"] == 50 and r[0]["attendance_rate"] == 0.9, r[0])

r, e, _ = run(f"Surname;Name;ID No;Grade;Maths;LO;Attendance %\nB;A;{sa_id(1)};10;55%;;92\n")
check("semicolons, aliases, any column order, percentages, blank subject", not e and len(r) == 1 and r[0]["first_name"] == "A" and r[0]["attendance_rate"] == 0.92, (r, e))

r, e, _ = run(f"ID,First Name,Last Name,Grade,English,Attendance\n{sa_id(1)},A,B,10,55,0.9\n")
check("ambiguous 'English' is refused, not guessed", not r and "English" in e[0]["error"], e)

r, e, _ = run("ID,First Name,Last Name,Grade,Maths,Accounting,Attendance\n123,A,B,10,55,60,0.9\n")
check("a bad ID is reported once, with the file line", len(e) == 1 and e[0]["error"].startswith("Row 2:"), e)

r, e, _ = run(f"ID,First Name,Last Name,Grade,Maths,Accounting,Attendance\n{sa_id(1)},A,B,10,155,60,0.9\n")
check("bad mark names the subject and keeps the good one", len(r) == 1 and "Mathematics" in e[0]["error"], (r, e))

long_row = f"{sa_id(1)},A,B,10,Mathematics,55,0.9\n"
r, e, layout = run(long_row)
check("original 7-column file unchanged", len(r) == 1 and not e and layout is None, e)
r, e, _ = run("ID number,First name,Last name,Grade,Subject,SBA mark,Attendance\n" + long_row)
check("header row is no longer counted as an error", len(r) == 1 and not e, e)
r, e, _ = run(f"{sa_id(1)},A,B,10,Mathematics,55\n")
check("short row still reported", e[0]["error"] == "Row 1: Expected 7 columns, got 6", e)

print("FAILED: %s" % fails if fails else "ALL PASSED")
sys.exit(1 if fails else 0)
