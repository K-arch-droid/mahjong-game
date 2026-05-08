"""番型判定引擎"""

from collections import Counter
from core.tile import Tile, tile_type_id
from core.meld import Meld, MeldType
from core.win_check import _check_seven_pairs, _check_thirteen_orphans, _THIRTEEN_ORPHAN_TYPES
from scoring.fan_list import (
    EXCLUSIVE_RULES, FanType,
    BIG_FOUR_WINDS, BIG_THREE_DRAGONS, NINE_GATES, ALL_GREEN,
    ALL_TERMINALS, LITTLE_FOUR_WINDS, LITTLE_THREE_DRAGONS, ALL_HONORS,
    FOUR_CONCEALED_PUNGS, THREE_CONCEALED_PUNGS, ALL_PUNGS,
    HALF_FLUSH, FULL_FLUSH, SEVEN_PAIRS, THIRTEEN_ORPHANS,
    DRAGON_PUNG, PREVALENT_WIND, SEAT_WIND, CONCEALED_HAND,
    ALL_CHOWS, ALL_SIMPLES, MIXED_TERMINALS,
    QUICK_WIN, LAST_TILE, KONG_FLOWER, ROB_KONG,
    NO_POINT_HAND,
)


def calculate_fan(
    hand_counter: Counter,
    melds: list[Meld],
    is_self_draw: bool,
    win_tile: int,
    is_dealer: bool,
    seat_wind: int,
    discarder_seat: int,
) -> tuple[list[tuple[str, int]], int]:
    """计算番型

    Returns:
        (番型列表, 总番数)
    """
    detected: list[tuple[str, int]] = []
    tile = Tile(win_tile)

    # 七对判定
    is_seven_pairs = _check_seven_pairs(hand_counter, len(melds))
    # 十三幺判定
    is_thirteen_orphans = _check_thirteen_orphans(hand_counter, len(melds))
    # 普通胡判定
    is_normal = not is_seven_pairs and not is_thirteen_orphans

    # === 88番 ===
    if is_thirteen_orphans:
        detected.append((THIRTEEN_ORPHANS.name, THIRTEEN_ORPHANS.fan))

    _check_big_four_winds(hand_counter, melds, detected)
    _check_big_three_dragons(hand_counter, melds, detected)
    _check_nine_gates(hand_counter, melds, detected)
    _check_all_green(hand_counter, melds, detected)

    # === 64番 ===
    _check_all_terminals(hand_counter, melds, detected)
    _check_little_four_winds(hand_counter, melds, detected)
    _check_little_three_dragons(hand_counter, melds, detected)
    _check_all_honors(hand_counter, melds, detected)
    _check_four_concealed_pungs(hand_counter, melds, detected)

    # === 24番 ===
    _check_three_concealed_pungs(hand_counter, melds, detected)
    _check_all_pungs(hand_counter, melds, detected)
    _check_half_flush(hand_counter, melds, detected)

    # === 6番 ===
    _check_full_flush(hand_counter, melds, detected)

    # === 4番 ===
    if is_seven_pairs:
        detected.append((SEVEN_PAIRS.name, SEVEN_PAIRS.fan))

    # === 2番 ===
    _check_dragon_pung(hand_counter, melds, detected)
    _check_wind_pungs(hand_counter, melds, seat_wind, detected)
    _check_concealed_hand(melds, is_self_draw, detected)
    _check_all_chows(hand_counter, melds, detected)
    _check_all_simples(hand_counter, melds, detected)

    # === 1番特殊事件 ===
    if is_self_draw and win_tile >= 0:
        # 妙手回春：自摸最后一张
        detected.append((QUICK_WIN.name, QUICK_WIN.fan))
    if not is_self_draw:
        # 海底捞月
        detected.append((LAST_TILE.name, LAST_TILE.fan))

    # 应用互斥规则
    detected = _apply_exclusive(detected)

    # 保底：如果没有检测到任何番型，计无番和（8番起胡）
    if not detected:
        detected.append((NO_POINT_HAND.name, NO_POINT_HAND.fan))

    total = sum(f for _, f in detected)
    # 国标最低8番起胡
    if total < 8:
        return [], 0

    return detected, total


def _apply_exclusive(detected: list[tuple[str, int]]) -> list[tuple[str, int]]:
    """应用互斥规则，去除被包含的低番"""
    names = {name for name, _ in detected}
    remove = set()
    for high, low in EXCLUSIVE_RULES:
        if high in names and low in names:
            remove.add(low)
    return [(n, f) for n, f in detected if n not in remove]


# === 具体番型检测函数 ===

def _check_big_four_winds(counter: Counter, melds: list[Meld], detected: list):
    """大四喜：四副风牌刻子"""
    wind_types = {27, 28, 29, 30}  # 东南西北
    meld_type_ids = set()
    for m in melds:
        if m.meld_type in (MeldType.PONG, MeldType.KONG, MeldType.SMALL_KONG):
            meld_type_ids.add(tile_type_id(m.tiles[0].tile_id))

    count = 0
    for wt in wind_types:
        if wt in meld_type_ids:
            count += 1
        elif counter[wt] >= 3:
            count += 1
    if count == 4:
        detected.append((BIG_FOUR_WINDS.name, BIG_FOUR_WINDS.fan))


def _check_big_three_dragons(counter: Counter, melds: list[Meld], detected: list):
    """大三元：中发白三副刻子"""
    dragon_types = {31, 32, 33}
    meld_type_ids = set()
    for m in melds:
        if m.meld_type in (MeldType.PONG, MeldType.KONG, MeldType.SMALL_KONG):
            meld_type_ids.add(tile_type_id(m.tiles[0].tile_id))

    count = 0
    for dt in dragon_types:
        if dt in meld_type_ids:
            count += 1
        elif counter[dt] >= 3:
            count += 1
    if count == 3:
        detected.append((BIG_THREE_DRAGONS.name, BIG_THREE_DRAGONS.fan))


def _check_nine_gates(counter: Counter, melds: list[Meld], detected: list):
    """九莲宝灯：同花色1112345678999+任意一张"""
    if len(melds) > 0:
        return
    for suit_start in (0, 9, 18):
        base = [3, 1, 1, 1, 1, 1, 1, 1, 3]  # 1112345678999
        total = sum(counter[suit_start + i] for i in range(9))
        if total != 14:
            continue
        valid = True
        for i in range(9):
            if counter[suit_start + i] < base[i]:
                valid = False
                break
        if valid:
            detected.append((NINE_GATES.name, NINE_GATES.fan))
            return


def _check_all_green(counter: Counter, melds: list[Meld], detected: list):
    """绿一色：23468条+发财"""
    green_types = {10, 11, 12, 14, 16, 32}  # 2条3条4条6条8条发
    all_types = set()
    for i in range(34):
        if counter[i] > 0:
            all_types.add(i)
    for m in melds:
        for t in m.tiles:
            all_types.add(tile_type_id(t.tile_id))
    if all_types and all_types.issubset(green_types):
        detected.append((ALL_GREEN.name, ALL_GREEN.fan))


def _check_all_terminals(counter: Counter, melds: list[Meld], detected: list):
    """清幺九：全是1/9"""
    terminal_types = {0, 8, 9, 17, 18, 26}
    all_types = set()
    for i in range(34):
        if counter[i] > 0:
            all_types.add(i)
    for m in melds:
        for t in m.tiles:
            all_types.add(tile_type_id(t.tile_id))
    if all_types and all_types.issubset(terminal_types):
        detected.append((ALL_TERMINALS.name, ALL_TERMINALS.fan))


def _check_little_four_winds(counter: Counter, melds: list[Meld], detected: list):
    """小四喜：三副风刻+一对风将"""
    wind_types = {27, 28, 29, 30}
    meld_type_ids = []
    for m in melds:
        if m.meld_type in (MeldType.PONG, MeldType.KONG, MeldType.SMALL_KONG):
            meld_type_ids.append(tile_type_id(m.tiles[0].tile_id))

    wind_melds = [t for t in meld_type_ids if t in wind_types]
    wind_pairs = sum(1 for wt in wind_types if counter[wt] >= 2)
    if len(wind_melds) >= 3 and (len(wind_melds) + wind_pairs) >= 4:
        detected.append((LITTLE_FOUR_WINDS.name, LITTLE_FOUR_WINDS.fan))


def _check_little_three_dragons(counter: Counter, melds: list[Meld], detected: list):
    """小三元：两副箭刻+一对箭将"""
    dragon_types = {31, 32, 33}
    meld_type_ids = []
    for m in melds:
        if m.meld_type in (MeldType.PONG, MeldType.KONG, MeldType.SMALL_KONG):
            meld_type_ids.append(tile_type_id(m.tiles[0].tile_id))

    dragon_melds = [t for t in meld_type_ids if t in dragon_types]
    dragon_pairs = sum(1 for dt in dragon_types if counter[dt] >= 2)
    if len(dragon_melds) >= 2 and (len(dragon_melds) + dragon_pairs) >= 3:
        detected.append((LITTLE_THREE_DRAGONS.name, LITTLE_THREE_DRAGONS.fan))


def _check_all_honors(counter: Counter, melds: list[Meld], detected: list):
    """字一色：全是字牌"""
    honor_types = set(range(27, 34))
    all_types = set()
    for i in range(34):
        if counter[i] > 0:
            all_types.add(i)
    for m in melds:
        for t in m.tiles:
            all_types.add(tile_type_id(t.tile_id))
    if all_types and all_types.issubset(honor_types):
        detected.append((ALL_HONORS.name, ALL_HONORS.fan))


def _check_four_concealed_pungs(counter: Counter, melds: list[Meld], detected: list):
    """四暗刻"""
    concealed_count = sum(1 for m in melds if m.meld_type == MeldType.CONCEALED_KONG)
    hand_pungs = sum(1 for cnt in counter.values() if cnt >= 3)
    if concealed_count + hand_pungs >= 4:
        detected.append((FOUR_CONCEALED_PUNGS.name, FOUR_CONCEALED_PUNGS.fan))


def _check_three_concealed_pungs(counter: Counter, melds: list[Meld], detected: list):
    """三暗刻"""
    concealed_count = sum(1 for m in melds if m.meld_type == MeldType.CONCEALED_KONG)
    hand_pungs = sum(1 for cnt in counter.values() if cnt >= 3)
    if concealed_count + hand_pungs >= 3:
        detected.append((THREE_CONCEALED_PUNGS.name, THREE_CONCEALED_PUNGS.fan))


def _check_all_pungs(counter: Counter, melds: list[Meld], detected: list):
    """碰碰胡：四副刻子+一对将"""
    meld_count = len(melds)
    hand_pungs = sum(1 for cnt in counter.values() if cnt >= 3)
    hand_pairs = sum(1 for cnt in counter.values() if cnt == 2)
    if meld_count + hand_pungs >= 4 and hand_pairs == 1:
        detected.append((ALL_PUNGS.name, ALL_PUNGS.fan))


def _check_half_flush(counter: Counter, melds: list[Meld], detected: list):
    """混一色：一种花色+字牌"""
    number_types = set()
    honor_types = set()
    for i in range(27):
        if counter[i] > 0:
            number_types.add(i)
    for i in range(27, 34):
        if counter[i] > 0:
            honor_types.add(i)
    for m in melds:
        for t in m.tiles:
            tid = tile_type_id(t.tile_id)
            if tid < 27:
                number_types.add(tid)
            else:
                honor_types.add(tid)

    if not number_types:
        return
    suits_present = set()
    for t in number_types:
        suits_present.add(t // 9)
    if len(suits_present) == 1 and honor_types:
        detected.append((HALF_FLUSH.name, HALF_FLUSH.fan))


def _check_full_flush(counter: Counter, melds: list[Meld], detected: list):
    """清一色：一种花色，无字牌"""
    all_number = set()
    all_honor = False
    for i in range(27):
        if counter[i] > 0:
            all_number.add(i)
    for i in range(27, 34):
        if counter[i] > 0:
            all_honor = True
            break
    for m in melds:
        for t in m.tiles:
            tid = tile_type_id(t.tile_id)
            if tid < 27:
                all_number.add(tid)
            else:
                all_honor = True

    if not all_number or all_honor:
        return
    suits_present = set(t // 9 for t in all_number)
    if len(suits_present) == 1:
        detected.append((FULL_FLUSH.name, FULL_FLUSH.fan))


def _check_dragon_pung(counter: Counter, melds: list[Meld], detected: list):
    """箭刻"""
    dragon_types = {31, 32, 33}
    for m in melds:
        if m.meld_type in (MeldType.PONG, MeldType.KONG, MeldType.SMALL_KONG):
            if tile_type_id(m.tiles[0].tile_id) in dragon_types:
                detected.append((DRAGON_PUNG.name, DRAGON_PUNG.fan))
                return
    for dt in dragon_types:
        if counter[dt] >= 3:
            detected.append((DRAGON_PUNG.name, DRAGON_PUNG.fan))
            return


def _check_wind_pungs(counter: Counter, melds: list[Meld], seat_wind: int, detected: list):
    """门风刻/圈风刻"""
    wind_types = {27: 0, 28: 1, 29: 2, 30: 3}  # 东南西北
    for m in melds:
        if m.meld_type in (MeldType.PONG, MeldType.KONG, MeldType.SMALL_KONG):
            tid = tile_type_id(m.tiles[0].tile_id)
            if tid in wind_types:
                if wind_types[tid] == seat_wind:
                    detected.append((SEAT_WIND.name, SEAT_WIND.fan))
                detected.append((PREVALENT_WIND.name, PREVALENT_WIND.fan))
                return


def _check_concealed_hand(melds: list[Meld], is_self_draw: bool, detected: list):
    """门前清"""
    open_melds = [m for m in melds if m.meld_type not in (MeldType.CONCEALED_KONG,)]
    if not open_melds:
        detected.append((CONCEALED_HAND.name, CONCEALED_HAND.fan))


def _check_all_chows(counter: Counter, melds: list[Meld], detected: list):
    """平和：四副顺子+数牌将"""
    open_melds = [m for m in melds if m.meld_type not in (MeldType.CONCEALED_KONG,)]
    for m in open_melds:
        if m.meld_type != MeldType.CHI:
            return
    # 手牌中面子全是顺子
    # 简化：检查手牌中没有刻子
    for cnt in counter.values():
        if cnt >= 3:
            return
    detected.append((ALL_CHOWS.name, ALL_CHOWS.fan))


def _check_all_simples(counter: Counter, melds: list[Meld], detected: list):
    """断幺：无19和字牌"""
    simple_types = set(range(1, 8)) | set(range(10, 17)) | set(range(19, 26))
    for i in range(34):
        if counter[i] > 0 and i not in simple_types:
            return
    for m in melds:
        for t in m.tiles:
            tid = tile_type_id(t.tile_id)
            if tid not in simple_types:
                return
    detected.append((ALL_SIMPLES.name, ALL_SIMPLES.fan))
