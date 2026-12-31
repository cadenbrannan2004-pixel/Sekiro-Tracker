
from dataclasses import dataclass

from .event_flags import flag_state


BOSS = "Boss drop"
CHEST = "Chest"
PICKUP = "Pickup"
SHOP = "Shop"
FIRST_INVASION = "Ashina Castle (First Invasion)"
SECOND_VISIT = "Hirata Estate (Second Visit)"
FINAL_INVASION = "Ashina Castle (Final Invasion)"
REGIONS = (
    "Ashina Outskirts",
    "Hirata Estate",
    "Ashina Castle",
    "Sunken Valley",
    "Senpou Temple",
    "Ashina Depths",
    FIRST_INVASION,
    SECOND_VISIT,
    "Fountainhead Palace",
    FINAL_INVASION,
)


@dataclass
class BeadLocation:
    name: str
    region: str
    source: str
    event_flag_id: int | None = None
    notes: str = ""
    video: str = ""


# fmt: off
PRAYER_BEADS: list[BeadLocation] = [
    BeadLocation("Attic Chest, Ashina Castle Gate", "Ashina Outskirts", CHEST, 6788, notes="#4", video="https://youtu.be/TfuiIJTFjg8?si=WV9M4S24Z1lc7P8u&t=72"),
    BeadLocation("Secret Room by the Audience Chamber", "Hirata Estate", CHEST, 6789, notes="#8", video="https://youtu.be/TfuiIJTFjg8?si=o3IlKC-PNLow5TPa&t=118"),
    BeadLocation("Secret Room by the Upper Tower - Antechamber", "Ashina Castle", CHEST, 6790, notes="#12", video="https://youtu.be/TfuiIJTFjg8?si=xSerpeGbx3OsV1yG&t=183"),
    BeadLocation("Hidden Graves near Under-Shrine Valley", "Sunken Valley", PICKUP, 6792, notes="#15", video="https://youtu.be/TfuiIJTFjg8?si=J7pqghS1_0CyL0ys&t=237"),
    BeadLocation("Cave under Giraffe's Room", "Sunken Valley", PICKUP, 6793, notes="#18", video="https://youtu.be/TfuiIJTFjg8?si=U1ic1CHIwVOsB-9c&t=287"),
    BeadLocation("Poison Pool - On the Statue's Head", "Ashina Depths", PICKUP, 6794, notes="#21", video="https://youtu.be/TfuiIJTFjg8?si=RwuXxISiSJMxDj4u&t=326"),
    BeadLocation("Bottom of the Temple Grounds Pond (needs diving)", "Senpou Temple", PICKUP, 6791, notes="#22", video="https://youtu.be/TfuiIJTFjg8?si=jajI_nwhUNGm6POE&t=451"),
    BeadLocation("Head Priest's House - Hidden Attic", "Ashina Depths", PICKUP, 6795, notes="#28", video="https://youtu.be/TfuiIJTFjg8?si=vOnbzBHAQVaDtTBA&t=399"),
    BeadLocation("Bottom of the Mibu Village Pond (needs diving)", "Ashina Depths", CHEST, 6796, notes="#29", video="https://youtu.be/TfuiIJTFjg8?si=Q1H42swRfKpvR6w7&t=424"),
    BeadLocation("Lake Chest by the Giant Skeleton (needs diving)", "Fountainhead Palace", CHEST, 6797, notes="#37", video="https://youtu.be/TfuiIJTFjg8?si=ICRatf5X05SaEluN&t=584"),

    BeadLocation("General Naomori Kawarada", "Ashina Outskirts", BOSS, 6723, notes="#1", video="https://youtu.be/TfuiIJTFjg8?si=_LSw6CT0rkca-alO&t=40"),
    BeadLocation("Chained Ogre", "Ashina Outskirts", BOSS, 6710, notes="#2", video="https://youtu.be/TfuiIJTFjg8?si=WjqL_d12jkJEM6eI&t=52"),
    BeadLocation("General Tenzen Yamauchi", "Ashina Outskirts", BOSS, 6762, notes="#3", video="https://youtu.be/TfuiIJTFjg8?si=C7v2f78NM9Ej2sHw&t=61"),
    BeadLocation("Blazing Bull", "Ashina Outskirts", BOSS, 6711, notes="#5", video="https://youtu.be/TfuiIJTFjg8?si=pvi2WSNdAV8LDRbB&t=85"),
    BeadLocation("Shinobi Hunter Enshin of Misen", "Hirata Estate", BOSS, 6763, notes="#6", video="https://youtu.be/TfuiIJTFjg8?si=dXvA0D7Ru7pGNm34&t=95"),
    BeadLocation("Juzou the Drunkard", "Hirata Estate", BOSS, 6764, notes="#7", video="https://youtu.be/TfuiIJTFjg8?si=o5GDfWtvitbsgnZa&t=106"),
    BeadLocation("Lone Shadow Longswordsman - Reservoir Well", "Ashina Castle", BOSS, 6770, notes="#9", video="https://youtu.be/TfuiIJTFjg8?si=FUg6wEUXMwHGvwo4&t=173"),
    BeadLocation("Seven Ashina Spears - Shikibu Toshikatsu Yamauchi", "Ashina Castle", BOSS, 6769, notes="#10", video="https://youtu.be/TfuiIJTFjg8?si=8A_6oDStOOtzRSXk&t=150"),
    BeadLocation("General Kuranosuke Matsumoto", "Ashina Castle", BOSS, 6766, notes="#11", video="https://youtu.be/TfuiIJTFjg8?si=tbEZZW15WiLvMEld&t=135"),
    BeadLocation("Ashina Elite Jinsuke Saze", "Ashina Castle", BOSS, 6767, notes="#13", video="https://youtu.be/TfuiIJTFjg8?si=65OZhG-82_rpvvLv&t=202"),
    BeadLocation("Snake Eyes Shirafuji", "Sunken Valley", BOSS, 6773, notes="#16", video="https://youtu.be/TfuiIJTFjg8?si=A533x05OW08t7we6&t=265"),
    BeadLocation("Long-arm Centipede Giraffe", "Sunken Valley", BOSS, 6774, notes="#17", video="https://youtu.be/TfuiIJTFjg8?si=GED7ocsqLRk_fQqX&t=277"),
    BeadLocation("Armored Warrior", "Senpou Temple", BOSS, 6715, notes="#19", video="https://youtu.be/TfuiIJTFjg8?si=ARtxeCFQwgpgu-Q4&t=440"),
    BeadLocation("Long-arm Centipede Sen'un", "Senpou Temple", BOSS, 6772, notes="#20", video="https://youtu.be/TfuiIJTFjg8?si=_-cuhqPY3OLGYwZ-&t=467"),
    BeadLocation("Snake Eyes Shirahagi", "Ashina Depths", BOSS, 6775, notes="#23", video="https://youtu.be/TfuiIJTFjg8?si=sjIKzfEFOJclFSNI&t=310"),
    BeadLocation("Dual Ape - Bead Drop 1", "Ashina Depths", BOSS, 6798, notes="#24", video="https://youtu.be/TfuiIJTFjg8?si=t-ZgKQYgecYK06Oq&t=353"),
    BeadLocation("Dual Ape - Bead Drop 2", "Ashina Depths", BOSS, 6799, notes="#25", video="https://youtu.be/TfuiIJTFjg8?si=t-ZgKQYgecYK06Oq&t=353"),
    BeadLocation("Tokujiro the Glutton - Hidden Forest", "Ashina Depths", BOSS, 6776, notes="#26", video="https://youtu.be/TfuiIJTFjg8?si=HQl5sCLI6TqWTw_Q&t=368"),
    BeadLocation("O'Rin of the Water", "Ashina Depths", BOSS, 6777, notes="#27", video="https://youtu.be/TfuiIJTFjg8?si=lutATcKJD1NPOkx8&t=388"),
    BeadLocation("Chained Ogre - Below the Upper Tower", FIRST_INVASION, BOSS, 6778, notes="#30", video="https://youtu.be/TfuiIJTFjg8?si=wqQX7Uom0zFMyAhH&t=480"),
    BeadLocation("Lone Shadow Masanaga - Great Serpent Shrine", FIRST_INVASION, BOSS, 6780, notes="#31", video="https://youtu.be/TfuiIJTFjg8?si=Sloy-5i807mzVAgJ&t=538"),
    BeadLocation("Lone Shadow Vilehand - Ashina Dojo", FIRST_INVASION, BOSS, 6779, notes="#32", video="https://youtu.be/TfuiIJTFjg8?si=Di9Qcng-lcIaPt2V&t=492"),
    BeadLocation("Lone Shadow Masanaga (Second Visit)", SECOND_VISIT, BOSS, 6781, notes="#33", video="https://youtu.be/TfuiIJTFjg8?si=YdN_KLL3RUEOXGOl&t=518"),
    BeadLocation("Juzou the Drunkard (Second Visit)", SECOND_VISIT, BOSS, 6782, notes="#34", video="https://youtu.be/TfuiIJTFjg8?si=wbRMYw0-HjOiyH52&t=529"),
    BeadLocation("Sakura Bull of the Palace", "Fountainhead Palace", BOSS, 6783, notes="#35", video="https://youtu.be/TfuiIJTFjg8?si=Zqy2yUtf7CXIhNcn&t=552"),
    BeadLocation("Okami Leader Shizu", "Fountainhead Palace", BOSS, 6784, notes="#36", video="https://youtu.be/TfuiIJTFjg8?si=Q_V5foS1nvLpkvgZ&t=572"),
    BeadLocation("Ashina Elite - Ujinari Mizuo", FINAL_INVASION, BOSS, 6785, notes="#38", video="https://youtu.be/TfuiIJTFjg8?si=Avld3QFcyLnA5Z7v&t=604"),
    BeadLocation("Shigekichi of the Red Guard", "Ashina Outskirts", BOSS, 6787, notes="#39", video="https://youtu.be/TfuiIJTFjg8?si=Vc1v-o96AGy1dpXE&t=622"),
    BeadLocation("Seven Ashina Spears - Shume Masaji Oniwa", FINAL_INVASION, BOSS, 6786, notes="#40", video="https://youtu.be/TfuiIJTFjg8?si=t6Ncu6rjqHX58P_u&t=646"),

    BeadLocation("Dungeon Memorial Mob", "Ashina Castle", SHOP, 6768, notes="#14", video="https://youtu.be/TfuiIJTFjg8?si=DN2-FxRuILKLaZ_Q&t=213"),
]
# fmt: on
PRAYER_BEADS.sort(key=lambda bead: REGIONS.index(bead.region))


def get_bead_state(slot_data: bytes) -> list[dict]:
    return flag_state(PRAYER_BEADS, slot_data)
