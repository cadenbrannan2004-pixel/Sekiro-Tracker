"""
endings.py

Checklist definitions for Sekiro's four endings. The player ticks the
steps. Once Steam has an ending's achievement, that ending counts as
completed for the whole account, whatever was ticked.

"""

from dataclasses import dataclass

from .route_warnings import (
    PURIFICATION_ENDING,
    RETURN_ENDING,
    SEVERANCE_ENDING,
    SHURA_ENDING,
    RouteWarning,
)


@dataclass
class EndingRequirement:
    id: str
    text: str


@dataclass
class Ending:
    id: str
    name: str
    requirements: list[EndingRequirement]
    warning: RouteWarning
    achievement: str
    video: str = ""


ENDINGS: list[Ending] = [
    Ending("return", "Return Ending (Dragon's Homecoming)", [
        EndingRequirement("return_genichiro", "Beat Genichiro on the castle roof"),
        EndingRequirement("return_key_items", "Get the Mortal Blade from the Divine Child, the Lotus of the Palace past the Guardian Ape, and the Shelter Stone past the Corrupted Monk"),
        EndingRequirement("return_refuse_owl", "Meet Owl on the castle roof, stay loyal to Kuro, and beat him"),
        EndingRequirement("return_rice", "Ask the Divine Child for rice three times. Eat it and travel away each time, or she won't give you more"),
        EndingRequirement("return_persimmon", "When she gets sick, buy a persimmon from the merchant near the Shugendo idol (30 sen) and give it to her. She gives you Rice for Kuro"),
        EndingRequirement("return_rice_given", "Give Kuro the rice, then rest"),
        EndingRequirement("return_sweet_rice_balls", "Talk to Kuro again and take the Sweet Rice Ball"),
        EndingRequirement("return_rice_ball_eaten", "Eat it, then go tell the Divine Child about it"),
        EndingRequirement("return_infested_given", "Give her Holy Chapter: Infested. A monk by the Main Hall idol has it early on. Later it's at the bottom of the Temple Grounds pond, so you'll need to dive"),
        EndingRequirement("return_illusory_hall", "Rest until she's gone, then use the light in the Inner Sanctum and talk to her in the Halls of Illusion"),
        EndingRequirement("return_dragons_return", "Find Holy Chapter: Dragon's Return on a dead monk in the cave next to the Main Hall, and bring it to her"),
        EndingRequirement("return_serpent_viscera", "Bring her both Serpent Viscera. The fresh one comes from killing the Great Serpent, and the dried one is in the shrine past the poison valley. You'll need Puppeteer Ninjutsu"),
        EndingRequirement("return_incense", "Talk to Kuro until he has you use the incense burner"),
        EndingRequirement("return_frozen_tears", "Go back to the Divine Child. If her door is locked, listen at it, rest, and come back. She gives you the Frozen Tears"),
        EndingRequirement("return_true_monk", "Pray in the Wedding Cave to reach Fountainhead Palace, then beat the True Corrupted Monk"),
        EndingRequirement("return_divine_dragon", "Beat the Divine Dragon. Do everything above first to be safe"),
        EndingRequirement("return_isshin", "Beat Genichiro one last time, then Isshin, the Sword Saint"),
        EndingRequirement("return_choice", "Give Kuro the Divine Dragon's Tears and the Frozen Tears"),
    ], warning=RETURN_ENDING, achievement="Dragon's Homecoming", video="https://youtu.be/2TawfTBgX9I?si=s1Fdae2Wh9ZKg7MM&t=45"),
    Ending("purification", "Purification Ending", [
        EndingRequirement("purification_genichiro", "Beat Genichiro on the castle roof"),
        EndingRequirement("purification_key_items", "Get the Mortal Blade from the Divine Child, the Lotus of the Palace past the Guardian Ape, and the Shelter Stone past the Corrupted Monk"),
        EndingRequirement("purification_refuse_owl", "Meet Owl on the castle roof, stay loyal to Kuro, and beat him"),
        EndingRequirement("purification_kuro", "Talk to Kuro until he repeats himself, then listen in on him from around the corner in his room. If you can't, rest and try again. Some guides say this works before the Owl fight too"),
        EndingRequirement("purification_emma_agreed", "Rest, then find Emma up the stairs near the roof and agree that Kuro can't be allowed to die"),
        EndingRequirement("purification_tomoes_note", "Rest and talk to Emma again for Tomoe's Note, then meet her by the graves at the Old Grave idol"),
        EndingRequirement("purification_temple_eavesdrop", "Go behind the Dilapidated Temple and listen in on Emma and the Sculptor"),
        EndingRequirement("purification_bell_charm", "Ask Emma about what you heard and press her until she gives you the Father's Bell Charm. Do this before the Divine Dragon!"),
        EndingRequirement("purification_owl_father", "Offer the bell at the Buddha statue and beat Owl (Father)"),
        EndingRequirement("purification_true_monk", "Pray in the Wedding Cave to reach Fountainhead Palace, then beat the True Corrupted Monk"),
        EndingRequirement("purification_divine_dragon", "Beat the Divine Dragon"),
        EndingRequirement("purification_isshin", "Beat Genichiro one last time, then Isshin, the Sword Saint"),
        EndingRequirement("purification_choice", "Give Kuro the Divine Dragon's Tears and the Everblossom (it's called Aromatic Flower in some places)"),
    ], warning=PURIFICATION_ENDING, achievement="Purification", video="https://youtu.be/2TawfTBgX9I?si=nm8o0stsaqEPhcVy&t=1164"),
    Ending("immortal_severance", "Immortal Severance Ending", [
        EndingRequirement("severance_genichiro", "Beat Genichiro on the castle roof"),
        EndingRequirement("severance_key_items", "Get the Mortal Blade from the Divine Child, the Lotus of the Palace past the Guardian Ape, and the Shelter Stone past the Corrupted Monk"),
        EndingRequirement("severance_choice", "Meet Owl on the castle roof and stay loyal to Kuro"),
        EndingRequirement("severance_owl", "Beat Owl"),
        EndingRequirement("severance_true_monk", "Pray in the Wedding Cave to reach Fountainhead Palace, then beat the True Corrupted Monk"),
        EndingRequirement("severance_divine_dragon", "Beat the Divine Dragon"),
        EndingRequirement("severance_isshin", "Beat Genichiro one last time, then Isshin, the Sword Saint"),
        EndingRequirement("severance_final_choice", "Give Kuro only the Divine Dragon's Tears"),
    ], warning=SEVERANCE_ENDING, achievement="Immortal Severance", video="https://youtu.be/2TawfTBgX9I?si=ch34EY12FF7pO6o1&t=1010"),
    Ending("shura", "Shura Ending", [
        EndingRequirement("shura_genichiro", "Beat Genichiro on the castle roof"),
        EndingRequirement("shura_key_items", "Get the Lotus of the Palace past the Guardian Ape and the Shelter Stone past the Corrupted Monk. Bring the Mortal Blade too, because some guides say Owl won't show up without it"),
        EndingRequirement("shura_trigger", "Meet Owl on the castle roof and choose to obey the Iron Code"),
        EndingRequirement("shura_final_boss", "Beat Emma, then Isshin Ashina right after. You can't rest in between, so save your heals"),
    ], warning=SHURA_ENDING, achievement="Shura", video="https://youtu.be/2TawfTBgX9I?si=8WMWbo9fVDchMrLd&t=441"),
]


def completed_endings(achievements: dict[str, bool | None] | None) -> list[str]:
    return [ending.id for ending in ENDINGS if (achievements or {}).get(ending.achievement) is True]


_seen_ids: set[str] = set()
for _ending in ENDINGS:
    for _req in _ending.requirements:
        if _req.id in _seen_ids:
            raise ValueError(f"Duplicate ending requirement id: {_req.id!r}")
        _seen_ids.add(_req.id)
del _seen_ids
