"""Unit tests for the learner status engine (no network)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app"))
import main as m
fails = []
def check(n, c, x=""):
    print(("PASS " if c else "FAIL ") + n + (f" {x}" if not c else ""))
    if not c: fails.append(n)
def rows(lid, y, t, marks, att, grade=11):
    return [{"id_number": lid, "subject": f"S{i}", "grade": grade, "sba_mark": mk, "attendance_rate": att, "year": y, "term": t}
            for i, mk in enumerate(marks)]
H = []
# A: failing + absent in 3 terms -> critical ; B: failing 2 terms, good attendance -> chronic_failing
# C: absent 2 terms, good marks -> chronic_absent ; D: fine -> on_track ; E: drops 20 pts -> declining
# F: failed t1, ok t2 -> improving ; G: first-term failing only -> new_concern
for t in (1, 2, 3):
    H += rows("A", 2026, t, [30, 35, 28], 0.6)
    H += rows("B", 2026, t, [40, 42, 38], 0.95)
    H += rows("C", 2026, t, [70, 72, 75], 0.7 if t > 1 else 0.6)
    H += rows("D", 2026, t, [70, 72, 75], 0.95)
H += rows("E", 2026, 2, [75, 75, 75], 0.95) + rows("E", 2026, 3, [55, 55, 55], 0.95)
H += rows("F", 2026, 2, [40, 40, 40], 0.95) + rows("F", 2026, 3, [60, 60, 60], 0.95)
H += rows("G", 2026, 3, [30, 35, 41], 0.9)
s = m.build_summary(H, 2026, 3, names={"A": "Ann"}, interventions=[])
st = {x["id_number"]: x for x in s["roster"]}
check("critical", st["A"]["status"] == "critical", st["A"]["status"])
check("chronic failing", st["B"]["status"] == "chronic_failing", st["B"]["status"])
check("chronic absent", st["C"]["status"] == "chronic_absent", st["C"]["status"])
check("on track", st["D"]["status"] == "on_track")
check("declining", st["E"]["status"] == "declining", st["E"]["status"])
check("improving", st["F"]["status"] == "improving", st["F"]["status"])
check("new concern single term", st["G"]["status"] == "new_concern", st["G"]["status"])
check("roster ordered worst first", s["roster"][0]["status"] == "critical")
check("evidence + steps present", st["A"]["evidence"] and len(st["A"]["next_steps"]) >= 4 and st["A"]["name"] == "Ann")
check("trail has 3 terms", len(st["A"]["trail"]) == 3)
check("recs lead with learners", s["learner_status"]["counts"]["critical"] == 1 and m.rule_recommendations(s)[0]["status"] == "critical")
check("aggregate metrics have no ids", "A" not in str(m.anonymised_metrics(s).get("learner_status_counts", {}).keys()) and "Ann" not in str(m.anonymised_metrics(s)))
# user's own CSV shape: two healthy learners, one term
H2 = rows("T", 2026, 4, [74, 79, 76], 0.92) + rows("L", 2026, 4, [81, 85, 84], 0.95)
s2 = m.build_summary(H2, 2026, 4)
check("healthy learners on track, no alarm", [x["status"] for x in s2["roster"]] == ["on_track"] * 2 and s2["recommendations" if "recommendations" in s2 else "learners"] is not None)
check("promotion flag", "promotion" in m.learner_status("P", {(2026, 3): rows("P", 2026, 3, [35, 32, 31, 30, 33, 45], 0.95, 12)}, (2026, 3))["flags"])
# early warning: passing now, falling steadily -> projected to fail next term
HE = rows("W", 2026, 1, [68, 66, 67], 0.95) + rows("W", 2026, 2, [60, 58, 59], 0.94) + rows("W", 2026, 3, [53, 52, 52], 0.93)
HE += rows("S", 2026, 1, [70, 72, 71], 0.95) + rows("S", 2026, 2, [71, 72, 72], 0.95) + rows("S", 2026, 3, [72, 73, 73], 0.95)
se = m.build_summary(HE, 2026, 3)
ew = {x["id_number"]: x for x in se["roster"]}
check("early warning flagged for falling learner", ew["W"]["early_warning"] and ew["W"]["projection"]["will_fail"] and ew["W"]["projection"]["next_label"] == "2026 T4", str(ew["W"]["projection"]))
check("steady learner not flagged", not ew["S"]["early_warning"])
check("early warning counted and recommended", se["learner_status"]["early_warning"] == 1 and any(r.get("status") == "early_warning" for r in m.rule_recommendations(se)))
check("one term gives no projection", m.learner_status("Q", {(2026, 3): rows("Q", 2026, 3, [60, 60, 60], 0.9)}, (2026, 3))["projection"] is None)
check("term 4 rolls to next year", m.next_period_label(2026, 4) == "2027 T1")
check("early warning text is hedged", "not a certainty" in " ".join(ew["W"]["evidence"]))
print("FAILED:", fails) if fails else print("ALL OK")
sys.exit(1 if fails else 0)
