"""胡牌判定单元测试"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from collections import Counter
from core.tile import tile_type_id, Tile
from core.win_check import can_win, _check_seven_pairs, _check_thirteen_orphans
from core.meld import Meld, MeldType


def test_basic_win():
    """普通胡：4面子+1雀头"""
    # 11 123 456 789 789万 = 14张
    hand = Counter({0: 3, 1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 2, 7: 2, 8: 2})
    assert can_win(hand), "普通胡牌失败"

    # 碰碰胡：11 111 222 333 444 = 14张
    hand = Counter({0: 5, 1: 3, 2: 3, 3: 3})
    assert can_win(hand), "碰碰胡失败"
    print("OK 普通胡牌测试通过")


def test_seven_pairs():
    """七对"""
    hand = Counter({0: 2, 1: 2, 2: 2, 3: 2, 4: 2, 5: 2, 6: 2})
    assert can_win(hand), "七对失败"
    assert _check_seven_pairs(hand, 0), "七对检测失败"
    print("OK 七对测试通过")


def test_thirteen_orphans():
    """十三幺"""
    # 19万 19条 19筒 东南西北中发白 + 1万 = 14张
    hand = Counter({0: 2, 8: 1, 9: 1, 17: 1, 18: 1, 26: 1,
                    27: 1, 28: 1, 29: 1, 30: 1, 31: 1, 32: 1, 33: 1})
    assert can_win(hand), "十三幺失败"
    assert _check_thirteen_orphans(hand, 0), "十三幺检测失败"
    print("OK 十三幺测试通过")


def test_not_win():
    """不能胡的牌"""
    hand = Counter({0: 1, 1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1})
    assert not can_win(hand), "误判胡牌"
    print("OK 非胡牌测试通过")


def test_win_with_melds():
    """有副露的胡牌"""
    melds = [Meld(MeldType.PONG, [Tile(4), Tile(5), Tile(6)])]
    # 手牌：11 456 789 789万 = 11张 + 1副露 = 14张
    hand = Counter({0: 2, 3: 1, 4: 1, 5: 1, 6: 2, 7: 2, 8: 2})
    assert can_win(hand, melds), "有副露胡牌失败"
    print("OK 有副露胡牌测试通过")


if __name__ == "__main__":
    test_basic_win()
    test_seven_pairs()
    test_thirteen_orphans()
    test_not_win()
    test_win_with_melds()
    print("\n所有胡牌测试通过！")
