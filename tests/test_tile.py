"""牌面编码单元测试"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.tile import Tile, tile_type_id, all_tile_ids, tile_from_suit_rank


def test_tile_encoding():
    """测试牌面编码"""
    # 一万
    t = Tile(0)
    assert t.suit == 0, f"一万花色错误: {t.suit}"
    assert t.rank == 1, f"一万点数错误: {t.rank}"
    assert t.display_name() == "1万", f"一万显示名错误: {t.display_name()}"

    # 九筒
    t = Tile(107)
    assert t.suit == 2, f"九筒花色错误: {t.suit}"
    assert t.rank == 9, f"九筒点数错误: {t.rank}"
    assert t.display_name() == "9筒", f"九筒显示名错误: {t.display_name()}"

    # 东风
    t = Tile(108)
    assert t.suit == 3, f"东风花色错误: {t.suit}"
    assert t.rank == 0, f"东风点数错误: {t.rank}"
    assert t.display_name() == "东", f"东风显示名错误: {t.display_name()}"

    # 红中
    t = Tile(124)
    assert t.suit == 4, f"红中花色错误: {t.suit}"
    assert t.rank == 0, f"红中点数错误: {t.rank}"
    assert t.display_name() == "中", f"红中显示名错误: {t.display_name()}"

    print("OK 牌面编码测试通过")


def test_tile_properties():
    """测试牌面属性"""
    assert Tile(0).is_number, "一万应为数牌"
    assert Tile(108).is_honor, "东风应为字牌"
    assert Tile(108).is_wind, "东风应为风牌"
    assert Tile(124).is_dragon, "红中应为箭牌"
    assert Tile(0).is_terminal, "一万应为幺九牌"
    assert Tile(32).is_terminal, "九万应为幺九牌"
    assert not Tile(16).is_terminal, "五万不应为幺九牌"
    print("OK 牌面属性测试通过")


def test_tile_type_id():
    """测试牌型ID"""
    assert tile_type_id(0) == 0, "一万牌型应为0"
    assert tile_type_id(3) == 0, "一万第4张牌型应为0"
    assert tile_type_id(108) == 27, "东风牌型应为27"
    assert tile_type_id(124) == 31, "红中牌型应为31"
    print("OK 牌型ID测试通过")


def test_all_tiles():
    """测试所有牌"""
    tiles = all_tile_ids()
    assert len(tiles) == 136, f"总牌数错误: {len(tiles)}"
    assert len(set(tiles)) == 136, "牌ID有重复"
    print("OK 总牌数测试通过")


def test_tile_from_suit_rank():
    """测试从花色点数创建牌"""
    t = tile_from_suit_rank(0, 1)  # 一万
    assert t.suit == 0 and t.rank == 1
    t = tile_from_suit_rank(3, 0)  # 东风
    assert t.suit == 3 and t.rank == 0
    t = tile_from_suit_rank(4, 2)  # 白板
    assert t.suit == 4 and t.rank == 2
    print("OK 花色点数创建牌测试通过")


if __name__ == "__main__":
    test_tile_encoding()
    test_tile_properties()
    test_tile_type_id()
    test_all_tiles()
    test_tile_from_suit_rank()
    print("\nAll tile tests passed!")
