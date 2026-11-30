from adc.comms import check, facts, template_update
from adc.data import build
from adc.metrics import (impediments_view, method_fit, milestones_view, releases_view, squad_health, summary,
                         workdays)


def _all():
    c = build()
    h = squad_health(c)
    i = impediments_view(c)
    m = milestones_view(c)
    r = releases_view(c)
    fi = method_fit(h)
    s = summary(c, h, i, m, r)
    return c, h, i, m, r, fi, s, facts(c, h, i, m, r, fi, s)


def test_say_do_is_delivered_over_committed():
    c, h, *_ = _all()
    for row in h:
        sp = sorted((s for s in c.sprints if s.squad == row["squad"]), key=lambda s: s.number)[-3:]
        assert row["say_do"] == round(100 * sum(s.completed for s in sp) / sum(s.committed for s in sp))


def test_workdays_skip_weekends():
    from datetime import date
    assert workdays(date(2026, 11, 27), date(2026, 11, 30)) == 1     # Friday to Monday
    assert workdays(date(2026, 11, 16), date(2026, 11, 27)) == 9


def test_impediment_ages_and_aged_flag():
    _, _, imp, *_ = _all()
    for r in imp["rows"]:
        assert r["aged"] == (r["status"] == "open" and r["age"] > 5)


def test_milestone_at_risk_when_dependency_late_or_blocked():
    _, _, _, miles, *_ = _all()
    for m in miles:
        bad = any(d["status"] in ("late", "blocked") for d in m["dependencies"])
        if bad:
            assert m["status"] == "at risk"


def test_prod_release_needs_qa_and_change_approval():
    _, _, _, _, rels, *_ = _all()
    for r in rels:
        if r["state"] == "ready" and r["env"] == "PROD":
            assert r["qa"] == "passed" and r["change_approved"]


def test_method_fit_follows_its_rules():
    _, health, _, _, _, fit, *_ = _all()
    by = {f["squad"]: f for f in fit}
    for h in health:
        f = by[h["squad"]]
        assert (f["suggested"] == "Kanban") == (h["unplanned_pct"] > 30)
        if h["unplanned_pct"] <= 30 and h["say_do"] >= 75 and h["cycle_p85"] <= 10:
            assert f["verdict"] == "keep"


def test_template_update_passes_the_check():
    *_, f = _all()
    assert check(template_update(f), f) == []


def test_check_rejects_an_invented_number():
    *_, f = _all()
    text = template_update(f).replace("delivered", "delivered 97% of value and")
    assert any("97" in p for p in check(text, f))


def test_check_rejects_a_hidden_squad():
    *_, f = _all()
    text = "\n".join(l for l in template_update(f).splitlines() if not l.startswith("Mobile App"))
    assert any("Mobile App" in p for p in check(text, f))


def test_check_rejects_a_dropped_escalation():
    *_, f = _all()
    text = template_update(f).replace("IMP-118", "an impediment")
    assert any("IMP-118" in p for p in check(text, f))
