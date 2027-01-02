from dataclasses import asdict, dataclass, field

from .material_map import get_material_places
from .route_warnings import FARMING_CHOICE, RouteWarning


@dataclass(frozen=True)
class Stage:
    id: str
    name: str
    when: str
    warning: RouteWarning | None = None


@dataclass(frozen=True)
class Material:
    key: str
    need: int
    kind: str = "farm"
    note: str = ""
    gaps: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Route:
    id: str
    stage: str
    name: str
    goals: tuple[str, ...]
    idol: str
    area: str
    summary: str
    enemies: tuple[str, ...]
    drops: tuple[str, ...]
    first: str = ""
    xp: str = ""
    sen: str = ""
    time: str = ""
    ends: str = ""
    note: str = ""


STAGES = [
    Stage("early", "Early game", "Before Genichiro on the castle roof"),
    Stage("mid", "Mid game", "After Genichiro, before Fountainhead Palace"),
    Stage("late", "Late game", "From Fountainhead Palace on", FARMING_CHOICE),
]

ITEMS = {
    "scrap-iron": "Scrap Iron",
    "scrap-magnetite": "Scrap Magnetite",
    "adamantite-scrap": "Adamantite Scrap",
    "black-gunpowder": "Black Gunpowder",
    "yellow-gunpowder": "Yellow Gunpowder",
    "fulminated-mercury": "Fulminated Mercury",
    "lump-of-fat-wax": "Lump of Fat Wax",
    "lump-of-grave-wax": "Lump of Grave Wax",
    "lapis-lazuli": "Lapis Lazuli",
    "phantom-kunai": "Phantom Kunai",
    "pine-resin-ember": "Pine Resin Ember",
    "malcontents-ring": "Malcontent's Ring",
    "sen": "Sen",
    "skill-xp": "Skill XP",
    "pellet": "Pellet",
    "oil": "Oil",
    "dousing-powder": "Dousing Powder",
    "ministry-dousing-powder": "Ministry Dousing Powder",
    "divine-confetti": "Divine Confetti",
    "contact-medicine": "Contact Medicine",
    "antidote-powder": "Antidote Powder",
    "pacifying-agent": "Pacifying Agent",
    "eel-liver": "Eel Liver",
    "akos-sugar": "Ako's Sugar",
    "gokans-sugar": "Gokan's Sugar",
    "gachiins-sugar": "Gachiin's Sugar",
    "ungos-sugar": "Ungo's Sugar",
    "yasharikus-sugar": "Yashariku's Sugar",
    "fistful-of-ash": "Fistful of Ash",
    "ceramic-shard": "Ceramic Shard",
    "mibu-balloon-of-soul": "Mibu Balloon of Soul",
    "light-coin-purse": "Light Coin Purse",
    "bulging-coin-purse": "Bulging Coin Purse",
}

BOOSTS = [
    "Ring the Demon Bell in Senpou Temple for better item drops. Enemies get harder but give no extra XP.",
    "For two and a half minutes, a Mibu Possession Balloon improves item drops and a Mibu Balloon of Wealth gives 50% more sen.",
    "Virtuous Deed and Most Virtuous Deed, from the Senpou Esoteric Text, give more sen and items.",
    "Golden Vortex, the last Divine Abduction upgrade, makes enemies drop extra loot when it hits them.",
]

MATERIALS = [
    Material("scrap-iron", 91, note="Anayama sells it for 150 sen each, once you tell him what the Ashina samurai need."),
    Material("scrap-magnetite", 63, note="The Shugendo Memorial Mob in Senpou Temple sells 2, for 330 sen each."),
    Material("adamantite-scrap", 32, note="The Exiled Memorial Mob in Mibu Village sells 2, for 600 sen each.", gaps={
        "early": "Only one wiki says it drops this early.",
    }),
    Material("black-gunpowder", 30, note="Anayama sells it for 150 sen each, once you tell him what the Ashina samurai need.", gaps={
        "late": "Buy it, or go back to the Gun Fort.",
    }),
    Material("yellow-gunpowder", 29, note="The Toxic Memorial Mob in Sunken Valley sells 2, for 270 sen each.", gaps={
        "early": "Gunners rarely drop it this early.",
    }),
    Material("fulminated-mercury", 19, note="You can also pick up to seven in a run, most of them late.", gaps={
        "early": "No guide lists it this early.",
    }),
    Material("lump-of-fat-wax", 40, gaps={
        "early": "It may not drop until you beat Genichiro on the castle roof.",
    }),
    Material("lump-of-grave-wax", 17, note="Doujun in the Abandoned Dungeon gives you 2 for the Red Carp Eyes.", gaps={
        "early": "A few enemies can drop it, but very rarely.",
        "mid": "A few enemies can drop it, but very rarely.",
    }),
    Material("lapis-lazuli", 10, "scarce"),
    Material("phantom-kunai", 1, "once", "Buy it from Anayama, near the Outskirts Wall - Stairway idol, for 3,000 sen. If he's gone, the Offering Box at the Dilapidated Temple sells it for 4,500 sen."),
    Material("pine-resin-ember", 1, "once", "From the Mibu Village idol, swim to the dock on the right. It's on the roof of the last house down the side road."),
    Material("malcontents-ring", 1, "once", "Finish the Headless Ape in the Guardian Ape's Burrow with the Mortal Blade. Leave, come back, and beat the Shichimen Warrior there."),
    Material("sen", 35700, "reward", "You lose half your sen when you die, so keep it in coin purses."),
    Material("skill-xp", 125, "reward", "Each point costs more XP than the last, about 2.9 million in total, so save most of the farming for late game."),
]

ROUTES = [
    Route(
        "castle-gate-early", "early", "Rats past the Castle Gate", ("skill-xp",),
        "Ashina Castle Gate", "Ashina Outskirts",
        "The route climbs past the gunner on the stairs and over the gate to the rats in the field on the right.",
        ("Senpou assassins (rats)",),
        ("pellet", "gachiins-sugar", "scrap-iron", "contact-medicine", "black-gunpowder"),
        first="Beat Gyoubu. The Loaded Axe from Hirata Estate makes this much faster, because it breaks the rats' hats.",
        xp="About 280 to 300 each run", time="About 30 seconds",
        ends="The rats may leave when the area changes late in the story.",
    ),
    Route(
        "senpou-early", "early", "Senpou Temple monks", ("skill-xp", "sen"),
        "Senpou Temple, Mt. Kongo", "Senpou Temple, Mt. Kongo",
        "The route follows the path up, with Divine Abduction for the groups of monks around the stairs. Walk back or use a Homeward Idol to rest.",
        ("Senpou monks",),
        ("akos-sugar", "ungos-sugar", "lump-of-fat-wax", "black-gunpowder"),
        first="Take the Large Fan to the Sculptor for Divine Abduction. It's at the statue in the Long-arm Centipede's room, past the Gun Fort idol.",
        note="The Golden Vortex upgrade is optional.",
        xp="87 for each monk, about 1,100 in one player's run", sen="About 450 in the same run", time="Under 2 minutes",
    ),
    Route(
        "hirata-bandits-early", "early", "Hirata Estate bandits", ("sen", "black-gunpowder"),
        "Hirata Audience Chamber", "Hirata Estate",
        "The route runs between the Hirata Audience Chamber and Hirata Estate - Main Hall idols, through the bandits where you fought Juzou and the group across the pond.",
        ("Bandits",),
        ("black-gunpowder*", "scrap-iron", "pellet", "oil", "dousing-powder", "ceramic-shard"),
        first="Beat Juzou the Drunkard to reach this idol.",
        xp="About 35 for each bandit", sen="About 200 a minute, from one guide", time="Under 2 minutes each way",
        ends="Gone once you start the second visit to Hirata Estate.",
    ),
    Route(
        "hirata-spears-early", "early", "Hirata Estate spear monks", ("scrap-iron",),
        "Hirata Estate - Main Hall", "Hirata Estate",
        "The route goes down the well and through a cave to two spear monks in the bamboo. Wall jump up the well to get back.",
        ("White Spear Monk", "Blue Spear Monk", "Bandit"),
        ("scrap-iron*", "gokans-sugar", "bulging-coin-purse"),
        first="Reach the Main Hall idol. The Mikiri Counter skill is optional, but it makes both fights short.",
        ends="The second visit to Hirata Estate may change these two, so farm them before it.",
        note="Iron may stop dropping after 10 to 20. If it does, play on for a while or buy the rest.",
    ),
    Route(
        "antechamber-early", "early", "Ashina Castle samurai", ("skill-xp", "scrap-magnetite"),
        "Upper Tower - Antechamber", "Ashina Castle",
        "The route goes upstairs to three samurai and an old maid who can raise the alarm.",
        ("Fencers (blue-robed samurai)", "Old Maid"),
        ("scrap-magnetite*", "scrap-iron", "adamantite-scrap", "pellet", "divine-confetti"),
        first="Get inside Ashina Castle.",
        xp="79 for each samurai", sen="31 for each samurai", time="About 30 seconds for the first three",
        ends="Changes once the castle is attacked for the first time.",
        note="Magnetite is rare, maybe 1 in 30 even with every boost. Only one wiki lists Adamantite here.",
    ),
    Route(
        "hidden-forest-mid", "mid", "Hidden Forest ghosts", ("skill-xp",),
        "Hidden Forest", "Ashina Depths",
        "The route grapples across the cliff behind the idol to two Nightjar ghosts.",
        ("Nightjar ghosts",),
        ("yasharikus-sugar",),
        first="Get the Mortal Blade, and play until it's evening in the game. If the ghosts are missing or weaker, beat more main bosses first.",
        xp="620 for each, about 1,240 each run", sen="None", time="20 to 30 seconds",
        note="Players disagree on what makes the ghosts appear. One wiki says to beat Genichiro, then two of the Folding Screen Monkeys, the Guardian Ape and the Corrupted Monk.",
    ),
    Route(
        "senpou-mid", "mid", "Senpou Temple monks for wax", ("lump-of-fat-wax", "sen"),
        "Senpou Temple, Mt. Kongo", "Senpou Temple, Mt. Kongo",
        "The route follows the path up through every monk, because the unarmed ones drop the wax. Walk back or use a Homeward Idol to rest.",
        ("Senpou monks",),
        ("lump-of-fat-wax*", "akos-sugar", "ungos-sugar", "black-gunpowder"),
        first="Beat Genichiro on the castle roof. The wax may not drop before that fight.",
        xp="87 for each monk", sen="About 450 to 1,000, from two players", time="About 2 minutes",
        note="Use Bestowal Ninjutsu or Divine Abduction on the groups.",
    ),
    Route(
        "mibu-village-mid", "mid", "Mibu Village ninja and villagers", ("skill-xp", "sen"),
        "Mibu Village", "Ashina Depths",
        "The route runs down to a purple ninja by the wall. For more sen, go on to the villagers by the first houses and the water.",
        ("Interior Ministry Ninja", "Mibu villagers"),
        ("scrap-iron", "scrap-magnetite", "adamantite-scrap", "lump-of-fat-wax", "black-gunpowder", "dousing-powder", "ministry-dousing-powder", "pacifying-agent", "fistful-of-ash", "ceramic-shard"),
        first="Reach the Mibu Village idol. Gachiin's Sugar or the quiet footsteps skill helps if the ninja keeps turning around.",
        xp="784 for the ninja", time="About 30 seconds for the ninja alone",
        note="More villagers hide under the petals further in, so stop before them.",
    ),
    Route(
        "antechamber-mid", "mid", "Ashina Castle after the first attack", ("skill-xp", "scrap-magnetite", "adamantite-scrap"),
        "Upper Tower - Antechamber", "Ashina Castle",
        "The route takes the samurai in the room on the right and the purple ninja on the walkway. A longer run adds two more ninjas below.",
        ("Fencer (blue-robed samurai)", "Interior Ministry Ninjas"),
        ("scrap-magnetite*", "adamantite-scrap*", "scrap-iron", "lump-of-fat-wax", "black-gunpowder", "yellow-gunpowder", "gokans-sugar", "pellet", "divine-confetti", "contact-medicine", "dousing-powder", "ministry-dousing-powder", "pacifying-agent"),
        first="Get the Lotus of the Palace, the Shelter Stone and the Mortal Blade, though guides disagree on the blade. Once the castle is attacked, unlock this idol again.",
        xp="About 700 for the first two", time="Under 30 seconds for the first two",
        ends="Changes once the castle is attacked for the second time.",
        note="Don't break the walls around the room, or the ninjas see you coming until you travel away and back. Only one guide lists Yellow Gunpowder here.",
    ),
    Route(
        "main-hall-mid", "mid", "Guards outside the Main Hall", ("scrap-iron", "scrap-magnetite", "adamantite-scrap"),
        "Main Hall", "Senpou Temple, Mt. Kongo",
        "Two guards stand back to back outside the door. Backstab one, use Bloodsmoke to get the other, and rest inside, where they can't follow.",
        ("Spear Adepts (straw coats and twin blades)",),
        ("scrap-iron*", "scrap-magnetite*", "adamantite-scrap*", "gokans-sugar", "light-coin-purse", "bulging-coin-purse"),
        first="Beat Genichiro on the castle roof for Bloodsmoke. Use Gachiin's Sugar and crouch before you leave the hall. For Magnetite and Adamantite, ring the Demon Bell and learn Virtuous Deed too.",
        xp="186 for each guard", sen="52 for each guard",
        note="Players disagree on how often Magnetite and Adamantite drop. Adamantite may not drop until you beat the Guardian Ape.",
    ),
    Route(
        "gun-fort-mid", "mid", "Gun Fort gunners", ("black-gunpowder", "yellow-gunpowder"),
        "Gun Fort", "Sunken Valley",
        "A short loop through the three closest gunners and the crier with the candle, who can drop Fat Wax.",
        ("Sunken Valley gunners",),
        ("black-gunpowder*", "yellow-gunpowder*", "fulminated-mercury", "lump-of-fat-wax", "antidote-powder", "pellet"),
        first="Ring the Demon Bell. If you don't get Yellow Gunpowder, beat more main bosses first.",
        xp="160 to 297 for each gunner, about 1,600 a minute in players' videos",
        note="Use Divine Abduction in the tunnel if the last gunner spots you.",
    ),
    Route(
        "poison-pool-mid", "mid", "Poison Pool cannoneers", ("fulminated-mercury", "yellow-gunpowder"),
        "Poison Pool", "Ashina Depths",
        "The route goes up the wall above the idol and across the trees on the right to three cannoneers.",
        ("Sunken Valley cannoneers",),
        ("fulminated-mercury*", "yellow-gunpowder*", "black-gunpowder", "antidote-powder", "light-coin-purse"),
        first="Ring the Demon Bell, or Mercury may not drop. If normal gunners are here instead, beat the Guardian Ape in Sunken Valley first.",
        xp="About 900 each run, from one player", time="About 40 seconds",
        note="Players disagree on whether Mercury drops this early. The late routes are much better.",
    ),
    Route(
        "castle-stairs-late", "late", "Golden Vortex on the castle stairs", ("fulminated-mercury", "yellow-gunpowder"),
        "Ashina Castle", "Ashina Castle",
        "The route goes up the stairs to a group of red guards, where Golden Vortex takes their loot without killing them.",
        ("Red Guards",),
        ("fulminated-mercury*", "yellow-gunpowder*", "oil", "pellet"),
        first="Beat the Divine Dragon to start the second attack, then unlock this idol again at the bottom of the castle stairs, not Ashina Castle Gate. You also need the Golden Vortex upgrade and Spirit Emblems.",
        xp="None, unless you kill them",
    ),
    Route(
        "stairway-late", "late", "Red guards on the outskirts stairs", ("skill-xp", "sen", "fulminated-mercury", "yellow-gunpowder"),
        "Outskirts Wall - Stairway", "Ashina Outskirts",
        "The route goes past two gunners at the tower and through the gate to three more guards, one with a flamethrower. Go back over the roof to rest.",
        ("Red Guards",),
        ("fulminated-mercury*", "yellow-gunpowder*", "ministry-dousing-powder", "oil", "gachiins-sugar", "pellet", "scrap-magnetite"),
        first="Beat the Divine Dragon to start the second attack, then unlock this idol again.",
        xp="About 3,970 each run in a first playthrough", sen="About 690 each run with Most Virtuous Deed", time="About 40 seconds",
        note="Mercury dropped once every two runs for one guide, and every six for another player.",
    ),
    Route(
        "antechamber-late", "late", "Ashina Castle after the second attack", ("skill-xp", "scrap-magnetite", "adamantite-scrap"),
        "Upper Tower - Antechamber", "Ashina Castle",
        "The route goes upstairs and right to one purple ninja, where a samurai used to be.",
        ("Interior Ministry Ninja",),
        ("scrap-magnetite*", "adamantite-scrap*", "scrap-iron", "lump-of-fat-wax", "black-gunpowder", "yellow-gunpowder", "dousing-powder", "ministry-dousing-powder", "pacifying-agent"),
        first="Beat the Divine Dragon to start the second attack, then unlock this idol again.",
        xp="About 1,050 each run in a first playthrough", time="About 15 seconds",
        note="Only one guide lists Yellow Gunpowder here.",
    ),
    Route(
        "hirata-second-late", "late", "Hirata Estate, second visit", ("skill-xp", "sen", "scrap-iron", "scrap-magnetite", "adamantite-scrap"),
        "Hirata Audience Chamber", "Hirata Estate",
        "A spear monk walks past the corner behind the idol. Backstab him and go back to rest.",
        ("Blue Spear Monk",),
        ("scrap-iron*", "scrap-magnetite*", "adamantite-scrap*", "gokans-sugar", "bulging-coin-purse"),
        first="Get the Father's Bell Charm before you beat the Divine Dragon, with the Purification steps on the Endings page. Visit before the dragon too, because guides disagree on what still works after. Beat Juzou there, unlock this idol, and ring the Demon Bell.",
        xp="880 each run", sen="132 each run", time="About 15 seconds",
    ),
    Route(
        "feeding-grounds-late", "late", "Okami Warrior by the lake", ("skill-xp", "sen", "scrap-magnetite", "adamantite-scrap"),
        "Feeding Grounds", "Fountainhead Palace",
        "An Okami Warrior sits across from the idol, near the bridge over the lake. Jump over and backstab her as she stands up.",
        ("Elite Okami Warrior",),
        ("scrap-magnetite*", "adamantite-scrap*", "pellet", "eel-liver", "mibu-balloon-of-soul"),
        first="Reach the Feeding Grounds idol. You can do this before the Divine Dragon.",
        xp="1,060 each run", sen="130 each run", time="About 20 seconds",
    ),
    Route(
        "flower-viewing-late", "late", "Nobles by the Flower Viewing Stage", ("lump-of-grave-wax", "lump-of-fat-wax"),
        "Flower Viewing Stage", "Fountainhead Palace",
        "The route goes back through the doors behind the idol to a Palace Noble. A longer run adds the warrior and second noble nearby.",
        ("Palace Nobles", "Okami Warrior"),
        ("lump-of-grave-wax*", "lump-of-fat-wax*", "pellet", "scrap-magnetite", "adamantite-scrap", "eel-liver", "mibu-balloon-of-soul"),
        first="Reach the Flower Viewing Stage idol. Use the Demon Bell and a Mibu Possession Balloon.",
        xp="530 for each noble", sen="87 for each noble", time="Under 10 seconds for the first noble",
        note="Stay out of sight of the nobles' flutes, because they make you old and slow. Grave Wax is rare, maybe 1 in 20.",
    ),
]


def get_farming() -> dict:
    routes = []
    for route in ROUTES:
        drops = [{"key": drop.rstrip("*"), "farm": drop.endswith("*")} for drop in route.drops]
        routes.append({**asdict(route), "drops": drops})
    return {
        "stages": [asdict(stage) for stage in STAGES],
        "items": ITEMS,
        "boosts": BOOSTS,
        "materials": [asdict(material) for material in MATERIALS],
        "routes": routes,
        "places": get_material_places(),
    }
