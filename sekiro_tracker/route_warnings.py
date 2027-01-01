from dataclasses import dataclass


@dataclass(frozen=True)
class RouteWarning:
    summary: str
    detail: str


ONE_ROUTE = "Can be missed on one story route"
OWL_LOSSES = (
    "Fountainhead Palace, the other three endings, every Lapis Lazuli, seven boss achievements, "
    "one gourd seed and eight prayer beads"
)

BOSS_NEEDS_REFUSAL = RouteWarning(
    ONE_ROUTE,
    "If you side with Owl on the castle roof, the run ends with the Shura ending and you won't fight this boss. "
    f"You'd also miss {OWL_LOSSES}. Turn him down to keep all of that, or get this boss in a later run!",
)

BOSS_NEEDS_OWL = RouteWarning(
    "Only found on one story route",
    "You only fight this boss if you side with Owl on the castle roof, and that ends the run with the Shura ending. "
    f"You'd miss {OWL_LOSSES} this time around. Turn him down and this boss waits for a later run.",
)

OWL_FATHER = RouteWarning(
    f"{ONE_ROUTE}, or after a late boss",
    "You lose this boss for the run if you side with Owl, or if you beat the Divine Dragon before Emma gives you "
    "the Father's Bell Charm. That also costs you the Purification ending and two prayer beads. "
    "Some guides say you can still fight him after the dragon if you have the bell, and some say you can't, "
    "so beat him first!",
)

SHURA_ENDING = RouteWarning(
    "This route gives up other things for the run",
    f"This ending stops the run early, so you'd miss {OWL_LOSSES} this time around. "
    "You can still get them in a later run.",
)

SEVERANCE_ENDING = RouteWarning(
    ONE_ROUTE,
    "Siding with Owl on the castle roof closes this ending for the run and leads to the Shura ending instead.",
)

PURIFICATION_ENDING = RouteWarning(
    f"{ONE_ROUTE}, or after a late boss",
    "This ending is gone for the run if you side with Owl, or if you beat the Divine Dragon before Emma gives you "
    "the Father's Bell Charm. That also costs you Owl (Father) and two prayer beads. "
    "Beat Lady Butterfly first too, because some guides say the bell won't work until you do. "
    "Guides don't agree on fighting Owl (Father) after the dragon, so get him done before it.",
)

RETURN_ENDING = RouteWarning(
    f"{ONE_ROUTE}. Safest to finish before a late boss",
    "Side with Owl and this ending is gone for the run. Finish all of the Divine Child's steps before you beat "
    "the Divine Dragon too. Some players finished them later, but nobody knows the exact cutoff, so don't risk it. "
    "Eating the rice ball and telling her might not be needed, but it's quick.",
)

FARMING_CHOICE = RouteWarning(
    "A story choice can close every late game route",
    "If you side with Owl on the castle roof, the run ends with the Shura ending. You never reach Fountainhead Palace, "
    "the second Hirata Estate visit, or the second attack on the castle, so none of the late game routes open. "
    "Farm the mid game routes before you answer him. After that choice, one player still "
    "recommends the Hidden Forest ghosts for XP. We couldn't confirm the others.",
)

CHOICE_OPEN = RouteWarning(
    "A story choice decides the rest of this run",
    "Owl asks you to side with him on the castle roof. Turn him down and you fight him, then go on to "
    "Fountainhead Palace and the Sword Saint, but not Emma or Isshin Ashina. Side with him and you fight those two, "
    f"then the run ends with the Shura ending. You'd miss {OWL_LOSSES}. "
    "The save doesn't show your answer until you beat the next boss, so this stays open until then.",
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
    "The Divine Dragon is beaten. Without the Father's Bell Charm, Owl (Father) is lost for this run. "
    "With it, sources disagree on whether you can still fight him.",
)
