from dataclasses import dataclass


@dataclass(frozen=True)
class RouteWarning:
    summary: str
    detail: str


ONE_ROUTE = "Can be missed on one story route"

BOSS_NEEDS_REFUSAL = RouteWarning(
    ONE_ROUTE,
    "Siding with Owl on the castle roof ends the run with the Shura ending. You'd miss this boss and the rest of the "
    "story, including Fountainhead Palace, until a later run.",
)

BOSS_NEEDS_OWL = RouteWarning(
    "Only found on one story route",
    "You only fight this boss if you side with Owl on the castle roof and take the Shura ending. "
    "You'd miss the rest of the story, including Fountainhead Palace, until a later run.",
)

OWL_FATHER = RouteWarning(
    f"{ONE_ROUTE}, or after a late boss",
    "Side with Owl, or beat the Divine Dragon without the Father's Bell Charm from Emma, and you lose this boss, the "
    "Purification ending and two prayer beads for the run. Beat him before the dragon, because guides disagree on "
    "whether you can after.",
)

SHURA_ENDING = RouteWarning(
    "This route gives up other things for the run",
    "This ending stops the run early. You'd miss the rest of the story, including Fountainhead Palace and the other "
    "three endings, until a later run.",
)

SEVERANCE_ENDING = RouteWarning(
    ONE_ROUTE,
    "Siding with Owl on the castle roof closes this ending for the run and leads to the Shura ending instead.",
)

PURIFICATION_ENDING = RouteWarning(
    f"{ONE_ROUTE}, or after a late boss",
    "Side with Owl, or beat the Divine Dragon without the Father's Bell Charm from Emma, and you lose this ending, Owl "
    "(Father) and two prayer beads for the run. Guides disagree on the order, so beat Lady Butterfly before you use the "
    "bell and Owl (Father) before the dragon.",
)

RETURN_ENDING = RouteWarning(
    f"{ONE_ROUTE}. Safest to finish before a late boss",
    "Siding with Owl closes this ending for the run. Finish the Divine Child's steps before you beat the Divine Dragon, "
    "because nobody knows the exact cutoff.",
)

FARMING_CHOICE = RouteWarning(
    "A story choice can close every late game route",
    "Siding with Owl on the castle roof ends the run with the Shura ending, so no late game routes open. Farm the mid "
    "game routes before you answer him.",
)

CHOICE_OPEN = RouteWarning(
    "A story choice decides the rest of this run",
    "If you side with Owl on the castle roof, you fight Emma and Isshin Ashina and get the Shura ending. "
    "You'd miss Fountainhead Palace, the other three endings, every Lapis Lazuli, seven boss achievements, "
    "one gourd seed and eight prayer beads until a later run. "
    "If you refuse, you fight Owl and go on to Fountainhead Palace, but you miss Emma and Isshin Ashina. "
    "The save only shows your answer once you beat the next boss.",
)

OWL_REFUSED = RouteWarning(
    "A story choice closed some of these",
    "You refused Owl, so Emma and Isshin Ashina are closed until New Game+.",
)

OWL_SIDED = RouteWarning(
    "A story choice closed some of these",
    "You sided with Owl, so Great Shinobi Owl, Owl (Father), True Corrupted Monk, Divine Dragon, "
    "Demon of Hatred and the Sword Saint are closed until New Game+.",
)

OWL_FATHER_LATE = RouteWarning(
    "May no longer be available",
    "You beat the Divine Dragon, so Owl (Father) is lost for this run without the Father's Bell Charm. "
    "With it, guides disagree on whether you can still fight him.",
)
