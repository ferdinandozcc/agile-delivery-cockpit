# Agile delivery cockpit

<a href="https://ferdinandozcc.github.io/agile-delivery-cockpit/"><img src="docs/header.gif" alt="A short tour of the delivery overview: sprint health, impediments, the roadmap with dependencies and the weekly update" width="100%"></a>

**[▶ Open the live dashboard](https://ferdinandozcc.github.io/agile-delivery-cockpit/)** (no install, works on a phone)

**In 30 seconds.** Five squads, five digital products, one delivery manager. This page answers what a delivery manager is asked every week: which squads will hit their sprint goal, what is blocking them, which milestones are at risk because of another squad, which releases are ready for production, and whether each team's method still fits its work. The weekly update to stakeholders is drafted from the same data and is only sent if a check confirms every figure in it and names every problem.

*Fictional company (Ovantra) and synthetic data. The method is the point.*

## What it shows

| Question | View |
|---|---|
| Will each squad hit its sprint goal? | **Sprint health**: velocity, say/do, sprint goals met, carry-over, unplanned work, cycle time and the current burndown, per squad |
| What is blocking the teams, and for how long? | **Impediments**, with owner and age in working days; anything over five days is escalated |
| Which milestones depend on another squad? | **Roadmap and dependencies**: phase, owner, target date and what each milestone waits for |
| What goes to test and production, and is it ready? | **Release calendar**, with QA sign-off and change approval |
| Is Scrum the right method for every team? | **Method fit**: a recommendation per squad from its own data |
| What do stakeholders need to know? | **Weekly update**, drafted from the data and checked before it is sent |
| How would I set this up in Jira? | **[docs/jira-setup.md](docs/jira-setup.md)**: the JQL, reports and gadgets for each view |

## Rules

- **Say/do** = delivered over committed points in the last three sprints.
- **On track this sprint** = points left within 10% of the committed scope of the ideal burndown.
- **Aged impediment** = open more than five working days.
- **Milestone at risk** = a dependency is late or blocked, or lands less than ten working days before the target.
- **Production release ready** = QA passed and change approved; at risk if either is missing five working days or less before the date.
- **Method fit**: over 30% unplanned work → Kanban with WIP limits; under 75% say/do → commit to recent delivery and pull only ready stories; 85th-percentile cycle time over ten working days → split stories.

## The weekly update and its check

`adc/comms.py` drafts the update from a template, or with a language model when `ADC_MODE=llm` (needs `anthropic` and an API key). `check` blocks it if it states a number or date that is not in the data, or leaves out a squad that is behind, an aged impediment, a milestone at risk or a production release that is not ready. CI rebuilds the page on every push and fails if the check fails; the tests include drafts that must be rejected.

## Run it

```bash
python -m pytest -q      # 10 tests
python build.py          # writes data/*.json, docs/index.html and docs/weekly-update.md
```

Standard library only. GitHub Pages serves `docs/`.

## Structure

```
adc/data.py      fictional company: squads, sprints, burndowns, cycle times, impediments, milestones, deployments
adc/metrics.py   sprint health, impediments, dependencies, releases, method fit
adc/comms.py     weekly update, template or AI, and the check
adc/site.py      the static page (no external scripts or fonts)
build.py         builds everything; exits with an error if the update fails its check
```

---
Built by Ferdinando Zanardi. Fictional company and synthetic data.
