"""牌面渲染：用Pygame绘制麻将牌"""

import pygame
from core.tile import Tile
from config import (
    TILE_WIDTH, TILE_HEIGHT,
    COLOR_TILE_FACE, COLOR_TILE_BACK, COLOR_TILE_EDGE,
    COLOR_TEXT, COLOR_RED, COLOR_GREEN,
    COLOR_TILE_WAN, COLOR_TILE_TIAO, COLOR_TILE_TONG, COLOR_TILE_FENG, COLOR_TILE_JIAN,
    COLOR_DISCARD_HIGHLIGHT,
    FONT_NAME, FONT_SIZE_TILE,
)

SUIT_TILE_COLORS = {
    0: COLOR_TILE_WAN,
    1: COLOR_TILE_TIAO,
    2: COLOR_TILE_TONG,
    3: COLOR_TILE_FENG,
    4: COLOR_TILE_JIAN,
}


class TileRenderer:
    """牌面渲染器"""

    def __init__(self):
        self._font = None
        self._small_font = None

    def init_fonts(self):
        """初始化字体（需在pygame.display.set_mode之后调用）"""
        self._font = pygame.font.SysFont(FONT_NAME, FONT_SIZE_TILE)
        self._small_font = pygame.font.SysFont(FONT_NAME, 12)

    def draw_tile(
        self,
        surface: pygame.Surface,
        tile: Tile,
        x: int,
        y: int,
        selected: bool = False,
        face_up: bool = True,
        small: bool = False,
        highlight: bool = False,
    ):
        """绘制一张牌

        Args:
            surface: 绘制目标
            tile: 牌对象
            x, y: 左上角坐标
            selected: 是否选中（上移）
            small: 是否小尺寸（河牌用）
            highlight: 是否高亮（最近打出的牌）
        """
        if self._font is None:
            self.init_fonts()

        w = TILE_WIDTH if not small else 28
        h = TILE_HEIGHT if not small else 38
        draw_y = y - 15 if selected else y

        # 绘制牌背或牌面
        rect = pygame.Rect(x, draw_y, w, h)
        if face_up:
            # 牌面阴影
            pygame.draw.rect(surface, (80, 80, 80), rect.move(2, 2))
            # 按花色选择底色
            face_color = SUIT_TILE_COLORS.get(tile.suit, COLOR_TILE_FACE)
            pygame.draw.rect(surface, face_color, rect)
            # 边框
            pygame.draw.rect(surface, COLOR_TILE_EDGE, rect, 1)
            # 高亮选中
            if selected:
                pygame.draw.rect(surface, (255, 215, 0), rect, 2)
            # 高亮最近打出的牌
            if highlight:
                pygame.draw.rect(surface, COLOR_DISCARD_HIGHLIGHT, rect, 2)
            # 绘制牌面文字
            self._draw_tile_text(surface, tile, x, draw_y, w, h, small)
        else:
            # 牌背
            pygame.draw.rect(surface, (50, 50, 80), rect)
            pygame.draw.rect(surface, COLOR_TILE_EDGE, rect, 1)
            # 牌背装饰线
            inner = rect.inflate(-6, -6)
            pygame.draw.rect(surface, (70, 70, 120), inner, 1)

    def _draw_tile_text(
        self,
        surface: pygame.Surface,
        tile: Tile,
        x: int,
        y: int,
        w: int,
        h: int,
        small: bool,
    ):
        """绘制牌面文字"""
        name = tile.display_name()
        font = self._small_font if small else self._font

        # 颜色选择
        color = COLOR_TEXT
        if tile.is_dragon:
            if tile.rank == 0:
                color = COLOR_RED      # 红中
            elif tile.rank == 1:
                color = COLOR_GREEN    # 发财
            else:
                color = COLOR_TEXT     # 白板
        elif tile.is_wind:
            color = (30, 30, 150)      # 风牌深蓝

        text = font.render(name, True, color)
        text_rect = text.get_rect(center=(x + w // 2, y + h // 2))
        surface.blit(text, text_rect)

    def draw_tile_back(
        self, surface: pygame.Surface, x: int, y: int, small: bool = False
    ):
        """绘制牌背（无牌面信息）"""
        w = TILE_WIDTH if not small else 28
        h = TILE_HEIGHT if not small else 38
        rect = pygame.Rect(x, y, w, h)
        pygame.draw.rect(surface, (50, 50, 80), rect)
        pygame.draw.rect(surface, COLOR_TILE_EDGE, rect, 1)
        inner = rect.inflate(-6, -6)
        pygame.draw.rect(surface, (70, 70, 120), inner, 1)
