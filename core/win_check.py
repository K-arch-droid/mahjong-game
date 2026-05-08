"""胡牌判定

三种胡牌模式：
1. 普通胡：4面子+1雀头（递归拆解）
2. 七对：7个对子
3. 十三幺：13种幺九牌各1张+其中1种多1张
"""

from collections import Counter
from core.tile import tile_type_id
from core.meld import Meld


def can_win(hand_counter: Counter, melds: list[Meld] | None = None) -> bool:
    """判断是否能胡牌

    Args:
        hand_counter: 手牌的牌型计数器（34种）
        melds: 已有的副露列表（吃/碰/杠）
    """
    if melds is None:
        melds = []

    num_melds = len(melds)
    need_melds = 4 - num_melds  # 手牌还需凑齐的面子数
    total = sum(hand_counter.values())

    # 手牌数必须是 need_melds*3 + 2（雀头）
    expected = need_melds * 3 + 2
    if total != expected:
        return False

    # 三种判定路径
    return (
        _check_normal(hand_counter, need_melds)
        or _check_seven_pairs(hand_counter, num_melds)
        or _check_thirteen_orphans(hand_counter, num_melds)
    )


def _check_normal(counter: Counter, need_melds: int) -> bool:
    """普通胡：need_melds个面子+1个雀头"""
    if need_melds < 0:
        return False

    for type_id in range(34):
        if counter[type_id] >= 2:
            counter[type_id] -= 2
            if _extract_melds(counter, need_melds):
                counter[type_id] += 2
                return True
            counter[type_id] += 2
    return False


def _extract_melds(counter: Counter, needed: int) -> bool:
    """递归提取needed个面子（刻子或顺子）"""
    if needed == 0:
        return sum(counter.values()) == 0

    # 找第一张非零牌
    first = -1
    for i in range(34):
        if counter[i] > 0:
            first = i
            break
    if first == -1:
        return needed == 0

    # 尝试刻子
    if counter[first] >= 3:
        counter[first] -= 3
        if _extract_melds(counter, needed - 1):
            counter[first] += 3
            return True
        counter[first] += 3

    # 尝试顺子（仅数牌，同花色连续三张）
    if first < 27:
        suit_start = (first // 9) * 9
        if first <= suit_start + 6:  # 确保能组成连续三张
            second = first + 1
            third = first + 2
            if counter[second] > 0 and counter[third] > 0:
                counter[first] -= 1
                counter[second] -= 1
                counter[third] -= 1
                if _extract_melds(counter, needed - 1):
                    counter[first] += 1
                    counter[second] += 1
                    counter[third] += 1
                    return True
                counter[first] += 1
                counter[second] += 1
                counter[third] += 1

    return False


def _check_seven_pairs(counter: Counter, num_melds: int) -> bool:
    """七对：手中7个对子，不允许有副露"""
    if num_melds > 0:
        return False
    if sum(counter.values()) != 14:
        return False
    return all(cnt % 2 == 0 for cnt in counter.values())


# 十三幺的13种牌型ID
_THIRTEEN_ORPHAN_TYPES = [
    0, 8,     # 一万、九万
    9, 17,    # 一条、九条
    18, 26,   # 一筒、九筒
    27, 28, 29, 30,  # 东南西北
    31, 32, 33,      # 中发白
]


def _check_thirteen_orphans(counter: Counter, num_melds: int) -> bool:
    """十三幺：13种幺九各1张+其中1种多1张"""
    if num_melds > 0:
        return False
    if sum(counter.values()) != 14:
        return False

    # 检查所有牌都是幺九牌
    for type_id, cnt in counter.items():
        if cnt > 0 and type_id not in _THIRTEEN_ORPHAN_TYPES:
            return False

    # 检查13种各至少1张，恰好1种多1张
    has_extra = False
    for tid in _THIRTEEN_ORPHAN_TYPES:
        cnt = counter[tid]
        if cnt == 0:
            return False
        if cnt == 2:
            if has_extra:
                return False  # 不能有两种多张
            has_extra = True
        elif cnt > 2:
            return False

    return has_extra


def get_winning_tiles(hand_counter: Counter, melds: list[Meld] | None = None) -> list[int]:
    """获取所有能胡的牌型ID（听牌检测）"""
    if melds is None:
        melds = []

    result = []
    from core.tile import type_id_to_tile_ids

    for type_id in range(34):
        test_counter = hand_counter.copy()
        test_counter[type_id] += 1
        if can_win(test_counter, melds):
            result.append(type_id)
    return result
