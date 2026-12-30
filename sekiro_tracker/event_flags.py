
IDOL_MAP_GROUPS = {
    11000: 2,
    11100: 3,
    11110: 4,
    11120: 5,
    11300: 8,
    11500: 9,
    11700: 11,
    12000: 13,
    12500: 14,
}
MAP_FLAG_FAMILIES = {1: 0, 5: 66, 7: 132}
MAP_FLAG_GROUPS = {50000: 67} | {
    family * 10000 + block % 10000: group + shift
    for family, shift in MAP_FLAG_FAMILIES.items()
    for block, group in IDOL_MAP_GROUPS.items()
}
MAP_FLAG_BLOCKS = {
    first + index: 0x34 + group * 0x500 + index * 0x80
    for first, group in MAP_FLAG_GROUPS.items()
    for index in range(10)
}
BLOCK_OFFSETS: dict[int, int] = {6: 0x334, 9: 0x4B4, **MAP_FLAG_BLOCKS}


def read_flag(slot_data: bytes, flag_id: int) -> bool | None:
    block_start = BLOCK_OFFSETS.get(flag_id // 1000)
    if block_start is None:
        return None

    m = flag_id % 1000

    word_offset = block_start + (m // 32) * 4
    word_bytes = slot_data[word_offset:word_offset + 4]
    if len(word_bytes) < 4:
        return None
    word = int.from_bytes(word_bytes, "little")

    return bool(word & (1 << (31 - m % 32)))


def flag_state(locations, slot_data: bytes) -> list[dict]:
    return [
        {
            "name": loc.name,
            "region": loc.region,
            "source": loc.source,
            "video": loc.video,
            "collected": None if loc.event_flag_id is None else read_flag(slot_data, loc.event_flag_id),
        }
        for loc in locations
    ]
