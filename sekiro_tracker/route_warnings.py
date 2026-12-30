from dataclasses import dataclass


@dataclass(frozen=True)
class RouteWarning:
    summary: str
    detail: str


ONE_ROUTE = "Can be missed on one story route"
OWL_LOSSES = "Fountainhead Palace, the other three endings, every Lapis Lazuli and seven boss achievements in all"

BOSS_NEEDS_REFUSAL = RouteWarning(
    ONE_ROUTE,
    "Siding with Owl on the castle roof ends the run at the Shura ending, without this boss. "
    f"That run gives up {OWL_LOSSES}. Refuse him to keep them, or come back for this boss in a later run.",
)

BOSS_NEEDS_OWL = RouteWarning(
    "Only found on one story route",
    "You only fight this boss if you side with Owl on the castle roof, which ends the run at the Shura ending. "
    f"That gives up {OWL_LOSSES} for that run. Refusing him leaves this boss for a later run.",
)

OWL_FATHER = RouteWarning(
    f"{ONE_ROUTE}, or after a late boss",
    "Siding with Owl on the castle roof loses this boss for the run. So does defeating the Divine Dragon "
    "without the Father's Bell Charm, which also loses the Purification ending and two prayer beads. "
    "Sources disagree on whether you can still fight him after the Divine Dragon once you hold the charm. "
    "Beating him first is the safe choice.",
)

SHURA_ENDING = RouteWarning(
    "This route gives up other things for the run",
    f"Siding with Owl on the castle roof ends the run here and gives up {OWL_LOSSES} for that run. "
    "They can be done in a later run.",
)

SEVERANCE_ENDING = RouteWarning(
    ONE_ROUTE,
    "Siding with Owl on the castle roof closes this ending for the run and leads to the Shura ending instead.",
)

PURIFICATION_ENDING = RouteWarning(
    f"{ONE_ROUTE}, or after a late boss",
    "Siding with Owl on the castle roof closes this ending for the run. So does defeating the Divine Dragon "
    "without the Father's Bell Charm, which also loses Owl (Father) and two prayer beads. "
    "Sources disagree on whether Owl (Father) can still be fought after the Divine Dragon, so beat him first. "
    "Some guides also say Lady Butterfly must be beaten before the charm can be used.",
)

RETURN_ENDING = RouteWarning(
    f"{ONE_ROUTE}. Safest to finish before a late boss",
    "Siding with Owl on the castle roof closes this ending for the run. Guides also advise finishing the "
    "Divine Child's steps before the Divine Dragon. The exact cutoff is unknown, and some players report "
    "finishing later steps afterwards. If you leave them too late, you may lose this ending for the run. "
    "Eating the rice ball and reporting back may not be required.",
)

CHOICE_OPEN = RouteWarning(
    "A story choice decides the rest of this run",
    "Owl asks you to side with him on the castle roof. Refusing leads to him, Fountainhead Palace and the "
    "Sword Saint, and closes Emma and Isshin Ashina for the run. Siding with him leads to those two and ends the run "
    f"at the Shura ending. That gives up {OWL_LOSSES}. Your answer can't be read from the save until you "
    "beat the first boss after it, so this stays open until then.",
)

OWL_REFUSED = RouteWarning(
    "A story choice closed some of these",
    "You refused Owl and beat him, so Emma and Isshin Ashina are closed until New Game+.",
)

OWL_SIDED = RouteWarning(
    "A story choice closed some of these",
    "You sided with Owl, so Great Shinobi Owl, Owl (Father), True Corrupted Monk, Divine Dragon, "
    "Demon of Hatred and the Sword Saint are closed until New Game+.",
)

OWL_FATHER_LATE = RouteWarning(
    "May no longer be available",
    "The Divine Dragon is beaten. Without the Father's Bell Charm, Owl (Father) is lost for this run. "
    "With it, sources disagree on whether you can still fight him.",
)
