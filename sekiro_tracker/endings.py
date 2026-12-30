"""
endings.py

Manual checklist definitions for Sekiro's four endings. This is
intentionally a self-reported checklist, not auto-read state.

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
    video: str = ""


ENDINGS: list[Ending] = [
    Ending("return", "Return Ending (Dragon's Homecoming)", [
        EndingRequirement("return_genichiro", "Defeated Genichiro, Way of Tomoe (rooftop)"),
        EndingRequirement("return_key_items", "Collected Holy Chapter: Infested, Lotus of the Palace, Shelter Stone, and Mortal Blade"),
        EndingRequirement("return_refuse_owl", "Refused Owl on the castle roof and defeated him"),
        EndingRequirement("return_rice", "Took Rice from the Divine Child three times, eating each one and resting before the next"),
        EndingRequirement("return_persimmon", "Gave the Divine Child the Persimmon and acquired Kuro's Rice"),
        EndingRequirement("return_rice_given", "Gave Kuro the rice, then rested"),
        EndingRequirement("return_sweet_rice_balls", "Acquired Sweet Rice Balls from Kuro "),
        EndingRequirement("return_rice_ball_eaten", "Ate a Sweet Rice Ball, then told the Divine Child about it"),
        EndingRequirement("return_infested_given", "Gave Holy Chapter: Infested to the Divine Child"),
        EndingRequirement("return_illusory_hall", "Spoke to the Divine Child in Illusory Hall"),
        EndingRequirement("return_dragons_return", "Acquired Holy Chapter: Dragon's Return and gave it to Divine Child"),
        EndingRequirement("return_serpent_viscera", "Collected both Serpent Viscera and gave it to Divine Child"),
        EndingRequirement("return_incense", "Finished Kuro's incense scene in his room"),
        EndingRequirement("return_frozen_tears", "Received Frozen Tears from Divine Child"),
        EndingRequirement("return_true_monk", "Defeated the True Corrupted Monk in Fountainhead Palace"),
        EndingRequirement("return_divine_dragon", "Defeated the Divine Dragon"),
        EndingRequirement("return_isshin", "Defeated Isshin, the Sword Saint"),
        EndingRequirement("return_choice", "Gave Kuro the Frozen Tears and Divine Dragon Tears"),
    ], warning=RETURN_ENDING, video="https://youtu.be/2TawfTBgX9I?si=s1Fdae2Wh9ZKg7MM&t=45"),
    Ending("purification", "Purification Ending", [
        EndingRequirement("purification_genichiro", "Defeated Genichiro, Way of Tomoe (rooftop)"),
        EndingRequirement("purification_key_items", "Collected Lotus of the Palace, Shelter Stone, and Mortal Blade"),
        EndingRequirement("purification_refuse_owl", "Refused Owl on the castle roof and defeated him"),
        EndingRequirement("purification_kuro", "Finished Kuro's dialogue in his room, then eavesdropped on him"),
        EndingRequirement("purification_emma_agreed", "Talked to Emma upstairs and agreed that Kuro must not die"),
        EndingRequirement("purification_tomoes_note", "Obtained Tomoe's Note and speak to Emma at the Old Grave Idol"),
        EndingRequirement("purification_temple_eavesdrop", "Eavesdropped on Emma and the Sculptor from behind the Dilapidated Temple"),
        EndingRequirement("purification_owl_father", "Obtained Father's Bell Charm and Defeated Owl (Father)"),
        EndingRequirement("purification_true_monk", "Defeated the True Corrupted Monk in Fountainhead Palace"),
        EndingRequirement("purification_divine_dragon", "Defeated the Divine Dragon"),
        EndingRequirement("purification_isshin", "Defeated Isshin, the Sword Saint"),
        EndingRequirement("purification_choice", "Gave Kuro Aromatic Flower and Divine Dragon's Tears"),
    ], warning=PURIFICATION_ENDING, video="https://youtu.be/2TawfTBgX9I?si=nm8o0stsaqEPhcVy&t=1164"),
    Ending("immortal_severance", "Immortal Severance Ending", [
        EndingRequirement("severance_genichiro", "Defeated Genichiro, Way of Tomoe (rooftop)"),
        EndingRequirement("severance_key_items", "Collected Lotus of the Palace, Shelter Stone, and Mortal Blade"),
        EndingRequirement("severance_choice", "Speak to Owl and chose to stay loyal to Kuro"),
        EndingRequirement("severance_owl", "Defeated Owl on the castle roof"),
        EndingRequirement("severance_true_monk", "Defeated the True Corrupted Monk in Fountainhead Palace"),
        EndingRequirement("severance_divine_dragon", "Defeated the Divine Dragon"),
        EndingRequirement("severance_isshin", "Defeated Isshin, the Sword Saint"),
        EndingRequirement("severance_final_choice", "Gave Kuro only the Divine Dragon Tears"),
    ], warning=SEVERANCE_ENDING, video="https://youtu.be/2TawfTBgX9I?si=ch34EY12FF7pO6o1&t=1010"),
    Ending("shura", "Shura Ending", [
        EndingRequirement("shura_genichiro", "Defeated Genichiro, Way of Tomoe (rooftop)"),
        EndingRequirement("shura_key_items", "Collected Lotus of the Palace and Shelter Stone"),
        EndingRequirement("shura_trigger", "Spoke to Owl and chose the Shura path through the Iron Code"),
        EndingRequirement("shura_final_boss", "Defeated Emma and Isshin Ashina"),
    ], warning=SHURA_ENDING, video="https://youtu.be/2TawfTBgX9I?si=8WMWbo9fVDchMrLd&t=441"),
]


_seen_ids: set[str] = set()
for _ending in ENDINGS:
    for _req in _ending.requirements:
        if _req.id in _seen_ids:
            raise ValueError(f"Duplicate ending requirement id: {_req.id!r}")
        _seen_ids.add(_req.id)
del _seen_ids
