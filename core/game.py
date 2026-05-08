"""游戏状态机"""

from core.wall import Wall
from core.player import Player
from core.hand import Hand
from core.meld import Meld, MeldType
from core.tile import Tile, tile_type_id
from core.action_check import (
    get_available_actions,
    PlayerAction,
    check_concealed_kong,
    check_small_kong,
)
from core.win_check import can_win, get_winning_tiles
from scoring.fan_check import calculate_fan
from config import STATE_DEALING, STATE_DRAW, STATE_DISCARD, STATE_WAIT_ACTION, STATE_ROUND_END


class GameState:
    """游戏状态"""

    def __init__(self):
        self.state = STATE_DEALING
        self.current_player = 0    # 当前行动玩家
        self.dealer = 0            # 庄家座位
        self.wall = Wall()
        self.players: list[Player] = []
        self.last_discard = -1     # 最近被打出的牌
        self.last_discard_from = -1  # 出牌者座位
        self.pending_actions: list[dict] = []  # 待处理的动作
        self.winner = -1           # 赢家座位
        self.win_type = ""         # 自摸/点炮
        self.win_tile = -1         # 胡的那张牌
        self.fan_result = []       # 番型结果
        self.total_fan = 0         # 总番数
        self.round_over = False
        self.action_log: list[str] = []  # 操作日志

    def init_game(self, num_players: int = 4, seed: int | None = None):
        """初始化游戏"""
        self.players = [Player(i) for i in range(num_players)]
        self.players[self.dealer].is_dealer = True
        self.wall = Wall(seed)
        self.state = STATE_DEALING
        self.round_over = False
        self.winner = -1
        self.action_log.clear()

    def deal(self):
        """发牌：每人13张，庄家14张"""
        for player in self.players:
            for _ in range(13):
                tile_id = self.wall.draw()
                if tile_id is not None:
                    player.hand.add(tile_id)
        # 庄家摸第14张
        tile_id = self.wall.draw()
        if tile_id is not None:
            self.players[self.dealer].draw(tile_id)
        self.current_player = self.dealer
        self.state = STATE_DISCARD
        self._log(f"发牌完成，庄家: {self.players[self.dealer].name}")

    def draw_tile(self) -> int | None:
        """当前玩家摸牌"""
        if self.wall.is_empty:
            self._draw_check()
            return None
        tile_id = self.wall.draw()
        if tile_id is not None:
            self.players[self.current_player].draw(tile_id)
            self.state = STATE_DISCARD
        return tile_id

    def _draw_check(self):
        """牌墙空了，检查流局"""
        self.state = STATE_ROUND_END
        self.round_over = True
        self.winner = -1
        self._log("牌墙摸完，流局")

    def get_current_hand(self) -> Hand:
        return self.players[self.current_player].hand

    def get_current_melds(self) -> list[Meld]:
        return self.players[self.current_player].melds

    def get_actions_for_tile(self, tile_id: int, is_self_draw: bool) -> list[dict]:
        """获取当前玩家可执行的动作"""
        player = self.players[self.current_player]
        return get_available_actions(
            player.hand, player.melds, tile_id,
            is_self_draw, self.current_player, self.last_discard_from,
        )

    def player_discard(self, tile_id: int):
        """当前玩家出牌"""
        player = self.players[self.current_player]
        player.discard(tile_id)
        self.last_discard = tile_id
        self.last_discard_from = self.current_player
        self._log(f"{player.name} 打出 {Tile(tile_id).display_name()}")
        self.state = STATE_WAIT_ACTION

    def player_chi(self, combo: list[int]):
        """当前玩家吃牌"""
        player = self.players[self.current_player]
        # 从手牌移除吃用的两张
        for type_id in combo:
            for tid in player.hand.tile_ids:
                if tile_type_id(tid) == type_id:
                    player.hand.remove(tid)
                    break
        # 创建副露
        from core.tile import type_id_to_tile_ids
        meld_tiles = [Tile(type_id_to_tile_ids(tid)[0]) for tid in combo]
        meld_tiles.append(Tile(self.last_discard))
        meld = Meld(MeldType.CHI, meld_tiles, self.last_discard_from, Tile(self.last_discard))
        player.add_meld(meld)
        self._log(f"{player.name} 吃 {Tile(self.last_discard).display_name()}")
        self.state = STATE_DISCARD

    def player_pong(self):
        """当前玩家碰牌"""
        player = self.players[self.current_player]
        type_id = tile_type_id(self.last_discard)
        # 从手牌移除两张
        removed = 0
        for tid in list(player.hand.tile_ids):
            if tile_type_id(tid) == type_id and removed < 2:
                player.hand.remove(tid)
                removed += 1
        meld_tiles = [Tile(self.last_discard) for _ in range(3)]
        meld = Meld(MeldType.PONG, meld_tiles, self.last_discard_from, Tile(self.last_discard))
        player.add_meld(meld)
        self._log(f"{player.name} 碰 {Tile(self.last_discard).display_name()}")
        self.state = STATE_DISCARD

    def player_kong(self, type_id: int, concealed: bool = False, small: bool = False):
        """当前玩家杠牌"""
        player = self.players[self.current_player]
        if concealed:
            # 暗杠：从手牌移除四张
            removed = []
            for tid in list(player.hand.tile_ids):
                if tile_type_id(tid) == type_id and len(removed) < 4:
                    player.hand.remove(tid)
                    removed.append(tid)
            meld_tiles = [Tile(tid) for tid in removed]
            meld = Meld(MeldType.CONCEALED_KONG, meld_tiles)
            player.add_meld(meld)
            self._log(f"{player.name} 暗杠 {Tile(removed[0]).display_name()}")
        elif small:
            # 加杠：找到对应的碰，补一张
            for m in player.melds:
                if m.meld_type == MeldType.PONG and tile_type_id(m.tiles[0].tile_id) == type_id:
                    for tid in player.hand.tile_ids:
                        if tile_type_id(tid) == type_id:
                            player.hand.remove(tid)
                            m.tiles.append(Tile(tid))
                            m.meld_type = MeldType.SMALL_KONG
                            break
                    break
            self._log(f"{player.name} 加杠")
        else:
            # 明杠
            removed = 0
            for tid in list(player.hand.tile_ids):
                if tile_type_id(tid) == type_id and removed < 3:
                    player.hand.remove(tid)
                    removed += 1
            meld_tiles = [Tile(self.last_discard) for _ in range(4)]
            meld = Meld(MeldType.KONG, meld_tiles, self.last_discard_from, Tile(self.last_discard))
            player.add_meld(meld)
            self._log(f"{player.name} 杠 {Tile(self.last_discard).display_name()}")

    def player_win(self, tile_id: int, is_self_draw: bool):
        """当前玩家胡牌"""
        player = self.players[self.current_player]
        self.winner = self.current_player
        self.win_tile = tile_id
        self.win_type = "自摸" if is_self_draw else "点炮"
        self.state = STATE_ROUND_END
        self.round_over = True

        # 计算番型（点炮需要先加到手牌再计算，算完移除）
        if not is_self_draw:
            player.hand.add(tile_id)
        counter = player.hand.to_counter()
        self.fan_result, self.total_fan = calculate_fan(
            counter, player.melds, is_self_draw, tile_id,
            player.is_dealer, player.wind, self.last_discard_from,
        )
        if not is_self_draw:
            player.hand.remove(tile_id)

        self._log(f"{player.name} {self.win_type}胡牌！总番: {self.total_fan}")

    def next_turn(self):
        """进入下一个玩家的回合"""
        self.current_player = (self.current_player + 1) % len(self.players)
        self.state = STATE_DRAW

    def get_winning_tiles(self) -> list[int]:
        """获取当前玩家的听牌列表"""
        player = self.players[self.current_player]
        type_ids = get_winning_tiles(player.hand.to_counter(), player.melds)
        result = []
        for tid in type_ids:
            from core.tile import type_id_to_tile_ids
            result.extend(type_id_to_tile_ids(tid))
        return result

    def get_scores(self) -> list[dict]:
        """获取所有玩家的积分信息"""
        result = []
        for p in self.players:
            result.append({
                "name": p.name,
                "seat": p.seat,
                "score": p.score,
                "round_score": p.round_score,
                "is_dealer": p.is_dealer,
                "hand_size": p.hand.size,
                "meld_count": len(p.melds),
            })
        return result

    def _log(self, msg: str):
        self.action_log.append(msg)

    def get_log(self, count: int = 10) -> list[str]:
        return self.action_log[-count:]
