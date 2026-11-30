"""Sprint health, impediments, dependencies, releases and method fit, all computed from the data."""
import statistics
from datetime import date, timedelta

AGED_IMPEDIMENT_DAYS = 5      # working days
BUFFER_DAYS = 10              # a dependency should land this many working days before its milestone


def workdays(a: date, b: date) -> int:
    """Working days from a to b, not counting a."""
    n, d = 0, a
    while d < b:
        d += timedelta(days=1)
        if d.weekday() < 5:
            n += 1
    return n


def minus_workdays(d: date, n: int) -> date:
    while n > 0:
        d -= timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def _pct(a, b):
    return round(100 * a / b) if b else 0


def percentile(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def squad_health(c):
    rows = []
    for sq in c.squads:
        sp = sorted((s for s in c.sprints if s.squad == sq.code), key=lambda s: s.number)
        last3 = sp[-3:]
        velocity = [s.completed for s in sp]
        bd = next(b for b in c.burndowns if b.squad == sq.code)
        ideal_now = round(bd.committed * (1 - c.current_day / c.sprint_days), 1)
        ideal_now = int(ideal_now) if ideal_now == int(ideal_now) else ideal_now
        remaining = bd.remaining[-1]
        gap = remaining - ideal_now
        if remaining > bd.remaining[0]:
            burn = "scope growing"
        elif gap <= 0.1 * bd.committed:
            burn = "on track"
        else:
            burn = "behind"
        ct = c.cycle_times[sq.code]
        rows.append({
            "squad": sq.code, "name": sq.name, "product": sq.product, "method": sq.method, "size": sq.size,
            "velocity": velocity, "velocity_avg": round(statistics.mean(velocity)),
            "velocity_cv": round(100 * statistics.pstdev(velocity) / statistics.mean(velocity)),
            "say_do": _pct(sum(s.completed for s in last3), sum(s.committed for s in last3)),
            "goals_met": [s.goal_met for s in sp], "goals_met_count": sum(s.goal_met for s in sp),
            "carry_over_pct": _pct(sum(s.carried_over for s in sp), sum(s.committed for s in sp)),
            "unplanned_pct": _pct(sum(s.unplanned for s in sp), sum(s.committed for s in sp)),
            "cycle_p50": percentile(ct, 0.5), "cycle_p85": percentile(ct, 0.85),
            "burndown": bd.remaining, "committed_now": bd.committed, "ideal_now": ideal_now,
            "remaining_now": remaining, "burn_status": burn,
            "goal_now": GOAL_NOW[sq.code],
        })
    return rows


GOAL_NOW = {
    "BW": "Cancellation flow ready for UAT",
    "MA": "Trip wallet sharing in beta",
    "CP": "Refund API v2 second endpoint",
    "PA": "Trip data endpoint in sandbox",
    "BO": "Refund automation rules in test",
}


def impediments_view(c):
    names = {s.code: s.name for s in c.squads}
    rows = []
    for i in c.impediments:
        end = i.resolved or c.as_of
        age = workdays(i.raised, end)
        rows.append({"id": i.id, "squad": i.squad, "squad_name": names[i.squad], "title": i.title,
                     "raised": str(i.raised), "owner": i.owner, "status": i.status,
                     "age": age, "aged": i.status == "open" and age > AGED_IMPEDIMENT_DAYS,
                     "resolved": str(i.resolved) if i.resolved else ""})
    rows.sort(key=lambda r: (r["status"] != "open", -r["age"]))
    resolved = [r["age"] for r in rows if r["status"] == "resolved"]
    return {"rows": rows, "open": sum(r["status"] == "open" for r in rows),
            "aged": sum(r["aged"] for r in rows),
            "avg_days_to_resolve": round(statistics.mean(resolved), 1) if resolved else 0}


def milestones_view(c):
    names = {s.code: s.name for s in c.squads}
    rows = []
    for m in c.milestones:
        deadline = minus_workdays(m.target, BUFFER_DAYS)
        reasons = []
        for d in m.dependencies:
            if d.status in ("late", "blocked"):
                reasons.append(f"{d.title} ({names[d.from_squad]}) is {d.status}" + (f", {d.note}" if d.note else ""))
            elif d.status != "done" and d.due > deadline:
                reasons.append(f"{d.title} ({names[d.from_squad]}) lands inside the {BUFFER_DAYS}-day buffer")
        rows.append({"id": m.id, "squad": m.squad, "squad_name": names[m.squad], "title": m.title, "phase": m.phase,
                     "owner": m.owner, "target": str(m.target),
                     "dependencies": [{"title": d.title, "from": names[d.from_squad], "due": str(d.due),
                                       "status": d.status, "note": d.note} for d in m.dependencies],
                     "status": "at risk" if reasons else "on track", "reasons": reasons})
    rows.sort(key=lambda r: r["target"])
    return rows


def releases_view(c):
    names = {s.code: s.name for s in c.squads}
    rows = []
    for d in sorted(c.deployments, key=lambda d: d.when):
        days = workdays(c.as_of, d.when)
        if d.qa == "blocked":
            state = "blocked"
        elif d.env == "TEST":
            state = "ready" if d.qa == "passed" else "on track"
        elif d.qa == "passed" and d.change_approved:
            state = "ready"
        elif days <= 5:
            state = "at risk"
        else:
            state = "on track"
        missing = []
        if d.qa != "passed":
            missing.append("QA sign-off")
        if d.env == "PROD" and not d.change_approved:
            missing.append("change approval")
        rows.append({"date": str(d.when), "env": d.env, "squad": d.squad, "squad_name": names[d.squad], "version": d.version,
                     "qa": d.qa, "change_approved": d.change_approved, "workdays_away": days,
                     "state": state, "missing": missing})
    return rows


# ---------- method fit ----------
UNPLANNED_LIMIT = 30          # % of committed points arriving mid-sprint
SAYDO_LIMIT = 75              # % of committed points delivered, last 3 sprints
CYCLE_LIMIT = 10              # working days: a story should fit in a sprint


def method_fit(health):
    out = []
    for h in health:
        signals, recs = [], []
        if h["unplanned_pct"] > UNPLANNED_LIMIT:
            signals.append(f"{h['unplanned_pct']}% of the work arrives mid-sprint")
            recs.append("Move to Kanban with WIP limits and an expedite lane for production issues; review flow weekly instead of committing to a sprint.")
        if h["say_do"] < SAYDO_LIMIT and h["unplanned_pct"] <= UNPLANNED_LIMIT:
            signals.append(f"delivers {h['say_do']}% of what it commits")
            recs.append(f"Keep Scrum, but commit to recent delivery (about {round(statistics.mean(h['velocity'][-3:]))} points), not to hope; only pull stories that meet the definition of ready.")
        if h["cycle_p85"] > CYCLE_LIMIT:
            signals.append(f"85% of items take up to {h['cycle_p85']} working days, longer than a sprint")
            recs.append("Split stories until most finish within a week; make external dependencies a refinement checklist item.")
        if not signals:
            signals.append(f"delivers {h['say_do']}% of commitments, {h['unplanned_pct']}% unplanned work")
            recs.append("Scrum is working here. Keep the cadence and protect it.")
            verdict = "keep"
        else:
            verdict = "change"
        out.append({"squad": h["squad"], "name": h["name"], "current": h["method"], "signals": signals,
                    "recommendations": recs, "verdict": verdict,
                    "suggested": "Kanban" if h["unplanned_pct"] > UNPLANNED_LIMIT else "Scrum"})
    return out


def summary(c, health, imp, miles, rels):
    return {
        "squads": len(health),
        "say_do_all": _pct(sum(s.completed for s in c.sprints if s.number >= c.current_sprint - 3),
                           sum(s.committed for s in c.sprints if s.number >= c.current_sprint - 3)),
        "goals_met": sum(h["goals_met_count"] for h in health), "goals_total": sum(len(h["goals_met"]) for h in health),
        "burn_on_track": sum(h["burn_status"] == "on track" for h in health),
        "impediments_open": imp["open"], "impediments_aged": imp["aged"],
        "milestones_at_risk": sum(m["status"] == "at risk" for m in miles), "milestones": len(miles),
        "prod_next_10": sum(1 for r in rels if r["env"] == "PROD" and r["workdays_away"] <= 10),
        "prod_not_ready": sum(1 for r in rels if r["env"] == "PROD" and r["state"] in ("at risk", "blocked")),
    }
