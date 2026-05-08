"""主游戏界面：组装所有UI组件"""

import random
import pygame
from core.tile import Tile
from core.game import GameState
from core.action_check import PlayerAction
from ai.basic_ai import BasicAI
from ui.tile_renderer import TileRenderer
from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, COLOR_BG, COLOR_BUTTON,
    COLOR_BUTTON_TEXT, COLOR_TEXT, COLOR_HIGHLIGHT,
    COLOR_OVERLAY_WINDOW, COLOR_OVERLAY_TITLE, COLOR_OVERLAY_TEXT, COLOR_OVERLAY_BUTTON,
    COLOR_INFO_BG, COLOR_TILE_EDGE,
    COLOR_TIMER_NORMAL, COLOR_TIMER_WARNING, COLOR_TIMER_CRITICAL,
    FONT_NAME, FONT_SIZE_NORMAL, FONT_SIZE_LARGE, FONT_SIZE_SMALL,
    TILE_WIDTH, TILE_HEIGHT, TILE_GAP,
    TURN_TIME_LIMIT,
    STATE_DEALING, STATE_DRAW, STATE_DISCARD, STATE_WAIT_ACTION, STATE_ROUND_END,
)


class Button:
    """操作按钮"""

    def __init__(self, text: str, x: int, y: int, w: int, h: int, action: dict):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.action = action

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        pygame.draw.rect(surface, COLOR_BUTTON, self.rect, border_radius=4)
        pygame.draw.rect(surface, (100, 100, 100), self.rect, 1, border_radius=4)
        text_surf = font.render(self.text, True, COLOR_BUTTON_TEXT)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def is_clicked(self, pos: tuple[int, int]) -> bool:
        return self.rect.collidepoint(pos)


class GameScreen:
    """主游戏界面"""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("国标麻将")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.tile_renderer = TileRenderer()
        self.tile_renderer.init_fonts()

        self.font_normal = pygame.font.SysFont(FONT_NAME, FONT_SIZE_NORMAL)
        self.font_large = pygame.font.SysFont(FONT_NAME, FONT_SIZE_LARGE)
        self.font_small = pygame.font.SysFont(FONT_NAME, FONT_SIZE_SMALL)

        self.game = GameState()
        self.ai = BasicAI()
        self.selected_tile = -1  # 选中的手牌索引
        self.buttons: list[Button] = []
        self.message = ""        # 底部消息
        self.running = True

        # 延时系统
        self._response_queue: list[int] = []   # 待检查响应的座位队列
        self._response_delay = 0               # 剩余延时(ms)
        self._waiting_player_response = False  # 是否在等玩家点击按钮

        # 游戏结束弹窗
        self.show_game_over = False
        self.overlay_buttons: list[Button] = []

        # 出牌倒计时
        self.turn_timer_ms = TURN_TIME_LIMIT * 1000
        self.timer_active = False

        # 布局坐标
        self._layout = self._calc_layout()

    def _calc_layout(self) -> dict:
        """计算UI布局"""
        cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
        return {
            "hand_y": WINDOW_HEIGHT - 80,           # 玩家手牌Y
            "hand_x_start": cx - 200,               # 玩家手牌起始X
            # 对家(上)
            "top_hand_y": 10,
            "top_hand_x_start": cx - 180,
            "top_discard_y": 70,
            "top_discard_x_start": cx - 120,
            # 右边(座位1)
            "right_hand_x": WINDOW_WIDTH - 50,
            "right_hand_y_start": 100,
            "right_discard_x": WINDOW_WIDTH - 130,
            "right_discard_y_start": 150,
            # 左边(座位3)
            "left_hand_x": 10,
            "left_hand_y_start": 100,
            "left_discard_x": 70,
            "left_discard_y_start": 150,
            # 玩家河牌
            "discard_y": cy + 30,
            "discard_x": cx - 120,
            # 按钮和信息
            "button_y": WINDOW_HEIGHT - 130,
            "info_x": WINDOW_WIDTH - 250,
            "info_y": 100,
        }

    def start_new_game(self):
        """开始新游戏"""
        self.game.init_game(seed=None)
        self.game.deal()
        self.selected_tile = -1
        self.message = "游戏开始！你是玩家1（东家）"
        self.show_game_over = False
        self.overlay_buttons.clear()
        self.timer_active = False
        self.turn_timer_ms = TURN_TIME_LIMIT * 1000
        if self.game.current_player == 0:
            self._update_buttons()
            self._start_timer()
        else:
            self._ai_turn()

    def run(self):
        """主循环"""
        self.start_new_game()
        while self.running:
            self._handle_events()
            self._update()
            self._draw()
            self.clock.tick(30)
        pygame.quit()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._handle_click(event.pos)

    def _handle_click(self, pos: tuple[int, int]):
        """处理鼠标点击"""
        # 游戏结束弹窗状态：只处理弹窗按钮
        if self.show_game_over:
            for btn in self.overlay_buttons:
                if btn.is_clicked(pos):
                    act = btn.action
                    if act == "restart":
                        self.start_new_game()
                    elif act == "quit":
                        self.running = False
                    return
            return

        # 检查按钮点击
        for btn in self.buttons:
            if btn.is_clicked(pos):
                self._execute_action(btn.action)
                return

        # 检查手牌点击（只有轮到自己出牌时）
        if self.game.state == STATE_DISCARD and self.game.current_player == 0:
            self._handle_hand_click(pos)

    def _handle_hand_click(self, pos: tuple[int, int]):
        """处理手牌点击"""
        player = self.game.players[0]
        layout = self._layout
        start_x = layout["hand_x_start"]
        hand_y = layout["hand_y"]

        for i, tile_id in enumerate(player.hand.tile_ids):
            tx = start_x + i * (TILE_WIDTH + TILE_GAP)
            ty = hand_y
            if self.selected_tile == i:
                ty -= 15
            tile_rect = pygame.Rect(tx, ty, TILE_WIDTH, TILE_HEIGHT)
            if tile_rect.collidepoint(pos):
                if self.selected_tile == i:
                    # 二次点击确认出牌
                    self.game.player_discard(tile_id)
                    self.selected_tile = -1
                    self.message = f"你打出 {Tile(tile_id).display_name()}"
                    self._stop_timer()
                    self._after_discard()
                else:
                    self.selected_tile = i
                return

    def _execute_action(self, action: dict):
        """执行玩家选择的动作（响应阶段）"""
        act = action["action"]
        self._waiting_player_response = False
        self.buttons.clear()
        self.selected_tile = -1
        self._stop_timer()

        if act == PlayerAction.WIN:
            self.game.player_win(action["detail"], is_self_draw=False)
            return
        elif act == PlayerAction.KONG:
            concealed = action.get("concealed", False)
            small = action.get("small", False)
            self.game.player_kong(action["detail"], concealed, small)
            self.game.draw_tile()
            self.game.state = STATE_DISCARD
            self.message = "你杠了！请出牌"
            self._update_buttons()
            self._start_timer()
            return
        elif act == PlayerAction.PONG:
            self.game.player_pong()
            self.message = "你碰了！请出牌"
            self._update_buttons()
            self._start_timer()
            return
        elif act == PlayerAction.CHI:
            self.game.player_chi(action["detail"])
            self.message = "你吃了！请出牌"
            self._update_buttons()
            self._start_timer()
            return
        elif act == PlayerAction.PASS:
            # 玩家跳过，继续检查队列中的下一个
            self._check_next_response()
            return

    # ── 响应队列系统 ──

    def _after_discard(self):
        """任意玩家出牌后：启动响应检查队列"""
        if self.game.round_over:
            self._update_buttons()
            return

        n = len(self.game.players)
        discard_from = self.game.last_discard_from
        # 按座位顺序构建待检查队列（跳过出牌者）
        self._response_queue = [
            s for s in range(n) if s != discard_from
        ]
        self._response_delay = 400
        self._waiting_player_response = False
        self.buttons.clear()
        self._stop_timer()
        # 清理残留的待处理状态
        if hasattr(self, '_pending_discard'):
            del self._pending_discard
        if hasattr(self, '_pending_ai_action'):
            del self._pending_ai_action

    def _check_next_response(self):
        """检查队列中下一个玩家的响应"""
        if self.game.round_over:
            self._update_buttons()
            return

        if not self._response_queue:
            self._advance_turn()
            return

        from core.action_check import get_available_actions
        seat = self._response_queue.pop(0)
        player = self.game.players[seat]
        actions = get_available_actions(
            player.hand, player.melds, self.game.last_discard,
            False, seat, self.game.last_discard_from,
        )
        real = [a for a in actions if a["action"] != PlayerAction.PASS]

        if not real:
            if self._response_queue:
                self._response_delay = 150
            else:
                self._advance_turn()
            return

        if seat == 0:
            self.game.current_player = 0
            self.game.state = STATE_WAIT_ACTION
            self._waiting_player_response = True
            self.message = "轮到你响应..."
            self._update_buttons()
            self._start_timer()
            return

        # AI玩家：延时后执行决策
        self.game.current_player = seat
        chosen = self.ai.choose_action(actions, player.hand, player.melds)
        self._pending_ai_action = (seat, chosen, player)
        self._response_delay = 500

    def _process_ai_response(self, seat, chosen, player):
        """执行AI的响应决策"""
        act = chosen["action"]

        if act == PlayerAction.WIN:
            self.game.player_win(self.game.last_discard, False)
            self.message = f"{player.name} 胡牌！"
            return

        if act == PlayerAction.PONG:
            self.game.player_pong()
            self.message = f"{player.name} 碰！"
            self._response_delay = 600
            self._pending_discard = seat
            return

        if act == PlayerAction.KONG:
            self.game.player_kong(chosen["detail"])
            self.game.draw_tile()
            self.game.state = STATE_DISCARD
            self.message = f"{player.name} 杠！"
            self._response_delay = 600
            self._pending_discard = seat
            return

        if act == PlayerAction.CHI:
            self.game.player_chi(chosen["detail"])
            self.message = f"{player.name} 吃！"
            self._response_delay = 600
            self._pending_discard = seat
            return

    def _ai_discard_after_action(self, seat):
        """AI碰/吃/杠后出牌"""
        if self.game.round_over:
            return
        player = self.game.players[seat]
        tile_id = self.ai.choose_discard(player.hand, player.melds)
        self.game.player_discard(tile_id)
        self.message = f"{player.name} 打出 {Tile(tile_id).display_name()}"
        self._after_discard()

    def _advance_turn(self):
        """没人响应，进入下一个玩家的回合"""
        self.game.next_turn()
        if self.game.current_player == 0:
            self.game.draw_tile()
            self.message = "轮到你出牌"
            self._update_buttons()
            self._start_timer()
        else:
            self._ai_turn()

    def _ai_turn(self):
        """AI回合：摸牌 → 出牌 → 响应检查"""
        if self.game.round_over:
            self._update_buttons()
            return

        if self.game.state == STATE_DRAW:
            self.game.draw_tile()

        if self.game.round_over:
            self._update_buttons()
            return

        if self.game.state == STATE_DISCARD and self.game.current_player != 0:
            player = self.game.players[self.game.current_player]
            tile_id = self.ai.choose_discard(player.hand, player.melds)
            self.game.player_discard(tile_id)
            self.message = f"{player.name} 打出 {Tile(tile_id).display_name()}"
            self._after_discard()
            return

        self._update_buttons()

    # ── 倒计时系统 ──

    def _start_timer(self):
        """启动出牌倒计时"""
        self.turn_timer_ms = TURN_TIME_LIMIT * 1000
        self.timer_active = True

    def _stop_timer(self):
        """停止倒计时"""
        self.timer_active = False

    def _auto_discard(self):
        """倒计时超时自动操作"""
        self._stop_timer()
        if self.game.round_over:
            return

        # 响应阶段超时 → 自动过
        if self.game.state == STATE_WAIT_ACTION and self.game.current_player == 0:
            self._waiting_player_response = False
            self.buttons.clear()
            self._check_next_response()
            return

        # 出牌阶段超时 → 随机出一张
        if self.game.state == STATE_DISCARD and self.game.current_player == 0:
            player = self.game.players[0]
            if player.hand.tile_ids:
                tile_id = random.choice(player.hand.tile_ids)
                self.game.player_discard(tile_id)
                self.selected_tile = -1
                self.message = f"超时！自动打出 {Tile(tile_id).display_name()}"
                self._after_discard()

    def _update_buttons(self):
        """更新操作按钮"""
        self.buttons.clear()
        if self.game.state == STATE_WAIT_ACTION and self.game.current_player == 0:
            actions = self.game.get_actions_for_tile(self.game.last_discard, False)
            bx = self._layout["hand_x_start"]
            by = self._layout["button_y"]
            for act in actions:
                name = {
                    PlayerAction.WIN: "胡",
                    PlayerAction.KONG: "杠",
                    PlayerAction.PONG: "碰",
                    PlayerAction.CHI: "吃",
                    PlayerAction.PASS: "过",
                }.get(act["action"], "?")
                btn = Button(name, bx, by, 60, 30, act)
                self.buttons.append(btn)
                bx += 70

        if self.game.state == STATE_DISCARD and self.game.current_player == 0 and not self._response_queue:
            # 检查自摸胡（仅在非响应队列阶段）
            player = self.game.players[0]
            from core.action_check import check_win
            last_tile = player.hand.tile_ids[-1] if player.hand.tile_ids else -1
            if last_tile >= 0 and check_win(player.hand, player.melds, last_tile):
                self.buttons = [Button("自摸胡", self._layout["hand_x_start"],
                                       self._layout["button_y"], 80, 30,
                                       {"action": PlayerAction.WIN, "detail": last_tile})]

    # ── 更新逻辑 ──

    def _update(self):
        """每帧更新：处理延时计时器"""
        # 游戏结束 → 显示弹窗（仅一次）
        if self.game.round_over and not self.show_game_over:
            self._show_game_over()
            return

        if self.show_game_over:
            return

        # 倒计时递减（仅人类玩家）
        if self.timer_active and self.game.current_player == 0:
            self.turn_timer_ms -= self.clock.get_time()
            if self.turn_timer_ms <= 0:
                self.turn_timer_ms = 0
                self._auto_discard()
                return

        # 响应队列延时处理
        if self._response_delay > 0:
            self._response_delay -= self.clock.get_time()
            if self._response_delay <= 0:
                self._response_delay = 0
                if hasattr(self, '_pending_discard'):
                    seat = self._pending_discard
                    del self._pending_discard
                    self._ai_discard_after_action(seat)
                elif hasattr(self, '_pending_ai_action'):
                    seat, chosen, player = self._pending_ai_action
                    del self._pending_ai_action
                    self._process_ai_response(seat, chosen, player)
                elif not self._waiting_player_response:
                    self._check_next_response()

    # ── 游戏结束弹窗 ──

    def _show_game_over(self):
        """创建游戏结束弹窗"""
        self.show_game_over = True
        self._stop_timer()

        cx = WINDOW_WIDTH // 2
        cy = WINDOW_HEIGHT // 2
        bw, bh = 140, 40
        gap = 30
        by = cy + 120

        self.overlay_buttons = [
            Button("再来一局", cx - bw - gap // 2, by, bw, bh, "restart"),
            Button("退出游戏", cx + gap // 2, by, bw, bh, "quit"),
        ]

    def _draw_game_over(self):
        """绘制游戏结束弹窗"""
        # 半透明遮罩
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        # 弹窗面板
        panel_w, panel_h = 500, 360
        px = (WINDOW_WIDTH - panel_w) // 2
        py = (WINDOW_HEIGHT - panel_h) // 2
        panel_rect = pygame.Rect(px, py, panel_w, panel_h)
        pygame.draw.rect(self.screen, COLOR_OVERLAY_WINDOW, panel_rect, border_radius=8)
        pygame.draw.rect(self.screen, COLOR_TILE_EDGE, panel_rect, 2, border_radius=8)

        # 标题和内容
        if self.game.winner >= 0:
            winner = self.game.players[self.game.winner]
            title = f"{winner.name} {self.game.win_type}胡牌！"
            title_color = COLOR_OVERLAY_TITLE
        else:
            title = "流局！"
            title_color = COLOR_OVERLAY_TEXT

        title_surf = self.font_large.render(title, True, title_color)
        title_rect = title_surf.get_rect(centerx=WINDOW_WIDTH // 2, top=py + 20)
        self.screen.blit(title_surf, title_rect)

        # 番型详情
        content_y = py + 80
        if self.game.winner >= 0 and self.game.fan_result:
            for name, fan in self.game.fan_result:
                line = f"{name}: {fan}番"
                text = self.font_normal.render(line, True, COLOR_OVERLAY_TEXT)
                self.screen.blit(text, (px + 40, content_y))
                content_y += 28

            content_y += 10
            total_text = self.font_large.render(f"总番: {self.game.total_fan}", True, COLOR_OVERLAY_TITLE)
            total_rect = total_text.get_rect(centerx=WINDOW_WIDTH // 2, top=content_y)
            self.screen.blit(total_text, total_rect)
        elif self.game.winner < 0:
            msg = self.font_normal.render("牌墙摸完，无人胡牌", True, COLOR_OVERLAY_TEXT)
            msg_rect = msg.get_rect(centerx=WINDOW_WIDTH // 2, top=content_y)
            self.screen.blit(msg, msg_rect)

        # 按钮
        for btn in self.overlay_buttons:
            btn.draw(self.screen, self.font_normal)

    # ── 绘制方法 ──

    def _draw(self):
        """绘制整个界面"""
        self.screen.fill(COLOR_BG)
        self._draw_info()
        self._draw_player_hand()
        self._draw_opponents()
        self._draw_discards()
        self._draw_buttons()
        self._draw_message()
        self._draw_timer()
        if self.show_game_over:
            self._draw_game_over()
        pygame.display.flip()

    def _draw_player_hand(self):
        """绘制玩家手牌"""
        player = self.game.players[0]
        layout = self._layout
        start_x = layout["hand_x_start"]
        y = layout["hand_y"]

        for i, tile_id in enumerate(player.hand.tile_ids):
            tile = Tile(tile_id)
            self.tile_renderer.draw_tile(
                self.screen, tile,
                start_x + i * (TILE_WIDTH + TILE_GAP), y,
                selected=(self.selected_tile == i),
            )

        # 绘制副露
        meld_x = start_x + len(player.hand.tile_ids) * (TILE_WIDTH + TILE_GAP) + 20
        for meld in player.melds:
            for t in meld.tiles:
                self.tile_renderer.draw_tile(self.screen, t, meld_x, y)
                meld_x += TILE_WIDTH + 2
            meld_x += 10

    def _draw_opponents(self):
        """绘制3个AI对手的手牌（牌背）和副露"""
        layout = self._layout
        # 座位2：对家(上)
        p2 = self.game.players[2]
        for i in range(p2.hand.size):
            self.tile_renderer.draw_tile_back(
                self.screen,
                layout["top_hand_x_start"] + i * 22,
                layout["top_hand_y"],
                small=True,
            )
        meld_x = layout["top_hand_x_start"] + p2.hand.size * 22 + 10
        for meld in p2.melds:
            for t in meld.tiles:
                self.tile_renderer.draw_tile(self.screen, t, meld_x, layout["top_hand_y"], small=True)
                meld_x += 20
            meld_x += 6

        # 座位1：右边
        p1 = self.game.players[1]
        for i in range(p1.hand.size):
            self.tile_renderer.draw_tile_back(
                self.screen,
                layout["right_hand_x"],
                layout["right_hand_y_start"] + i * 22,
                small=True,
            )
        meld_y = layout["right_hand_y_start"] + p1.hand.size * 22 + 10
        for meld in p1.melds:
            for t in meld.tiles:
                self.tile_renderer.draw_tile(self.screen, t, layout["right_hand_x"], meld_y, small=True)
                meld_y += 20
            meld_y += 6

        # 座位3：左边
        p3 = self.game.players[3]
        for i in range(p3.hand.size):
            self.tile_renderer.draw_tile_back(
                self.screen,
                layout["left_hand_x"],
                layout["left_hand_y_start"] + i * 22,
                small=True,
            )
        meld_y = layout["left_hand_y_start"] + p3.hand.size * 22 + 10
        for meld in p3.melds:
            for t in meld.tiles:
                self.tile_renderer.draw_tile(self.screen, t, layout["left_hand_x"], meld_y, small=True)
                meld_y += 20
            meld_y += 6

        # 玩家名称标签（当前玩家高亮）
        wind_names = ["东", "南", "西", "北"]
        labels = [
            (layout["top_hand_x_start"], layout["top_hand_y"] - 18, 2),
            (layout["right_hand_x"] - 50, layout["right_hand_y_start"] - 18, 1),
            (layout["left_hand_x"], layout["left_hand_y_start"] - 18, 3),
        ]
        for lx, ly, seat in labels:
            p = self.game.players[seat]
            name = f"{p.name}({wind_names[seat]})"
            if seat == self.game.current_player:
                name = f"▶ {name}"
            color = COLOR_HIGHLIGHT if seat == self.game.current_player else COLOR_TEXT
            text = self.font_small.render(name, True, color)
            self.screen.blit(text, (lx, ly))

    def _draw_discards(self):
        """绘制所有玩家的河牌"""
        layout = self._layout
        last_from = self.game.last_discard_from
        last_tile = self.game.last_discard

        # 玩家0(下)的河牌
        p0 = self.game.players[0]
        for i, tile_id in enumerate(p0.discards):
            tile = Tile(tile_id)
            col = i % 10
            row = i // 10
            hl = (0 == last_from and tile_id == last_tile)
            self.tile_renderer.draw_tile(
                self.screen, tile,
                layout["discard_x"] + col * 30, layout["discard_y"] + row * 32,
                small=True, highlight=hl,
            )

        # 对家2(上)的河牌
        p2 = self.game.players[2]
        for i, tile_id in enumerate(p2.discards):
            tile = Tile(tile_id)
            col = i % 10
            row = i // 10
            hl = (2 == last_from and tile_id == last_tile)
            self.tile_renderer.draw_tile(
                self.screen, tile,
                layout["top_discard_x_start"] + col * 30,
                layout["top_discard_y"] + row * 32,
                small=True, highlight=hl,
            )

        # 右家1的河牌
        p1 = self.game.players[1]
        for i, tile_id in enumerate(p1.discards):
            tile = Tile(tile_id)
            col = i % 4
            row = i // 4
            hl = (1 == last_from and tile_id == last_tile)
            self.tile_renderer.draw_tile(
                self.screen, tile,
                layout["right_discard_x"] - col * 30,
                layout["right_discard_y_start"] + row * 32,
                small=True, highlight=hl,
            )

        # 左家3的河牌
        p3 = self.game.players[3]
        for i, tile_id in enumerate(p3.discards):
            tile = Tile(tile_id)
            col = i % 4
            row = i // 4
            hl = (3 == last_from and tile_id == last_tile)
            self.tile_renderer.draw_tile(
                self.screen, tile,
                layout["left_discard_x"] + col * 30,
                layout["left_discard_y_start"] + row * 32,
                small=True, highlight=hl,
            )

    def _draw_buttons(self):
        """绘制操作按钮"""
        for btn in self.buttons:
            btn.draw(self.screen, self.font_normal)

    def _draw_message(self):
        """绘制底部消息"""
        if self.message:
            text = self.font_normal.render(self.message, True, COLOR_HIGHLIGHT)
            rect = text.get_rect(centerx=WINDOW_WIDTH // 2, bottom=WINDOW_HEIGHT - 10)
            self.screen.blit(text, rect)

    def _draw_timer(self):
        """绘制出牌倒计时"""
        if not self.timer_active or self.game.current_player != 0:
            return
        if self.show_game_over:
            return

        secs = max(0, self.turn_timer_ms // 1000)
        # 颜色随时间变化
        if secs > 10:
            color = COLOR_TIMER_NORMAL
        elif secs > 5:
            color = COLOR_TIMER_WARNING
        else:
            color = COLOR_TIMER_CRITICAL

        layout = self._layout
        timer_text = f"{secs}s"
        text = self.font_large.render(timer_text, True, color)
        tx = layout["hand_x_start"] - 60
        ty = layout["hand_y"] + 10
        self.screen.blit(text, (tx, ty))

    def _draw_info(self):
        """绘制游戏信息（带背景面板）"""
        layout = self._layout
        x, y = layout["info_x"], layout["info_y"]

        # 半透明背景面板
        info_bg = pygame.Surface((240, 200), pygame.SRCALPHA)
        info_bg.fill((COLOR_INFO_BG[0], COLOR_INFO_BG[1], COLOR_INFO_BG[2], 180))
        self.screen.blit(info_bg, (x - 10, y - 10))

        wind_names = ["东", "南", "西", "北"]
        lines = []
        for i, p in enumerate(self.game.players):
            tag = "→ " if i == self.game.current_player else "  "
            dealer = " [庄]" if p.is_dealer else ""
            lines.append(f"{tag}{p.name}({wind_names[i]}){dealer}")
            lines.append(f"    手牌{p.hand.size} 副露{len(p.melds)}")
        lines.append("")
        lines.append(f"牌墙: {self.game.wall.remaining}张")
        if self.game.winner >= 0:
            winner = self.game.players[self.game.winner]
            lines.append(f"赢家: {winner.name}")
            lines.append(f"番型:")
            for name, fan in self.game.fan_result:
                lines.append(f"  {name}: {fan}番")
            lines.append(f"总番: {self.game.total_fan}")

        for i, line in enumerate(lines):
            color = COLOR_TEXT
            if "番" in line or "赢家" in line:
                color = COLOR_HIGHLIGHT
            text = self.font_small.render(line, True, color)
            self.screen.blit(text, (x, y + i * 20))
