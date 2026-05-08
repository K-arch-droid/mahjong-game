"""动作合法性检查：吃、碰、杠、胡"""

from collections import Counter
from core.tile import Tile, tile_type_id, tile_from_suit_rank
from core.meld import Meld, MeldType
from core.win_check import can_win
from core.hand import Hand


class PlayerAction:
    """玩家可执行的动作"""
    PASS = "pass"
    WIN = "win"
    KONG = "kong"
    PONG = "pong"
    CHI = "chi"


def check_win(hand: Hand, melds: list[Meld], tile_id: int) -> bool:
    """检查摸到/别人打出的牌tile_id后能否胡牌"""
    counter = hand.to_counter()
    counter[tile_type_id(tile_id)] += 1
    return can_win(counter, melds)


def check_pong(hand: Hand, tile_id: int) -> bool:
    """检查能否碰"""
    type_id = tile_type_id(tile_id)
    counter = hand.to_counter()
    return counter[type_id] >= 2


def check_kong(hand: Hand, tile_id: int) -> bool:
    """检查能否明杠"""
    type_id = tile_type_id(tile_id)
    counter = hand.to_counter()
    return counter[type_id] >= 3


def check_concealed_kong(hand: Hand, melds: list[Meld]) -> list[int]:
    """检测暗杠：手中四张相同的牌型ID"""
    counter = hand.to_counter()
    result = []
    for type_id, cnt in counter.items():
        if cnt == 4:
            result.append(type_id)
    return result


def check_small_kong(hand: Hand, melds: list[Meld]) -> list[int]:
    """检测加杠：碰后手中有第四张"""
    counter = hand.to_counter()
    result = []
    for meld in melds:
        if meld.meld_type == MeldType.PONG:
            type_id = tile_type_id(meld.tiles[0].tile_id)
            if counter[type_id] >= 1:
                result.append(type_id)
    return result


def check_chi(hand: Hand, tile_id: int, seat: int, from_seat: int) -> list[list[int]]:
    """检查能否吃，返回所有可能的吃牌组合

    只有下家（from_seat的下一位）可以吃
    返回: [[type_id1, type_id2], ...] 表示与tile_id组成顺子的另外两张牌型
    """
    # 只有下家能吃
    if (from_seat + 1) % 4 != seat:
        return []

    tile = Tile(tile_id)
    if not tile.is_number:
        return []

    type_id = tile_type_id(tile_id)
    suit_start = (type_id // 9) * 9
    rank_in_suit = type_id - suit_start  # 0-8
    counter = hand.to_counter()

    combos = []
    # [tile-2, tile-1, tile]
    if rank_in_suit >= 2:
        a, b = type_id - 2, type_id - 1
        if counter[a] > 0 and counter[b] > 0:
            combos.append([a, b])
    # [tile-1, tile, tile+1]
    if rank_in_suit >= 1 and rank_in_suit <= 7:
        a, b = type_id - 1, type_id + 1
        if counter[a] > 0 and counter[b] > 0:
            combos.append([a, b])
    # [tile, tile+1, tile+2]
    if rank_in_suit <= 6:
        a, b = type_id + 1, type_id + 2
        if counter[a] > 0 and counter[b] > 0:
            combos.append([a, b])

    return combos


def get_available_actions(
    hand: Hand,
    melds: list[Meld],
    tile_id: int,
    is_self_draw: bool,
    seat: int = 0,
    from_seat: int = 0,
) -> list[dict]:
    """获取当前可用的所有动作

    Args:
        hand: 当前手牌
        melds: 当前副露
        tile_id: 刚摸到/别人打出的牌
        is_self_draw: 是否自己摸的牌
        seat: 当前玩家座位
        from_seat: 出牌玩家座位

    Returns:
        [{'action': 'win'/'kong'/'pong'/'chi'/'pass', 'detail': ...}, ...]
    """
    actions = []

    # 胡牌检测
    if check_win(hand, melds, tile_id):
        actions.append({"action": PlayerAction.WIN, "detail": tile_id})

    if is_self_draw:
        # 自己摸牌后可以暗杠
        for type_id in check_concealed_kong(hand, melds):
            actions.append({"action": PlayerAction.KONG, "detail": type_id, "concealed": True})
        # 加杠
        for type_id in check_small_kong(hand, melds):
            actions.append({"action": PlayerAction.KONG, "detail": type_id, "small": True})
    else:
        # 别人出牌后可以碰/杠/吃
        if check_kong(hand, tile_id):
            actions.append({"action": PlayerAction.KONG, "detail": tile_id})
        if check_pong(hand, tile_id):
            actions.append({"action": PlayerAction.PONG, "detail": tile_id})
        chi_combos = check_chi(hand, tile_id, seat, from_seat)
        for combo in chi_combos:
            actions.append({"action": PlayerAction.CHI, "detail": combo, "tile": tile_id})

    # 过（始终可选）
    actions.append({"action": PlayerAction.PASS, "detail": None})

    return actions
