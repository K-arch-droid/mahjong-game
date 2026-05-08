"""牌墙管理：洗牌与摸牌"""

import random
from core.tile import all_tile_ids


class Wall:
    """牌墙"""

    def __init__(self, seed: int | None = None):
        self._tiles: list[int] = []
        self._dead_wall_size = 14
        self._dead_wall: list[int] = []
        self._draw_index = 0
        self._dora_indicators: list[int] = []
        self.reset(seed)

    def reset(self, seed: int | None = None):
        """洗牌重置"""
        self._tiles = all_tile_ids()
        if seed is not None:
            random.seed(seed)
        random.shuffle(self._tiles)
        # 最后14张为海底牌（死墙）
        self._dead_wall = self._tiles[-self._dead_wall_size:]
        self._tiles = self._tiles[:-self._dead_wall_size]
        self._draw_index = 0
        # 第一张宝牌指示牌
        self._dora_indicators = [self._dead_wall[0]] if self._dead_wall else []

    def draw(self) -> int | None:
        """摸一张牌，牌墙空则返回None"""
        if self._draw_index >= len(self._tiles):
            return None
        tile_id = self._tiles[self._draw_index]
        self._draw_index += 1
        return tile_id

    def draw_from_dead(self) -> int | None:
        """从海底摸牌（杠后补牌）"""
        if not self._dead_wall:
            return None
        return self._dead_wall.pop(0)

    @property
    def remaining(self) -> int:
        return len(self._tiles) - self._draw_index

    @property
    def is_empty(self) -> bool:
        return self.remaining <= 0

    @property
    def dora_indicators(self) -> list[int]:
        return list(self._dora_indicators)
