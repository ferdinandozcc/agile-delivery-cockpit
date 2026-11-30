"""Fictional travel-app company with five squads. Synthetic but internally consistent.

Each squad is given a delivery profile so the data tells a realistic story: one
steady Scrum team, one that over-commits, one flooded with unplanned support
work, one slowed by large stories and an external dependency, one small and steady.
"""
import random
from dataclasses import dataclass, field, asdict
from datetime import date, timedelta
from typing import List, Optional

BRAND = "Ovantra"
AS_OF = date(2026, 11, 27)            # Friday
SPRINT_LEN_DAYS = 10                  # working days
CURRENT_SPRINT = 49
CURRENT_START = date(2026, 11, 23)    # Monday
CURRENT_DAY = 5                       # working days elapsed in the current sprint


@dataclass
class Squad:
    code: str
    name: str
    product: str
    method: str
    size: int


@dataclass
class Sprint:
    squad: str
    number: int
    committed: int
    completed: int
    unplanned: int        # points added after sprint start
    carried_over: int     # committed points moved to the next sprint
    goal: str
    goal_met: bool


@dataclass
class Burndown:
    squad: str
    committed: int
    remaining: List[int]  # remaining points at the end of each elapsed day, day 0 first


@dataclass
class Impediment:
    id: str
    squad: str
    title: str
    raised: date
    owner: str
    status: str           # open | resolved
    resolved: Optional[date] = None


@dataclass
class Dependency:
    title: str
    from_squad: str
    due: date
    status: str           # on_track | late | blocked | done
    note: str = ""


@dataclass
class Milestone:
    id: str
    squad: str
    title: str
    phase: str
    owner: str
    target: date
    dependencies: List[Dependency] = field(default_factory=list)


@dataclass
class Deployment:
    when: date
    env: str              # TEST | PROD
    squad: str
    version: str
    qa: str               # passed | in_progress | not_started | blocked
    change_approved: Optional[bool]   # None for test deployments


@dataclass
class Company:
    brand: str
    as_of: date
    current_sprint: int
    current_day: int
    sprint_days: int
    squads: List[Squad]
    sprints: List[Sprint]
    burndowns: List[Burndown]
    cycle_times: dict     # squad -> list of working days for items finished in the last 8 sprints
    impediments: List[Impediment]
    milestones: List[Milestone]
    deployments: List[Deployment]

    def to_dict(self):
        return asdict(self)


SQUADS = [
    Squad("BW", "Booking Web", "Web booking", "Scrum", 6),
    Squad("MA", "Mobile App", "iOS and Android app", "Scrum", 7),
    Squad("CP", "Claims Portal", "Claims self-service", "Scrum", 5),
    Squad("PA", "Partner API", "Partner integrations", "Scrum", 5),
    Squad("BO", "Back Office", "Internal operations tools", "Scrum", 4),
]

# commit level, completion ratio range, unplanned share range, cycle-time median (working days)
PROFILES = {
    "BW": (34, (0.86, 0.97), (0.04, 0.12), 3.5),
    "MA": (41, (0.62, 0.80), (0.05, 0.12), 5.0),
    "CP": (28, (0.60, 0.86), (0.30, 0.46), 3.0),
    "PA": (26, (0.70, 0.92), (0.05, 0.12), 8.5),
    "BO": (18, (0.85, 1.00), (0.05, 0.12), 3.5),
}

GOALS = {
    "BW": ["Cancellation flow behind a flag", "Faster search results page", "Price breakdown at checkout",
           "Accessible date picker", "Saved travellers", "Core Web Vitals on mobile"],
    "MA": ["Trip wallet first screens", "Offline policy documents", "Push for flight changes",
           "Login with passkeys", "In-app claims entry point", "Trip wallet sharing"],
    "CP": ["Document upload for claims", "Claim status timeline", "Refund API v2 contract",
           "Fraud flag in triage", "Faster claim form", "Refund API v2 first endpoint"],
    "PA": ["Partner onboarding checklist", "Rate limits per partner", "Trip data endpoint design",
           "Webhook retries", "Sandbox self-service", "Trip data endpoint build"],
    "BO": ["Refund queue view", "Agent notes on policies", "Bulk policy changes",
           "Partner billing setup", "Audit log export", "Refund automation rules"],
}


def _sprints(rng):
    out = []
    for sq in SQUADS:
        commit, (clo, chi), (ulo, uhi), _ = PROFILES[sq.code]
        for i, n in enumerate(range(CURRENT_SPRINT - 6, CURRENT_SPRINT)):
            committed = commit + rng.randint(-3, 3)
            ratio = rng.uniform(clo, chi)
            completed = min(committed, round(committed * ratio))
            unplanned = round(committed * rng.uniform(ulo, uhi))
            carried = committed - completed
            out.append(Sprint(sq.code, n, committed, completed, unplanned, carried, GOALS[sq.code][i],
                              completed / committed >= 0.85))
    return out


def _burndowns():
    # remaining points at the end of days 0..5 (day 0 = sprint start)
    return [
        Burndown("BW", 35, [35, 32, 28, 25, 21, 18]),
        Burndown("MA", 42, [42, 41, 39, 38, 36, 34]),
        Burndown("CP", 29, [29, 27, 31, 30, 33, 30]),   # unplanned work added mid-sprint
        Burndown("PA", 25, [25, 23, 22, 22, 22, 21]),   # blocked on an external dependency
        Burndown("BO", 18, [18, 16, 14, 13, 11, 9]),
    ]


def _cycle_times(rng):
    out = {}
    for sq in SQUADS:
        median = PROFILES[sq.code][3]
        out[sq.code] = sorted(max(1, round(rng.lognormvariate(0, 0.55) * median)) for _ in range(40))
    return out


def _impediments():
    return [
        Impediment("IMP-118", "PA", "Partner sandbox credentials not issued by the partner", date(2026, 11, 16), "Delivery manager with partner manager", "open"),
        Impediment("IMP-121", "MA", "Shared test environment down two days a week", date(2026, 11, 20), "IT platform", "open"),
        Impediment("IMP-123", "CP", "Production incidents pulling two developers off the sprint", date(2026, 11, 24), "Delivery manager with head of IT", "open"),
        Impediment("IMP-119", "BW", "Waiting for legal copy for the cancellation flow", date(2026, 11, 17), "Product manager, Booking", "resolved", date(2026, 11, 20)),
        Impediment("IMP-120", "MA", "App Store review rejected build 5.12", date(2026, 11, 18), "Mobile lead", "resolved", date(2026, 11, 20)),
        Impediment("IMP-122", "CP", "Design hand-off missing for refund screens", date(2026, 11, 23), "Design lead", "resolved", date(2026, 11, 24)),
    ]


def _milestones():
    D = Dependency
    return [
        Milestone("M1", "BW", "Core Web Vitals green on mobile", "Test", "Product manager, Booking", date(2026, 12, 18)),
        Milestone("M2", "BW", "New cancellation flow live", "Build", "Product manager, Booking", date(2027, 1, 20),
                  [D("Refund API v2", "CP", date(2027, 1, 8), "late", "forecast 15 Jan 2027")]),
        Milestone("M3", "BO", "Refund automation for agents", "Build", "Product manager, Operations", date(2027, 1, 27),
                  [D("Refund API v2", "CP", date(2027, 1, 8), "late", "forecast 15 Jan 2027")]),
        Milestone("M4", "MA", "App 6.0 with trip wallet", "Build", "Product manager, Mobile", date(2027, 2, 10),
                  [D("Trip data endpoint", "PA", date(2027, 1, 29), "blocked", "IMP-118")]),
        Milestone("M5", "CP", "Claims self-service upload", "Discovery", "Product manager, Claims", date(2027, 2, 24)),
        Milestone("M6", "PA", "Three new partners onboarded", "Build", "Product manager, Partners", date(2027, 3, 10),
                  [D("Partner billing setup", "BO", date(2027, 2, 19), "on_track")]),
    ]


def _deployments():
    return [
        Deployment(date(2026, 11, 30), "TEST", "BW", "3.41.0", "passed", None),
        Deployment(date(2026, 12, 1), "PROD", "BW", "3.40.2", "passed", True),
        Deployment(date(2026, 12, 2), "TEST", "MA", "5.13.0", "in_progress", None),
        Deployment(date(2026, 12, 3), "PROD", "CP", "2.8.0", "in_progress", False),
        Deployment(date(2026, 12, 9), "PROD", "MA", "5.13.0", "not_started", False),
        Deployment(date(2026, 12, 10), "PROD", "PA", "1.22.0", "blocked", False),
        Deployment(date(2026, 12, 14), "TEST", "BO", "4.5.0", "not_started", None),
    ]


def build(seed: int = 5) -> Company:
    rng = random.Random(seed)
    return Company(BRAND, AS_OF, CURRENT_SPRINT, CURRENT_DAY, SPRINT_LEN_DAYS, SQUADS, _sprints(rng),
                   _burndowns(), _cycle_times(rng), _impediments(), _milestones(), _deployments())
