"""手牌管理：列表与计数器双向转换"""

from collections import Counter
from core.tile import Tile, tile_type_id


class Hand:
    """手牌管理器"""

    def __init__(self, tile_ids: list[int] | None = None):
        self._tile_ids: list[int] = sorted(tile_ids or [])

    @property
    def tile_ids(self) -> list[int]:
        return list(self._tile_ids)

    @property
    def tiles(self) -> list[Tile]:
        return [Tile(tid) for tid in self._tile_ids]

    @property
    def size(self) -> int:
        return len(self._tile_ids)

    def add(self, tile_id: int):
        self._tile_ids.append(tile_id)
        self._tile_ids.sort()

    def remove(self, tile_id: int):
        self._tile_ids.remove(tile_id)

    def has(self, tile_id: int) -> bool:
        return tile_id in self._tile_ids

    def to_counter(self) -> Counter:
        """转为牌型计数器（34种牌型）"""
        return Counter(tile_type_id(tid) for tid in self._tile_ids)

    def sort(self):
        self._tile_ids.sort()

    def copy(self) -> "Hand":
        return Hand(list(self._tile_ids))

    def __len__(self):
        return len(self._tile_ids)

    def __repr__(self):
        names = [Tile(tid).display_name() for tid in self._tile_ids]
        return f"Hand({', '.join(names)})"


def counter_to_tile_ids(counter: Counter) -> list[int]:
    """将牌型计数器还原为牌ID列表（每种取第一张）"""
    from core.tile import type_id_to_tile_ids

    result = []
    for type_id, count in counter.items():
        available = type_id_to_tile_ids(type_id)
        result.extend(available[:count])
    return sorted(result)
