"""Weekly delivery update for stakeholders, drafted from the data and checked before it is sent.

Template by default; ADC_MODE=llm asks a language model for the draft. Either way the
draft is only published if `check` passes: every number and date must exist in the
facts, and every squad, milestone and release that needs attention must be named.
"""
import json
import os
import re
from datetime import date


def _d(iso):
    y, m, d = map(int, str(iso).split("-"))
    return date(y, m, d).strftime("%-d %b %Y")


def facts(c, health, imp, miles, rels, fit, summ):
    return {
        "sprint": {"number": c.current_sprint, "day": c.current_day, "days": c.sprint_days, "as_of": _d(c.as_of)},
        "summary": summ,
        "squads": [{"name": h["name"], "goal": h["goal_now"], "burn_status": h["burn_status"],
                    "remaining": h["remaining_now"], "ideal": h["ideal_now"], "committed": h["committed_now"],
                    "say_do": h["say_do"]} for h in health],
        "impediments_aged": [{"id": r["id"], "squad": r["squad_name"], "title": r["title"], "age": r["age"],
                              "owner": r["owner"]} for r in imp["rows"] if r["aged"]],
        "milestones_at_risk": [{"id": m["id"], "title": m["title"], "target": _d(m["target"]), "reasons": m["reasons"]}
                               for m in miles if m["status"] == "at risk"],
        "releases_attention": [{"squad": r["squad_name"], "version": r["version"], "date": _d(r["date"]),
                                "state": r["state"], "missing": r["missing"]}
                               for r in rels if r["env"] == "PROD" and r["state"] in ("at risk", "blocked")],
        "method_changes": [{"squad": f["name"], "suggested": f["suggested"], "signal": f["signals"][0]}
                           for f in fit if f["verdict"] == "change"],
    }


def template_update(f):
    s, sp = f["summary"], f["sprint"]
    lines = [f"Sprint {sp['number']}, day {sp['day']} of {sp['days']} ({sp['as_of']}).", ""]
    ok = [q for q in f["squads"] if q["burn_status"] == "on track"]
    lines.append(f"On track for their sprint goal: {', '.join(q['name'] for q in ok)}.")
    for q in f["squads"]:
        if q["burn_status"] == "behind":
            lines.append(f"{q['name']} is behind: {q['remaining']} points left against {q['ideal']} expected by today. Goal: {q['goal']}.")
        elif q["burn_status"] == "scope growing":
            lines.append(f"{q['name']} has more work than at the start ({q['remaining']} points left from {q['committed']} committed), because unplanned work keeps arriving. Goal: {q['goal']}.")
    lines.append("")
    for i in f["impediments_aged"]:
        lines.append(f"Escalation: {i['id']} ({i['squad']}), {i['title'].lower()}, open for {i['age']} working days. Owner: {i['owner']}.")
    for m in f["milestones_at_risk"]:
        lines.append(f"Milestone at risk: {m['id']} {m['title']} ({m['target']}). {m['reasons'][0][0].upper() + m['reasons'][0][1:]}.")
    for r in f["releases_attention"]:
        lines.append(f"Release {r['state']}: {r['squad']} {r['version']} to production on {r['date']}, still missing {' and '.join(r['missing'])}.")
    lines.append("")
    lines.append(f"Over the last three sprints the squads delivered {s['say_do_all']}% of what they committed, and met {s['goals_met']} of {s['goals_total']} sprint goals in the last six.")
    return "\n".join(lines)


PROMPT = """Write this week's delivery update for product and business stakeholders.
Use only the facts in the JSON. Do not add numbers, dates or judgements that are not in it.
Name every squad that is behind or growing in scope, every aged impediment, every milestone at risk
and every production release that is at risk or blocked. Plain English, short lines, under 220 words.

FACTS:
{facts}"""


def llm_update(f, model="claude-haiku-5-5"):
    import anthropic  # optional
    msg = anthropic.Anthropic().messages.create(model=model, max_tokens=1200, messages=[
        {"role": "user", "content": PROMPT.format(facts=json.dumps(f, indent=1))}])
    return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text").strip()


_NUM = re.compile(r"\d+(?:[.,]\d+)?")
_ID = re.compile(r"\b(?:IMP-\d+|M\d+)\b")


def check(text, f):
    problems = []
    allowed = set(_NUM.findall(json.dumps(f)))
    for n in _NUM.findall(_ID.sub(" ", text)):
        if n not in allowed:
            problems.append(f"Number not in the data: {n}")
    must = [q["name"] for q in f["squads"] if q["burn_status"] != "on track"]
    must += [i["id"] for i in f["impediments_aged"]]
    must += [m["id"] for m in f["milestones_at_risk"]]
    must += [f"{r['squad']} {r['version']}" for r in f["releases_attention"]]
    for item in must:
        if item not in text:
            problems.append(f"Needs attention but is not mentioned: {item}")
    return problems


def build_update(f):
    mode = os.environ.get("ADC_MODE", "template")
    text = llm_update(f) if mode == "llm" else template_update(f)
    return {"mode": mode, "text": text, "problems": check(text, f)}
