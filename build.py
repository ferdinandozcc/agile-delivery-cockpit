"""Build data files, the weekly update and the static site in docs/."""
import json
import sys
from dataclasses import asdict
from pathlib import Path

from adc.comms import build_update, facts
from adc.data import build
from adc.metrics import impediments_view, method_fit, milestones_view, releases_view, squad_health, summary
from adc.site import render

ROOT = Path(__file__).parent


def main():
    c = build()
    health = squad_health(c)
    imp = impediments_view(c)
    miles = milestones_view(c)
    rels = releases_view(c)
    fit = method_fit(health)
    summ = summary(c, health, imp, miles, rels)
    f = facts(c, health, imp, miles, rels, fit, summ)
    update = build_update(f)
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "company.json").write_text(json.dumps(c.to_dict(), indent=2, default=str))
    (ROOT / "data" / "facts.json").write_text(json.dumps(f, indent=2))
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "weekly-update.md").write_text(f"# Weekly delivery update ({update['mode']} mode)\n\n{update['text']}\n")
    page = render(c, health, imp, miles, rels, fit, summ, update, f)
    (ROOT / "docs" / "index.html").write_text(page)
    if update["problems"]:
        print("Check FAILED:", *update["problems"], sep="\n - ")
        sys.exit(1)
    print(f"Built docs/index.html ({len(page) // 1024} KB). Check passed.")


if __name__ == "__main__":
    main()
