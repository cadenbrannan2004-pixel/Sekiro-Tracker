from .inventory_reader import owned_weapon_ids

SKILLS = {
    "Shinobi Arts": {
        210000: ("Whirlwind Slash", 1),
        200100: ("Mid-air Deflection", 1),
        650000: ("A Shinobi's Karma: Body", 2),
        200500: ("Mid-air Combat Arts", 3),
        650100: ("A Shinobi's Karma: Mind", 3),
        660000: ("Breath of Life: Light", 5),
        200300: ("Mikiri Counter", 2),
        200400: ("Run and Slide", 1),
        620000: ("Suppress Presence", 2),
        660400: ("Shinobi Eyes", 3),
        620100: ("Suppress Sound", 3),
        200600: ("Vault Over", 2),
        211000: ("Shadowrush", 6),
    },
    "Prosthetic Arts": {
        301000: ("Chasing Slice", 1),
        301100: ("Fang and Blade", 2),
        200200: ("Mid-air Prosthetic Tool", 3),
        650200: ("Sculptor's Karma: Blood", 2),
        650300: ("Sculptor's Karma: Scars", 3),
        301200: ("Projected Force", 1),
        200000: ("Grappling Hook Attack", 1),
        310000: ("Nightjar Slash", 2),
        640000: ("Emma's Medicine: Potency", 4),
        310100: ("Nightjar Slash Reversal", 3),
        640100: ("Emma's Medicine: Aroma", 5),
        301300: ("Living Force", 4),
    },
    "Ashina Arts": {
        410000: ("Ichimonji", 2),
        660600: ("Ascending Carp", 2),
        660700: ("Descending Carp", 1),
        660200: ("Breath of Nature: Light", 2),
        660800: ("Flowing Water", 3),
        410100: ("Ichimonji: Double", 3),
        411000: ("Ashina Cross", 5),
    },
    "Temple Arts": {
        510000: ("Praying Strikes", 2),
        630000: ("Virtuous Deed", 3),
        510100: ("Praying Strikes - Exorcism", 3),
        630100: ("Most Virtuous Deed", 4),
        511000: ("Senpou Leaping Kicks", 3),
        660500: ("Devotion", 3),
        511100: ("High Monk", 4),
    },
    "Mushin Arts": {
        610100: ("Shadowfall", 6),
        611100: ("Spiral Cloud Passage", 9),
        612100: ("Empowered Mortal Draw", 5),
    },
}


def get_skills(slot_data: bytes) -> list[dict]:
    owned = owned_weapon_ids(slot_data)
    return [
        {
            "name": tree,
            "skills": [
                {"name": name, "points": points, "collected": None if owned is None else id in owned}
                for id, (name, points) in skills.items()
            ],
        }
        for tree, skills in SKILLS.items()
    ]
