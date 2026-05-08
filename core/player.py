"""玩家"""

from core.hand import Hand
from core.meld import Meld
from core.tile import Tile


class Player:
    """一名玩家"""

    def __init__(self, seat: int, name: str = ""):
        self.seat = seat            # 座位号 0-3
        self.name = name or f"玩家{seat + 1}"
        self.hand = Hand()
        self.melds: list[Meld] = []
        self.discards: list[int] = []  # 河牌（打出的牌）
        self.score = 0              # 累计积分
        self.round_score = 0        # 本局积分
        self.is_dealer = False      # 是否庄家
        self.wind = seat            # 门风：0东1南2西3北

    def reset_round(self):
        """重置本局状态"""
        self.hand = Hand()
        self.melds.clear()
        self.discards.clear()
        self.round_score = 0

    def draw(self, tile_id: int):
        self.hand.add(tile_id)

    def discard(self, tile_id: int):
        self.hand.remove(tile_id)
        self.discards.append(tile_id)

    def add_meld(self, meld: Meld):
        self.melds.append(meld)

    @property
    def open_melds(self) -> list[Meld]:
        """明副露（吃/碰/明杠/加杠）"""
        return [m for m in self.melds if not m.is_concealed]

    @property
    def total_hand_size(self) -> int:
        """手牌+副露牌总数"""
        meld_tiles = sum(len(m.tiles) for m in self.melds)
        return self.hand.size + meld_tiles

    def can_concealed_kong(self) -> list[int]:
        """检测暗杠：手中四张相同"""
        counter = self.hand.to_counter()
        return [tid for tid, cnt in counter.items() if cnt == 4]

    def can_small_kong(self) -> list[int]:
        """检测加杠：手中有与碰相同的第四张"""
        result = []
        for meld in self.melds:
            if meld.meld_type.name == "PONG":
                type_id = meld.tiles[0].tile_id // 4
                for tid in self.hand.tile_ids:
                    if tid // 4 == type_id:
                        result.append(tid)
        return result

    def __repr__(self):
        return f"Player({self.name}, 手牌{self.hand.size}张)"
