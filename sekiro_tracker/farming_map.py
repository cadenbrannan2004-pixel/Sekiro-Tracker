from dataclasses import asdict, dataclass, field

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
    steps: tuple[str, ...]
    enemies: tuple[str, ...]
    drops: tuple[str, ...]
    first: str = ""
    xp: str = ""
    sen: str = ""
    time: str = ""
    ends: str = ""
    note: str = ""


STAGES = [
    Stage("early", "Early game", "From the start until you beat Genichiro on the castle roof"),
    Stage("mid", "Mid game", "After Genichiro on the castle roof, until you can reach Fountainhead Palace"),
    Stage("late", "Late game", "Once you can reach Fountainhead Palace", FARMING_CHOICE),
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
    "Ring the Demon Bell in Senpou Temple for better item drops. It makes enemies harder, and it doesn't raise XP.",
    "A Mibu Possession Balloon improves item drops, and a Mibu Balloon of Wealth gives 50% more sen. Each lasts two and a half minutes.",
    "Virtuous Deed and Most Virtuous Deed, from the Senpou Esoteric Text, give more sen and more items. They count toward your 125 skill points anyway.",
    "Golden Vortex, the last Divine Abduction upgrade, makes enemies drop an extra set of loot when it hits them.",
]

MATERIALS = [
    Material("scrap-iron", 91, note="Too slow? Anayama sells it for 150 sen each, once you tell him what the Ashina samurai need. More merchants sell it later in the story."),
    Material("scrap-magnetite", 63, note="The Shugendo Memorial Mob in Senpou Temple sells 2, for 330 sen each."),
    Material("adamantite-scrap", 32, note="The Exiled Memorial Mob in Mibu Village sells 2, for 600 sen each.", gaps={
        "early": "One wiki says the samurai in Ashina Castle drop it, but we found nobody farming it this early. Wait for mid game.",
    }),
    Material("black-gunpowder", 30, note="Anayama sells it for 150 sen each, once you tell him what the Ashina samurai need.", gaps={
        "late": "Buy it for 150 sen each, or go back to the Gun Fort route from mid game.",
    }),
    Material("yellow-gunpowder", 29, note="The Toxic Memorial Mob in Sunken Valley sells 2, for 270 sen each.", gaps={
        "early": "Gunners can drop it, but it's rare this early. Start in mid game, after you beat Genichiro on the castle roof.",
    }),
    Material("fulminated-mercury", 19, note="This is the slowest one. Up to seven can also be picked up in a run, most of them late.", gaps={
        "early": "We found no sign of it dropping this early. Try again in mid game.",
    }),
    Material("lump-of-fat-wax", 40, gaps={
        "early": "One player ran the Senpou Temple route four or five times before Genichiro on the castle roof and got none. Start there right after you beat him.",
    }),
    Material("lump-of-grave-wax", 17, note="Doujun in the Abandoned Dungeon gives you 2 for the Red Carp Eyes.", gaps={
        "early": "Nothing you can reach yet is worth farming for it. Wait for late game.",
        "mid": "Some Senpou monks and the bell ringer near the Water Mill can drop it, but very rarely. Wait for late game.",
    }),
    Material("lapis-lazuli", 10, "scarce"),
    Material("phantom-kunai", 1, "once", "Buy it from Anayama, near the Outskirts Wall - Stairway idol, for 3,000 sen. You can't miss it: if he's gone, the Offering Box at the Dilapidated Temple sells it for 4,500 sen."),
    Material("pine-resin-ember", 1, "once", "It's on the roof of the last house, down the side road in Mibu Village. From the Mibu Village idol, swim to the dock on the right to get there. We found no way to miss it."),
    Material("malcontents-ring", 1, "once", "Beat the Headless Ape in the Guardian Ape's Burrow and finish it with the Mortal Blade. Leave, come back, and beat the Shichimen Warrior there. We found no way to miss it."),
    Material("sen", 35700, "reward", "This pays for all 30 upgrades. You lose half your sen when you die, so keep it in coin purses."),
    Material("skill-xp", 125, "reward", "These are the points for all 42 skills. Each one costs more XP than the last, up to about 2.9 million in total, so save most of the farming for late game."),
]

ROUTES = [
    Route(
        "castle-gate-early", "early", "Rats past the Castle Gate", ("skill-xp",),
        "Ashina Castle Gate", "Ashina Outskirts",
        ("Go up the stairs and past the gunner.", "Grapple onto the gate and turn right to the rats in the field.", "Kill them with the axe or running attacks before they spread out.", "Run back and rest at the Ashina Castle Gate idol."),
        ("Senpou assassins (rats)",),
        ("pellet", "gachiins-sugar", "scrap-iron", "contact-medicine", "black-gunpowder"),
        first="Beat Gyoubu. The Loaded Axe from Hirata Estate makes it much faster, because it breaks their hats.",
        xp="About 280 to 300 each run", time="About 30 seconds",
        ends="The area changes late in the story. We couldn't confirm if the rats stay.",
    ),
    Route(
        "hirata-bandits-early", "early", "Hirata Estate bandits", ("sen", "black-gunpowder"),
        "Hirata Audience Chamber", "Hirata Estate",
        ("Go back through the building and backstab the two bandits in the hall.", "Sneak up behind the group outside, where you fought Juzou. Kill the archer first.", "Cross the pond and do the same to the second group, archers first. Skip this part if you want a quicker run.", "Go back and rest at the Hirata Audience Chamber idol."),
        ("Bandits",),
        ("black-gunpowder*", "scrap-iron", "pellet", "oil", "dousing-powder", "ceramic-shard"),
        first="Beat Juzou the Drunkard to reach this idol.",
        xp="About 35 for each bandit", sen="About 200 a minute, from one guide", time="Up to 3 minutes for both groups",
        ends="Once you start the second visit to Hirata Estate later in the story. Different enemies wait here then.",
    ),
    Route(
        "hirata-spears-early", "early", "Hirata Estate spear monks", ("scrap-iron",),
        "Hirata Estate - Main Hall", "Hirata Estate",
        ("Go back to the well, drop into the water, and follow the cave out to the bamboo.", "Kill the bandit with the torch on the way.", "Fight the two spear monks in the bamboo. Use the Mikiri Counter when they thrust.", "Go back through the cave, wall jump up the well, and rest at the Hirata Estate - Main Hall idol."),
        ("White Spear Monk", "Blue Spear Monk", "Bandit"),
        ("scrap-iron*", "gokans-sugar", "bulging-coin-purse"),
        first="Reach the Main Hall idol. The Mikiri Counter skill isn't required, but it makes both fights short.",
        ends="The second visit to Hirata Estate, later in the story, changes the enemies past the bridge. We couldn't confirm if these two stay, so farm them before it.",
        note="One player got 10 to 20 here before it dried up. If it stops, play on for a while or buy the rest.",
    ),
    Route(
        "antechamber-early", "early", "Ashina Castle samurai", ("skill-xp", "scrap-magnetite"),
        "Upper Tower - Antechamber", "Ashina Castle",
        ("Go upstairs and backstab the samurai in the room on the right.", "Wait for the one on the walkway to turn around, and backstab him too.", "Cross over and kill the old maid before she raises the alarm, then the samurai in the corner room.", "Run back and rest at the Upper Tower - Antechamber idol."),
        ("Fencers (blue-robed samurai)", "Old Maid"),
        ("scrap-magnetite*", "scrap-iron", "adamantite-scrap", "pellet", "divine-confetti"),
        first="Get inside Ashina Castle. You can do this before Genichiro.",
        xp="79 for each samurai", sen="31 for each samurai", time="About 30 seconds for the first three",
        ends="Once the castle is attacked for the first time. This idol has a different route then.",
        note="Magnetite is rare here. One guide guesses 1 in 30, even with every boost. Only one wiki lists Adamantite here.",
    ),
    Route(
        "senpou-early", "early", "Senpou Temple monks", ("skill-xp", "sen"),
        "Senpou Temple, Mt. Kongo", "Senpou Temple, Mt. Kongo",
        ("Follow the path up and backstab the first three monks.", "Charge Divine Abduction, then run into the middle of the monks on the stairs. They vanish and leave their loot.", "Do the same to the groups below, then backstab the last two.", "Use a Homeward Idol, or walk back and rest at the Senpou Temple, Mt. Kongo idol."),
        ("Senpou monks",),
        ("akos-sugar", "ungos-sugar", "lump-of-fat-wax", "black-gunpowder"),
        first="Get the Large Fan from the Long-arm Centipede in the Gun Fort, and give it to the Sculptor for Divine Abduction.",
        xp="87 for each monk, about 1,100 in one player's run", sen="About 450 in the same run", time="Under 2 minutes",
    ),
    Route(
        "senpou-mid", "mid", "Senpou Temple monks for wax", ("lump-of-fat-wax", "sen"),
        "Senpou Temple, Mt. Kongo", "Senpou Temple, Mt. Kongo",
        ("Jump down to the left and follow the path up.", "Kill every monk on the way. The unarmed ones drop the wax.", "Divine Abduction clears whole groups at once if you have it.", "Use a Homeward Idol, or walk back and rest at the Senpou Temple, Mt. Kongo idol."),
        ("Senpou monks",),
        ("lump-of-fat-wax*", "akos-sugar", "ungos-sugar", "black-gunpowder"),
        first="Beat Genichiro on the castle roof. Before that, this wax almost never drops here.",
        xp="87 for each monk", sen="About 450 to 1,000, from two players", time="About 2 minutes",
    ),
    Route(
        "main-hall-mid", "mid", "Guards outside the Main Hall", ("scrap-iron", "scrap-magnetite", "adamantite-scrap"),
        "Main Hall", "Senpou Temple, Mt. Kongo",
        ("Use Gachiin's Sugar and crouch before you leave the hall.", "Backstab one of the two guards standing back to back outside the door.", "Use Bloodsmoke right away, walk around, and backstab the other one.", "Go back inside, where they can't follow, and rest at the Main Hall idol."),
        ("Spear Adepts (straw coats and twin blades)",),
        ("scrap-iron*", "scrap-magnetite*", "adamantite-scrap*", "gokans-sugar", "light-coin-purse", "bulging-coin-purse"),
        first="Beat Genichiro on the castle roof for Bloodsmoke. For Magnetite and Adamantite, ring the Demon Bell and learn Virtuous Deed too. Without the skill, one player only got iron.",
        xp="186 for each guard", sen="52 for each guard",
        note="Iron is common. Players disagree on the other two, from almost every kill to nearly never, so come back later if they don't drop. Some say Adamantite only starts after you beat the Guardian Ape, but that isn't certain.",
    ),
    Route(
        "mibu-village-mid", "mid", "Mibu Village ninja and villagers", ("skill-xp", "sen"),
        "Mibu Village", "Ashina Depths",
        ("Run down from the idol and hug the wall to backstab the purple ninja.", "For more sen, kill the villagers by the first houses and the water.", "Stop before the villagers hidden under the petals further in.", "Go back and rest at the Mibu Village idol."),
        ("Interior Ministry Ninja", "Mibu villagers"),
        ("scrap-iron", "scrap-magnetite", "adamantite-scrap", "lump-of-fat-wax", "black-gunpowder", "dousing-powder", "ministry-dousing-powder", "pacifying-agent", "fistful-of-ash", "ceramic-shard"),
        first="Use Gachiin's Sugar or the quiet footsteps skill if he keeps turning around.",
        xp="784 for the ninja", time="About 30 seconds for the ninja alone",
    ),
    Route(
        "hidden-forest-mid", "mid", "Hidden Forest ghosts", ("skill-xp",),
        "Hidden Forest", "Ashina Depths",
        ("Turn around at the idol, go to the cliff, and grapple across.", "You land behind the first ghost, so backstab it.", "Rush the second ghost and keep attacking until it breaks.", "Grapple back and rest at the Hidden Forest idol."),
        ("Nightjar ghosts",),
        ("yasharikus-sugar",),
        first="Get the Mortal Blade, and play until it's evening in the game. If the ghosts aren't here yet, or are weaker ones, beat more of the main bosses and come back.",
        xp="620 for each, about 1,240 each run", sen="None", time="20 to 30 seconds",
        note="Players don't agree on what makes these ghosts appear. One wiki says you need three of Genichiro, the Folding Screen Monkeys, the Guardian Ape, and the Corrupted Monk, with Genichiro first. Only that wiki names Yashariku's Sugar as the drop.",
    ),
    Route(
        "antechamber-mid", "mid", "Ashina Castle after the first attack", ("skill-xp", "scrap-magnetite", "adamantite-scrap"),
        "Upper Tower - Antechamber", "Ashina Castle",
        ("Backstab the samurai in the room on the right.", "Walk up behind the purple ninja on the walkway and backstab him.", "Stop here for a safe run, or drop down to two more ninjas. Backstab one, use Bloodsmoke, and backstab the other.", "Run back or use a Homeward Idol, and rest at the Upper Tower - Antechamber idol."),
        ("Fencer (blue-robed samurai)", "Interior Ministry Ninjas"),
        ("scrap-magnetite*", "adamantite-scrap*", "scrap-iron", "lump-of-fat-wax", "black-gunpowder", "yellow-gunpowder", "gokans-sugar", "pellet", "divine-confetti", "contact-medicine", "dousing-powder", "ministry-dousing-powder", "pacifying-agent"),
        first="The attack starts once you have the Lotus of the Palace and the Shelter Stone. Bring the Mortal Blade too, because some guides say you need it. Unlock this idol again on your way back up.",
        xp="About 700 for the first two", time="Under 30 seconds for the first two",
        ends="Once the castle is attacked for the second time. This idol has a different route then.",
        note="Don't break the walls around the room, or the ninjas will see you coming. If you do, travel somewhere else and come back. Only one guide lists Yellow Gunpowder here.",
    ),
    Route(
        "gun-fort-mid", "mid", "Gun Fort gunners", ("black-gunpowder", "yellow-gunpowder"),
        "Gun Fort", "Sunken Valley",
        ("Leave the idol room and backstab the closest gunner.", "Do the same to the other two close by. Backstab them while they reload.", "Kill the crier with the candle if he's close, because he can drop Fat Wax.", "Run back and rest at the Gun Fort idol."),
        ("Sunken Valley gunners",),
        ("black-gunpowder*", "yellow-gunpowder*", "fulminated-mercury", "lump-of-fat-wax", "antidote-powder", "pellet"),
        first="Ring the Demon Bell. If you don't get Yellow Gunpowder, beat more of the main bosses and come back.",
        xp="160 to 297 for each gunner, about 1,600 a minute in players' videos",
    ),
    Route(
        "poison-pool-mid", "mid", "Poison Pool cannoneers", ("fulminated-mercury", "yellow-gunpowder"),
        "Poison Pool", "Ashina Depths",
        ("Go up the wall above the idol and backstab the first cannoneer.", "Grapple across the trees on the right and drop on the second.", "Use the closest tree on the right to land behind the third.", "Grapple back to the start and rest at the Poison Pool idol."),
        ("Sunken Valley cannoneers",),
        ("fulminated-mercury*", "yellow-gunpowder*", "black-gunpowder", "antidote-powder", "light-coin-purse"),
        first="Ring the Demon Bell, or Mercury may not drop at all. If normal gunners are here instead of cannoneers, beat the Guardian Ape in Sunken Valley and come back.",
        xp="About 900 each run, from one player", time="About 40 seconds",
        note="Players don't agree on whether Mercury drops here this early. Some got a few, and one says none drops until much later. If you can wait, the late routes are much better.",
    ),
    Route(
        "feeding-grounds-late", "late", "Okami Warrior by the lake", ("skill-xp", "sen", "scrap-magnetite", "adamantite-scrap"),
        "Feeding Grounds", "Fountainhead Palace",
        ("Jump across toward the bridge that overlooks the lake.", "Run behind the Okami Warrior and backstab her as she stands up.", "Go back and rest at the Feeding Grounds idol."),
        ("Elite Okami Warrior",),
        ("scrap-magnetite*", "adamantite-scrap*", "pellet", "eel-liver", "mibu-balloon-of-soul"),
        first="Reach the Feeding Grounds idol. You can do this before the Divine Dragon.",
        xp="1,060 each run", sen="130 each run", time="About 20 seconds",
    ),
    Route(
        "flower-viewing-late", "late", "Nobles by the Flower Viewing Stage", ("lump-of-grave-wax", "lump-of-fat-wax"),
        "Flower Viewing Stage", "Fountainhead Palace",
        ("Go back through the doors behind the idol and kill the Palace Noble from behind.", "Stop here for the quickest run, or kill the warrior and the second noble nearby too.", "Stay out of sight of their flutes, because they make you old and slow.", "Go back and rest at the Flower Viewing Stage idol."),
        ("Palace Nobles", "Okami Warrior"),
        ("lump-of-grave-wax*", "lump-of-fat-wax*", "pellet", "scrap-magnetite", "adamantite-scrap", "eel-liver", "mibu-balloon-of-soul"),
        first="Reach the Flower Viewing Stage idol. Use the Demon Bell and a Mibu Possession Balloon.",
        xp="530 for each noble", sen="87 for each noble", time="Under 10 seconds for the first noble",
        note="Grave Wax is the rare one. One guide guesses 1 in 20, or one every 3 to 5 minutes.",
    ),
    Route(
        "hirata-second-late", "late", "Hirata Estate, second visit", ("skill-xp", "sen", "scrap-iron", "scrap-magnetite", "adamantite-scrap"),
        "Hirata Audience Chamber", "Hirata Estate",
        ("As soon as you stand up, turn around. A spear monk walks past the corner.", "Run at him, slow to a walk when you're close, and backstab him.", "Go back and rest at the Hirata Audience Chamber idol."),
        ("Blue Spear Monk",),
        ("scrap-iron*", "scrap-magnetite*", "adamantite-scrap*", "gokans-sugar", "bulging-coin-purse"),
        first="This visit is optional. The Purification steps on the Endings page show how to get the Father's Bell Charm, which you must have before you beat the Divine Dragon. Go before the dragon too if you can, because guides don't agree on what still works after. Beat Juzou there and unlock this idol. Ring the Demon Bell for better drops.",
        xp="880 each run", sen="132 each run", time="About 15 seconds",
    ),
    Route(
        "stairway-late", "late", "Red guards on the outskirts stairs", ("skill-xp", "sen", "fulminated-mercury", "yellow-gunpowder"),
        "Outskirts Wall - Stairway", "Ashina Outskirts",
        ("Grapple onto the tower and backstab the gunner, then drop on the one below.", "Go through the gate and backstab the guard on the right.", "Catch the two on the stairs from behind. Kill the one with the flamethrower first.", "Grapple up the left side of the roof and rest at the Outskirts Wall - Stairway idol."),
        ("Red Guards",),
        ("fulminated-mercury*", "yellow-gunpowder*", "ministry-dousing-powder", "oil", "gachiins-sugar", "pellet", "scrap-magnetite"),
        first="Beat the Divine Dragon, so the castle is attacked for the second time. Then unlock this idol again.",
        xp="About 3,970 each run in a first playthrough", sen="About 690 each run with Most Virtuous Deed", time="About 40 seconds",
        note="One guide got Mercury about every other run. Another player needed six runs for each one.",
    ),
    Route(
        "antechamber-late", "late", "Ashina Castle after the second attack", ("skill-xp", "scrap-magnetite", "adamantite-scrap"),
        "Upper Tower - Antechamber", "Ashina Castle",
        ("Go upstairs and to the right.", "Backstab the purple ninja where the samurai used to be.", "Go straight back and rest at the Upper Tower - Antechamber idol."),
        ("Interior Ministry Ninja",),
        ("scrap-magnetite*", "adamantite-scrap*", "scrap-iron", "lump-of-fat-wax", "black-gunpowder", "yellow-gunpowder", "dousing-powder", "ministry-dousing-powder", "pacifying-agent"),
        first="Beat the Divine Dragon, so the castle is attacked for the second time. Then unlock this idol again.",
        xp="About 1,050 each run in a first playthrough", time="About 15 seconds",
        note="Only one guide lists Yellow Gunpowder here.",
    ),
    Route(
        "castle-stairs-late", "late", "Golden Vortex on the castle stairs", ("fulminated-mercury", "yellow-gunpowder"),
        "Ashina Castle", "Ashina Castle",
        ("From the idol, run up the stairs toward the castle door.", "Charge Golden Vortex before you reach the red guards, then release it in the middle of them.", "Hold the pick-up button to collect the loot. You don't have to kill anyone.", "Run back down the stairs and rest at the Ashina Castle idol."),
        ("Red Guards",),
        ("fulminated-mercury*", "yellow-gunpowder*", "oil", "pellet"),
        first="Beat the Divine Dragon, so the castle is attacked for the second time. Then unlock this idol again. It's the one at the bottom of the castle stairs, not Ashina Castle Gate. You also need the Golden Vortex upgrade and Spirit Emblems.",
        xp="None, unless you kill them",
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
    }
