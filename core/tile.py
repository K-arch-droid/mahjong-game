"""牌的表示与编码

136张牌用整数0-135编码：
- 万子: 0-35  (suit=0, rank=1-9, 每个4张)
- 条子: 36-71 (suit=1, rank=1-9, 每个4张)
- 筒子: 72-107(suit=2, rank=1-9, 每个4张)
- 风牌: 108-123(suit=3, rank=0-3 东南西北)
- 箭牌: 124-135(suit=4, rank=0-2 中发白)
"""

from config import SUIT_NAMES, RANK_NAMES


class Tile:
    """牌的封装类"""

    __slots__ = ("tile_id",)

    def __init__(self, tile_id: int):
        self.tile_id = tile_id

    @property
    def suit(self) -> int:
        """花色: 0万 1条 2筒 3风 4箭"""
        tid = self.tile_id
        if tid < 108:
            return tid // 36
        if tid < 124:
            return 3
        return 4

    @property
    def rank(self) -> int:
        """点数: 数牌1-9, 风牌0-3, 箭牌0-2"""
        tid = self.tile_id
        if tid < 108:
            return (tid % 36) // 4 + 1
        if tid < 124:
            return (tid - 108) // 4
        return (tid - 124) // 4

    @property
    def is_honor(self) -> bool:
        return self.suit >= 3

    @property
    def is_wind(self) -> bool:
        return self.suit == 3

    @property
    def is_dragon(self) -> bool:
        return self.suit == 4

    @property
    def is_number(self) -> bool:
        return self.suit < 3

    @property
    def is_terminal(self) -> bool:
        """是否为幺九牌（数牌1/9 或 字牌）"""
        if self.is_honor:
            return True
        return self.rank in (1, 9)

    def display_name(self) -> str:
        """显示名称，如 '1万', '东', '中'"""
        s = self.suit
        r = self.rank
        if s in RANK_NAMES and r in RANK_NAMES[s]:
            return RANK_NAMES[s][r]
        return f"{r}{SUIT_NAMES[s]}"

    def same_suit(self, other: "Tile") -> bool:
        return self.suit == other.suit

    def __eq__(self, other):
        if isinstance(other, Tile):
            return self.tile_id == other.tile_id
        return NotImplemented

    def __lt__(self, other):
        if isinstance(other, Tile):
            return self.tile_id < other.tile_id
        return NotImplemented

    def __hash__(self):
        return self.tile_id

    def __repr__(self):
        return f"Tile({self.display_name()})"


def all_tile_ids() -> list[int]:
    """返回0-135的所有牌ID"""
    return list(range(136))


def tile_from_suit_rank(suit: int, rank: int) -> Tile:
    """从花色和点数创建牌（取该牌的第一张副本）"""
    if suit < 3:
        tid = suit * 36 + (rank - 1) * 4
    elif suit == 3:
        tid = 108 + rank * 4
    else:
        tid = 124 + rank * 4
    return Tile(tid)


def tile_type_id(tile_id: int) -> int:
    """将牌ID映射为34种牌型之一（用于计数/胡牌判定）"""
    if tile_id < 108:
        return tile_id // 4
    return 27 + (tile_id - 108) // 4


def type_id_to_tile_ids(type_id: int) -> list[int]:
    """从牌型ID获取对应的4张牌ID"""
    base = type_id * 4
    if type_id < 27:
        return [base, base + 1, base + 2, base + 3]
    offset = 108 + (type_id - 27) * 4
    return [offset, offset + 1, offset + 2, offset + 3]
