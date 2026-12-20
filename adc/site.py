"""Static, self-contained delivery cockpit page. No external scripts, fonts or trackers."""
import html
import re
from datetime import date

E = html.escape

CSS = r"""
:root{--ink:#0f172a;--ink2:#475569;--ink3:#8a97ab;--line:#e3e8ef;--bg:#f4f6f9;--card:#fff;--navy:#0b1f3a;--navy2:#13305a;
--blue:#257de0;--blue-soft:#e8f1fc;--good:#0aac23;--good-ink:#006c10;--good-bg:#e7f6ea;--warn:#fbb315;--warn-ink:#7a4f00;--warn-bg:#fff4d9;
--ser:#f18a59;--ser-ink:#8f3a12;--ser-bg:#fdece3;--crit:#dc3c3d;--crit-ink:#a51e1f;--crit-bg:#fce8e8;--neutral-bg:#eef1f5}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.55 Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;font-variant-numeric:tabular-nums}
a{color:var(--blue);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1180px;margin:0 auto;padding:0 28px}
header.top{background:linear-gradient(135deg,var(--navy) 0%,var(--navy2) 100%);color:#fff;padding:34px 0 30px}
.eyebrow{font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:#9fb6d6;font-weight:600}
.top h1{font-size:30px;line-height:1.2;margin:10px 0 6px;font-weight:700;letter-spacing:-.01em}
.top .sub{color:#c9d6ea;font-size:15px}
.meta{display:flex;flex-wrap:wrap;gap:22px;margin-top:20px;font-size:13px;color:#c9d6ea}
.meta b{display:block;color:#fff;font-size:15px;font-weight:600}
.toprow{display:flex;justify-content:space-between;align-items:flex-start;gap:24px;flex-wrap:wrap}
.verdict{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.18);border-radius:12px;padding:14px 18px;min-width:250px}
.verdict .k{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#9fb6d6;font-weight:600}
.verdict .v{font-size:22px;font-weight:700;margin-top:4px}.verdict .s{font-size:12.5px;color:#c9d6ea}
nav.tabs{position:sticky;top:0;z-index:5;background:rgba(255,255,255,.96);backdrop-filter:blur(6px);border-bottom:1px solid var(--line)}
nav.tabs .wrap{display:flex;gap:4px;overflow-x:auto}
nav.tabs a{padding:13px 12px;font-size:13px;color:var(--ink2);white-space:nowrap;border-bottom:2px solid transparent;font-weight:500}
nav.tabs a:hover{color:var(--ink);text-decoration:none;border-bottom-color:var(--line)}
section{padding:34px 0 6px}
h2{font-size:20px;margin:0 0 4px;letter-spacing:-.01em}
.lede{color:var(--ink2);margin:0 0 18px;max-width:820px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px 22px;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.grid4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}.grid2{display:grid;grid-template-columns:1fr 1fr;gap:14px}
@media(max-width:900px){.grid4{grid-template-columns:repeat(2,minmax(0,1fr))}.grid2{grid-template-columns:1fr}}@media(max-width:560px){.grid4{grid-template-columns:minmax(0,1fr)}.top h1{font-size:24px}}
.tile .k{font-size:12px;color:var(--ink2);font-weight:500}.tile .v{font-size:30px;font-weight:700;letter-spacing:-.02em;margin:4px 0 2px}
.tile .s{font-size:12.5px;color:var(--ink2)}
.reco{border-left:4px solid var(--blue);font-size:16.5px;line-height:1.6}
.reco .k{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--blue);font-weight:700;margin-bottom:6px}
ol.decisions{margin:6px 0 0;padding-left:20px}ol.decisions li{margin:6px 0}
table{width:100%;border-collapse:collapse;font-size:13px}
th{text-align:left;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--ink3);font-weight:600;padding:9px 10px;border-bottom:1px solid var(--line);white-space:nowrap}
td{padding:11px 10px;border-bottom:1px solid var(--line);vertical-align:top}
tr:last-child td{border-bottom:none}
td.num,th.num{text-align:right}
.badge{display:inline-flex;align-items:center;gap:6px;font-size:12px;font-weight:600;padding:3px 9px;border-radius:999px;white-space:nowrap}
.b-good{background:var(--good-bg);color:var(--good-ink)}.b-warn{background:var(--warn-bg);color:var(--warn-ink)}
.b-ser{background:var(--ser-bg);color:var(--ser-ink)}.b-crit{background:var(--crit-bg);color:var(--crit-ink)}.b-neutral{background:var(--neutral-bg);color:var(--ink2)}
.ic{width:14px;height:14px;flex:none}
.muted{color:var(--ink2)}.small{font-size:12px}.tiny{font-size:11.5px;color:var(--ink3)}
.mk{font-weight:700}.cond{font-size:12.5px;color:var(--ink2);margin-top:3px;max-width:420px}
.heat{display:grid;gap:4px}
.hcell{border-radius:8px;padding:9px 10px;font-size:12.5px;min-height:52px}
.hcell b{display:block;font-size:14px}
.hhead{font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--ink3);font-weight:600;padding:6px 4px;align-self:end}
.hrow{font-size:13px;font-weight:600;padding:9px 4px;align-self:center}
.legend{display:flex;gap:16px;flex-wrap:wrap;font-size:12px;color:var(--ink2);margin-top:12px}
.legend span{display:inline-flex;align-items:center;gap:6px}.sw{width:12px;height:12px;border-radius:3px;display:inline-block}
.kpi .head{display:flex;justify-content:space-between;align-items:center}.kpi .v{font-size:26px;font-weight:700;margin:6px 0 0}
.kpi .t{font-size:12px;color:var(--ink2)}
.spark-cell{display:flex;align-items:center;gap:8px}
.bar-track{height:8px;background:var(--neutral-bg);border-radius:4px;min-width:120px;position:relative}
.bar-fill{height:8px;border-radius:4px;background:var(--blue)}
.dots{display:inline-flex;gap:3px}.dot{width:8px;height:8px;border-radius:50%;background:var(--line)}.dot.on{background:var(--blue)}
.chip{font-size:11.5px;font-weight:600;border:1px solid var(--line);border-radius:6px;padding:1px 7px;color:var(--ink2)}
.qw{font-size:11px;font-weight:700;color:var(--good-ink);background:var(--good-bg);border-radius:6px;padding:2px 7px;margin-left:6px}
.mail{border:1px solid var(--line);border-radius:12px;overflow:hidden;background:#fff}
.mail .mh{background:#f8fafc;border-bottom:1px solid var(--line);padding:12px 18px;font-size:12.5px;color:var(--ink2)}
.mail .mh b{color:var(--ink)}.mail .mb{padding:18px 22px;white-space:pre-wrap;font-size:14px;line-height:1.65}
.check{display:flex;gap:10px;align-items:flex-start;margin-top:12px;padding:12px 14px;border-radius:10px;font-size:13px}
.method h3{font-size:14px;margin:0 0 6px}.method p,.method li{color:var(--ink2);font-size:13px}
.method code{background:var(--neutral-bg);padding:1px 6px;border-radius:5px;font-size:12px}
footer{padding:34px 0 50px;color:var(--ink3);font-size:12px}
.note{background:#fffbeb;border:1px solid #fde7a6;color:#6b4e00;border-radius:10px;padding:10px 14px;font-size:12.5px;margin-top:18px}
.fb{display:grid;gap:0}.fb .row{display:grid;align-items:center;border-bottom:1px solid var(--line);padding:8px 0}
.fb .row:last-child{border-bottom:none}
.bub{border-radius:50%;background:var(--blue);opacity:.85;margin:auto}

.tl{position:relative;height:34px;background:linear-gradient(90deg,var(--neutral-bg) 1px,transparent 1px);border-radius:6px}
.tl .ms{position:absolute;top:6px;width:20px;height:20px;transform:translateX(-50%) rotate(45deg);border-radius:4px}
.tl .dp{position:absolute;top:10px;width:13px;height:13px;transform:translateX(-50%);border-radius:50%;border:2px solid #fff}
.tl .today{position:absolute;top:-4px;bottom:-4px;width:2px;background:var(--ink)}
.months{display:flex;justify-content:space-between;font-size:11px;color:var(--ink3);text-transform:uppercase;letter-spacing:.06em}
.goal{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:3px}
.fit{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px}@media(max-width:1000px){.fit{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:560px){.fit{grid-template-columns:minmax(0,1fr)}}
.fit .card h3{font-size:15px;margin:0 0 6px}.fit ul{padding-left:18px;margin:6px 0;font-size:12.5px;color:var(--ink2)}
.arrow{font-weight:700;color:var(--ink)}
code.j{font-size:12px;background:var(--neutral-bg);padding:2px 6px;border-radius:5px;white-space:normal}
@media print{nav.tabs{display:none}body{background:#fff}.card{box-shadow:none}section{break-inside:avoid}}
"""

ICON = {
    "good": '<svg class="ic" viewBox="0 0 16 16"><circle cx="8" cy="8" r="7" fill="currentColor" opacity=".15"/><path d="M4.5 8.2l2.3 2.3 4.7-4.9" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "warn": '<svg class="ic" viewBox="0 0 16 16"><path d="M8 1.8l6.6 11.6H1.4z" fill="currentColor" opacity=".18"/><path d="M8 6v3.6M8 11.6v.1" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "crit": '<svg class="ic" viewBox="0 0 16 16"><circle cx="8" cy="8" r="7" fill="currentColor" opacity=".15"/><path d="M5.5 5.5l5 5M10.5 5.5l-5 5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "pause": '<svg class="ic" viewBox="0 0 16 16"><circle cx="8" cy="8" r="7" fill="currentColor" opacity=".15"/><path d="M6.3 5.2v5.6M9.7 5.2v5.6" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
}


def badge(kind, label):
    cls = {"good": "b-good", "warn": "b-warn", "ser": "b-ser", "crit": "b-crit", "neutral": "b-neutral"}[kind]
    icon = {"good": ICON["good"], "warn": ICON["warn"], "ser": ICON["warn"], "crit": ICON["crit"], "neutral": ICON["pause"]}[kind]
    return f'<span class="badge {cls}">{icon}{E(label)}</span>'


def status_kind(s):
    return {"good": "good", "warning": "warn", "critical": "crit"}[s]


def fmt_date(iso):
    y, m, d = map(int, str(iso).split("-"))
    return date(y, m, d).strftime("%-d %b %Y")


def fmt_int(n):
    return f"{n:,}"


def sparkline(values, target, w=150, h=40, color="#257de0", show_target=True, title="", fluid=False):
    lo, hi = min(values + [target]), max(values + [target])
    pad = (hi - lo) * 0.15 or 0.5
    lo, hi = lo - pad, hi + pad
    x = lambda i: 3 + i * (w - 6) / (len(values) - 1)
    y = lambda v: h - 3 - (v - lo) / (hi - lo) * (h - 6)
    pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(values))
    tgt = (f'<line x1="0" x2="{w}" y1="{y(target):.1f}" y2="{y(target):.1f}" stroke="#8a97ab" stroke-width="1" '
           f'stroke-dasharray="3 3"/>') if show_target else ""
    last = f'<circle cx="{x(len(values)-1):.1f}" cy="{y(values[-1]):.1f}" r="3.2" fill="{color}" stroke="#fff" stroke-width="1.5"/>'
    size = f'width="100%" height="{h}" preserveAspectRatio="none"' if fluid else f'width="{w}" height="{h}"'
    return (f'<svg {size} viewBox="0 0 {w} {h}" role="img" style="display:block"><title>{E(title)}</title>{tgt}'
            f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>{last}</svg>')




def burndown_svg(remaining, committed, days, w=150, h=44, title=""):
    x = lambda i: 3 + i * (w - 6) / days
    y = lambda v: h - 3 - v / max(committed, max(remaining)) * (h - 8)
    ideal = f'<line x1="{x(0):.1f}" y1="{y(committed):.1f}" x2="{x(days):.1f}" y2="{y(0):.1f}" stroke="#8a97ab" stroke-width="1" stroke-dasharray="3 3"/>'
    pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(remaining))
    last = f'<circle cx="{x(len(remaining)-1):.1f}" cy="{y(remaining[-1]):.1f}" r="3.2" fill="#257de0" stroke="#fff" stroke-width="1.5"/>'
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" style="display:block"><title>{E(title)}</title>{ideal}'
            f'<polyline points="{pts}" fill="none" stroke="#257de0" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>{last}</svg>')


BURN = {"on track": ("good", "On track"), "behind": ("warn", "Behind"), "scope growing": ("ser", "Scope growing")}
DEP = {"on_track": ("#0aac23", "on track"), "late": ("#f18a59", "late"), "blocked": ("#dc3c3d", "blocked"), "done": ("#8a97ab", "done")}


def render(c, health, imp, miles, rels, fit, summ, update, f):
    names = {s.code: s.name for s in c.squads}
    attention = summ["impediments_aged"] + summ["milestones_at_risk"] + summ["prod_not_ready"] + sum(1 for h in health if h["burn_status"] != "on track")

    head = f"""
<header class="top"><div class="wrap"><div class="toprow"><div>
<div class="eyebrow">Agile delivery cockpit &middot; {summ['squads']} squads &middot; <span style="color:#ffd58a">fictional company, synthetic data</span></div>
<h1>{E(c.brand)} &middot; Delivery overview</h1>
<div class="sub">Sprint health, impediments, dependencies and releases across the product squads, in one place</div>
<div class="meta"><div>Sprint<b>{c.current_sprint}</b></div><div>Day<b>{c.current_day} of {c.sprint_days}</b></div>
<div>Status as of<b>{fmt_date(c.as_of)}</b></div><div>Squads<b>{summ['squads']}</b></div></div></div>
<div class="verdict"><div class="k">This week</div><div class="v">{attention} things need attention</div>
<div class="s">{summ['burn_on_track']} of {summ['squads']} squads on track for their sprint goal</div></div>
</div></div></header>
<nav class="tabs"><div class="wrap">
<a href="#summary">This week</a><a href="#sprint">Sprint health</a><a href="#impediments">Impediments</a><a href="#roadmap">Roadmap and dependencies</a>
<a href="#releases">Release calendar</a><a href="#method">Method fit</a><a href="#update">Weekly update</a><a href="#jira">In Jira</a><a href="#rules">Rules</a></div></nav>"""

    # ---- this week ----
    asks = []
    for i in imp["rows"]:
        if i["aged"]:
            asks.append(f"Escalate {i['id']} ({i['squad_name']}): {i['title'][0].lower() + i['title'][1:]}. Open {i['age']} working days; owner: {i['owner'].lower()}.")
    for r in rels:
        if r["env"] == "PROD" and r["state"] in ("at risk", "blocked"):
            asks.append(f"{r['squad_name']} {r['version']} goes to production on {fmt_date(r['date'])} and is {r['state']}: still missing {' and '.join(r['missing'])}.")
    late = {}
    for m in miles:
        for d in m["dependencies"]:
            if d["status"] in ("late", "blocked"):
                late.setdefault((d["title"], d["from"], d["status"]), []).append(f"{m['id']} {m['title']}")
    for (t, frm, st), ms in late.items():
        asks.append(f"{t} from {frm} is {st} and puts {len(ms)} milestone{'s' if len(ms) > 1 else ''} at risk ({'; '.join(ms)}). Agree a new date or a plan B this week.")
    for fi in fit:
        if fi["suggested"] != fi["current"]:
            asks.append(f"Discuss with {fi['name']} moving from {fi['current']} to {fi['suggested']}: {fi['signals'][0]}.")
    tiles = [("Say/do, last 3 sprints", f"{summ['say_do_all']}%", "of committed points delivered, all squads"),
             ("Sprint goals met", f"{summ['goals_met']}/{summ['goals_total']}", "last 6 sprints, all squads"),
             ("On track this sprint", f"{summ['burn_on_track']}/{summ['squads']}", "squads on or ahead of the ideal burndown"),
             ("Open impediments", f"{summ['impediments_open']}", f"{summ['impediments_aged']} older than 5 working days")]
    summary = f"""
<section id="summary"><div class="wrap">
<div class="card reco"><div class="k">This week, in order</div><ol class="decisions">{''.join(f'<li>{E(a)}</li>' for a in asks)}</ol></div>
<div class="grid4" style="margin-top:14px">{''.join(f'<div class="card tile"><div class="k">{k}</div><div class="v">{v}</div><div class="s">{E(sub)}</div></div>' for k, v, sub in tiles)}</div>
</div></section>"""

    # ---- sprint health ----
    rows = ""
    for h in health:
        goals = "".join(f'<i class="goal" title="Sprint {c.current_sprint - 6 + k}: goal {"met" if g else "missed"}" style="background:{"#0aac23" if g else "#dc3c3d"}"></i>' for k, g in enumerate(h["goals_met"]))
        bk, bl = BURN[h["burn_status"]]
        rows += (f'<tr><td><span class="mk">{E(h["name"])}</span><div class="tiny">{E(h["product"])} &middot; {h["size"]} people</div>'
                 f'<div class="cond">Goal: {E(h["goal_now"])}</div></td>'
                 f'<td>{sparkline(h["velocity"], h["velocity_avg"], w=96, h=30, title="Points delivered per sprint: " + ", ".join(map(str, h["velocity"])))}<div class="tiny">avg {h["velocity_avg"]} pts</div></td>'
                 f'<td class="num"><b>{h["say_do"]}%</b></td><td>{goals}<div class="tiny">{h["goals_met_count"]} of 6 met</div></td>'
                 f'<td class="num">{h["carry_over_pct"]}%</td><td class="num">{h["unplanned_pct"]}%</td>'
                 f'<td class="num">{h["cycle_p50"]} / {h["cycle_p85"]} d</td>'
                 f'<td>{burndown_svg(h["burndown"], h["committed_now"], c.sprint_days, title=h["name"] + " remaining points by day: " + ", ".join(map(str, h["burndown"])))}'
                 f'<div style="margin-top:4px">{badge(bk, bl)} <span class="tiny">{h["remaining_now"]} left, {h["ideal_now"]} ideal</span></div></td></tr>')
    sprint = f"""
<section id="sprint"><div class="wrap"><h2>Sprint health by squad</h2>
<p class="lede">The last six sprints and the current one. Say/do is delivered over committed points in the last three sprints. Carry-over and unplanned are shares of committed points. Cycle time is working days from start to done, median and 85th percentile. The dashed line in each burndown is the ideal.</p>
<div class="card" style="overflow-x:auto"><table><thead><tr><th>Squad</th><th>Velocity</th><th class="num">Say/do</th><th>Sprint goals</th><th class="num">Carry-over</th><th class="num">Unplanned</th><th class="num">Cycle time p50 / p85</th><th>Sprint {c.current_sprint} burndown</th></tr></thead><tbody>{rows}</tbody></table></div></div></section>"""

    # ---- impediments ----
    mx = max(r["age"] for r in imp["rows"]) or 1
    irows = "".join(
        f'<tr><td class="mk">{r["id"]}</td><td>{E(r["title"])}<div class="tiny">{E(r["squad_name"])} &middot; raised {fmt_date(r["raised"])} &middot; owner: {E(r["owner"])}</div></td>'
        f'<td>{badge("crit" if r["aged"] else ("neutral" if r["status"] == "open" else "good"), "Aged" if r["aged"] else r["status"].capitalize())}</td>'
        f'<td style="min-width:170px"><div style="display:flex;align-items:center;gap:8px"><div class="bar-track" style="flex:1"><div class="bar-fill" style="width:{100 * r["age"] / mx:.0f}%;background:{"#dc3c3d" if r["aged"] else ("#257de0" if r["status"] == "open" else "#b9c2cf")}"></div></div><b>{r["age"]} d</b></div></td></tr>'
        for r in imp["rows"])
    impediments = f"""
<section id="impediments"><div class="wrap"><h2>Impediments</h2>
<p class="lede">{imp['open']} open, {imp['aged']} older than five working days. Resolved ones took {imp['avg_days_to_resolve']} working days on average. Anything aged goes to the weekly update by name, with its owner.</p>
<div class="card" style="overflow-x:auto"><table><thead><tr><th>ID</th><th>Impediment</th><th>Status</th><th>Age, working days</th></tr></thead><tbody>{irows}</tbody></table></div></div></section>"""

    # ---- roadmap ----
    start, end = date(2026, 12, 1), date(2027, 3, 31)
    span = (end - start).days
    pos = lambda iso: max(0, min(100, 100 * (date.fromisoformat(iso) - start).days / span))
    today = 100 * (c.as_of - start).days / span
    rrows = ""
    for m in miles:
        mk = "#dc3c3d" if m["status"] == "at risk" else "#0aac23"
        deps = "".join(f'<i class="dp" style="left:{pos(d["due"]):.1f}%;background:{DEP[d["status"]][0]}" title="{E(d["title"])} from {E(d["from"])}, due {fmt_date(d["due"])}: {DEP[d["status"]][1]}"></i>' for d in m["dependencies"])
        line = (f'<i class="today" style="left:{max(today, 0):.1f}%"></i>' if today >= 0 else "")
        reasons = "".join(f'<div class="cond" style="color:var(--crit-ink)">{E(r)}</div>' for r in m["reasons"])
        deptxt = "".join(f'<div class="tiny">Needs {E(d["title"])} from {E(d["from"])} by {fmt_date(d["due"])} ({DEP[d["status"]][1]})</div>' for d in m["dependencies"])
        rrows += (f'<tr><td style="width:34%"><span class="mk">{m["id"]}</span> {E(m["title"])}<div class="tiny">{E(m["squad_name"])} &middot; {E(m["phase"])} &middot; {E(m["owner"])} &middot; target {fmt_date(m["target"])}</div>{deptxt}{reasons}</td>'
                  f'<td style="vertical-align:middle"><div class="tl">{deps}<i class="ms" style="left:{pos(m["target"]):.1f}%;background:{mk}" title="Target {fmt_date(m["target"])}"></i></div></td>'
                  f'<td>{badge("crit" if m["status"] == "at risk" else "good", m["status"].capitalize())}</td></tr>')
    roadmap = f"""
<section id="roadmap"><div class="wrap"><h2>Roadmap and cross-squad dependencies</h2>
<p class="lede">Milestones for the next quarter with their phase, owner and target date. A milestone is at risk when something it needs from another squad is late or blocked, or lands less than ten working days before the target. Diamonds are milestones; dots are the dependencies they wait for.</p>
<div class="card" style="overflow-x:auto"><table style="min-width:860px"><thead><tr><th>Milestone</th><th><div class="months"><span>Dec</span><span>Jan</span><span>Feb</span><span>Mar</span></div></th><th>Status</th></tr></thead><tbody>{rrows}</tbody></table>
<div class="legend"><span><i class="sw" style="background:#0aac23"></i>On track</span><span><i class="sw" style="background:#f18a59"></i>Late</span><span><i class="sw" style="background:#dc3c3d"></i>Blocked or at risk</span></div></div></div></section>"""

    # ---- releases ----
    st = {"ready": ("good", "Ready"), "on track": ("neutral", "On track"), "at risk": ("warn", "At risk"), "blocked": ("crit", "Blocked")}
    qa = {"passed": "Passed", "in_progress": "In progress", "not_started": "Not started", "blocked": "Blocked"}
    rel = "".join(
        f'<tr><td class="mk">{fmt_date(r["date"])}<div class="tiny">in {r["workdays_away"]} working days</div></td><td><span class="chip">{r["env"]}</span></td>'
        f'<td>{E(r["squad_name"])} <b>{r["version"]}</b></td><td>{qa[r["qa"]]}</td><td>{"&ndash;" if r["change_approved"] is None else ("Approved" if r["change_approved"] else "Pending")}</td>'
        f'<td>{badge(*st[r["state"]])}{"".join(f"<div class=cond>Missing: {E(x)}</div>" for x in r["missing"]) if r["state"] != "ready" else ""}</td></tr>' for r in rels)
    releases = f"""
<section id="releases"><div class="wrap"><h2>Release calendar</h2>
<p class="lede">Deployments to test and production for the next three weeks, planned with QA and IT. A production release is ready when QA has passed and the change is approved; it is at risk if either is missing five working days or less before the date.</p>
<div class="card" style="overflow-x:auto"><table><thead><tr><th>Date</th><th>Env</th><th>Release</th><th>QA</th><th>Change</th><th>State</th></tr></thead><tbody>{rel}</tbody></table></div></div></section>"""

    # ---- method fit ----
    cards = ""
    for fi in fit:
        tag = badge("good", "Keep Scrum") if fi["verdict"] == "keep" else badge("warn", f'{fi["current"]} → {fi["suggested"]}' if fi["suggested"] != fi["current"] else "Adjust Scrum")
        cards += (f'<div class="card"><h3>{E(fi["name"])}</h3>{tag}<ul>{"".join(f"<li>{E(x)}</li>" for x in fi["signals"])}</ul>'
                  f'<div class="small" style="color:var(--ink)">{"<br><br>".join(E(r) for r in fi["recommendations"])}</div></div>')
    method = f"""
<section id="method"><div class="wrap"><h2>Method fit: what each squad's data suggests</h2>
<p class="lede">One method does not fit every team. These are recommendations to discuss in each squad's retrospective, computed from three signals: how much work arrives mid-sprint, how much of the commitment is delivered, and whether stories fit in a sprint.</p>
<div class="fit">{cards}</div></div></section>"""

    # ---- update ----
    ok = not update["problems"]
    nchk = len(re.findall(r"\d+(?:[.,]\d+)?", update["text"]))
    chk = (f'<div class="check b-good">{ICON["good"]}<div><b>Check passed.</b> {nchk} figures in this draft were traced to the data, and every squad, impediment, milestone and release that needs attention is named. A draft that fails either test is not sent.</div></div>') if ok else \
          (f'<div class="check b-crit">{ICON["crit"]}<div><b>Check failed.</b> {E("; ".join(update["problems"]))}</div></div>')
    who = "Drafted by AI from the data" if update["mode"] == "llm" else "Drafted from the data (template mode)"
    upd = f"""
<section id="update"><div class="wrap"><h2>Weekly delivery update</h2>
<p class="lede">The update to product and business stakeholders is drafted from the same data and checked before it goes out, so nobody reads a number the data does not support or misses a problem that is in it.</p>
<div class="mail"><div class="mh"><b>To:</b> Product managers, QA, IT &nbsp;&middot;&nbsp; <b>Subject:</b> Delivery update, sprint {c.current_sprint} day {c.current_day} &nbsp;&middot;&nbsp; <span class="tiny">{who}</span></div>
<div class="mb">{E(update["text"])}</div></div>{chk}</div></section>"""

    # ---- jira ----
    jira_rows = [("Current sprint scope", 'project = TRV AND sprint in openSprints()'),
                 ("Carried over from a previous sprint", 'sprint in openSprints() AND sprint in closedSprints()'),
                 ("Flagged impediments", 'sprint in openSprints() AND flagged = Impediment'),
                 ("Ageing work in progress", 'statusCategory = "In Progress" AND status changed to "In Progress" before -5d'),
                 ("Blocked by another squad", 'sprint in openSprints() AND issueLinkType = "is blocked by"'),
                 ("Unreleased versions", 'project = TRV AND fixVersion in unreleasedVersions()')]
    jira = f"""
<section id="jira"><div class="wrap"><h2>Rebuild it in Jira</h2>
<p class="lede">Every view here maps to a Jira filter, a built-in report or a dashboard gadget. A few of the filters are below; the full set, with the gadget for each view, is in <a href="https://github.com/ferdinandozcc/agile-delivery-cockpit/blob/main/docs/jira-setup.md">docs/jira-setup.md</a>.</p>
<div class="card" style="overflow-x:auto"><table><thead><tr><th>View</th><th>JQL</th></tr></thead><tbody>{''.join(f'<tr><td class="mk" style="white-space:nowrap">{E(a)}</td><td><code class="j">{E(b)}</code></td></tr>' for a, b in jira_rows)}</tbody></table></div></div></section>"""

    rules = f"""
<section id="rules"><div class="wrap"><h2>Rules</h2>
<div class="grid2 method">
<div class="card"><h3>Sprint health</h3><p>Say/do: delivered over committed points, last three sprints. A squad is on track this sprint when the points left are within 10% of the committed scope of the ideal line; it is growing in scope when more work is left than at the start.</p></div>
<div class="card"><h3>Impediments</h3><p>Aged after five working days open. Aged impediments are escalated by name in the weekly update, with their owner.</p></div>
<div class="card"><h3>Dependencies and releases</h3><p>A milestone is at risk when a dependency is late or blocked, or lands less than ten working days before the target. A production release is at risk when QA sign-off or change approval is missing five working days or less before the date.</p></div>
<div class="card"><h3>Method fit</h3><p>Over 30% unplanned work: Kanban with WIP limits. Under 75% say/do: commit to recent delivery and pull only ready stories. 85th-percentile cycle time over ten working days: split stories.</p></div>
</div>
<div class="note"><b>Fictional company.</b> {E(c.brand)}, its squads, people and figures are invented to show a method; any resemblance to a real company is unintended. Built by Ferdinando Zanardi &middot; <a href="https://github.com/ferdinandozcc/agile-delivery-cockpit">source code</a>.</div>
</div></section>"""

    foot = f'<footer><div class="wrap">Agile delivery cockpit &middot; generated from the data on {fmt_date(c.as_of)} &middot; fictional data</div></footer>'
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{E(c.brand)} &middot; Delivery overview</title>'
            '<meta name="description" content="Which squad will hit its sprint goal, what is blocking it and which releases are ready, read from the same data.">'
            '<meta property="og:type" content="website"><meta property="og:title" content="Agile delivery cockpit">'
            '<meta property="og:description" content="Which squad will hit its sprint goal, what is blocking it and which releases are ready, read from the same data.">'
            '<meta property="og:image" content="https://ferdinandozcc.github.io/agile-delivery-cockpit/preview.png">'
            '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            '<meta name="twitter:card" content="summary_large_image">'
            f'<style>{CSS}</style></head><body>'
            f'{head}<main>{summary}{sprint}{impediments}{roadmap}{releases}{method}{upd}{jira}{rules}</main>{foot}</body></html>')
