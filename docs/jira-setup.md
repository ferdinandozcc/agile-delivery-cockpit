# Rebuilding the cockpit in Jira

Every view in the cockpit maps to something Jira already has: a saved filter (JQL), a built-in board report, or a dashboard gadget. This is the set I would configure on day one. Project key `TRV` and board names are examples; field and link names depend on how your Jira is configured, so check them in your instance before saving the filters.

## Saved filters

| View | JQL | Notes |
|---|---|---|
| Current sprint scope, all squads | `project = TRV AND sprint in openSprints()` | Base for most gadgets below. |
| Carried over from a previous sprint | `sprint in openSprints() AND sprint in closedSprints()` | Issues that sat in a closed sprint and are now in the open one. |
| Done this sprint | `sprint in openSprints() AND statusCategory = Done` | |
| Flagged impediments | `sprint in openSprints() AND flagged = Impediment` | Uses the board's Flag. Agree with the squads that a blocked item is always flagged. |
| Ageing work in progress | `statusCategory = "In Progress" AND status changed to "In Progress" before -5d` | Adjust the status name to your workflow. |
| Blocked by another squad | `sprint in openSprints() AND issueLinkType = "is blocked by"` | Needs a consistent "blocks" link between squads' issues. |
| Unplanned work (by convention) | `sprint in openSprints() AND labels = unplanned` | Jira's Sprint Report marks issues added after the sprint started; a label makes them filterable too. |
| Unreleased versions | `project = TRV AND fixVersion in unreleasedVersions()` | Feeds the release calendar. |
| Production bugs this sprint | `project = TRV AND issuetype = Bug AND created >= startOfWeek(-1)` | For the triage between development and support. |

## Built-in reports (per board)

| Cockpit view | Jira report |
|---|---|
| Velocity and say/do | Velocity Chart (committed vs completed per sprint) |
| Current sprint burndown | Burndown Chart, or Sprint Report for scope added after start |
| Cycle time p50 / p85 | Control Chart, filtered to the squad's board |
| Flow and WIP | Cumulative Flow Diagram |
| Release progress | Release Burndown and the Releases page |

## Dashboard (one per delivery manager, shared with product)

| Gadget | Filter | Shows |
|---|---|---|
| Sprint Health | each squad's board | Time elapsed vs work complete, scope change, blockers |
| Sprint Burndown | each squad's board | The burndown in the cockpit's sprint health table |
| Filter Results | Flagged impediments | The impediments list, with assignee and age (add the Created column) |
| Two Dimensional Filter Statistics | Current sprint scope, Status × Sprint | Where work sits, squad by squad |
| Filter Results | Blocked by another squad | Cross-squad dependencies to raise in the sync |
| Filter Results | Unreleased versions | The release calendar, with release dates |

## What Jira does not give you out of the box

- **Say/do across squads in one number**: export the Velocity Chart per board, or compute it from the API, as this repo does.
- **Method fit**: a judgement from several signals (unplanned share, say/do, cycle time). The rules are in `adc/metrics.py`.
- **A checked weekly update**: the draft and its check are in `adc/comms.py`.
