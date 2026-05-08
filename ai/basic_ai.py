"""基础AI对手：贪心策略"""

from collections import Counter
from core.tile import Tile, tile_type_id
from core.hand import Hand
from core.meld import Meld
from core.win_check import can_win, get_winning_tiles
from core.action_check import PlayerAction


class BasicAI:
    """基础AI，贪心策略出牌和响应"""

    def choose_discard(self, hand: Hand, melds: list[Meld]) -> int:
        """选择要打出的牌

        策略：评估每张牌打出后的手牌质量，选最差的牌打出
        """
        tile_ids = hand.tile_ids
        if len(tile_ids) % 3 != 1:
            return tile_ids[0] if tile_ids else -1

        best_tile = tile_ids[0]
        best_score = float("inf")

        for tid in tile_ids:
            test_hand = hand.copy()
            test_hand.remove(tid)
            score = self._evaluate_hand(test_hand, melds)
            if score < best_score:
                best_score = score
                best_tile = tid

        return best_tile

    def choose_action(
        self, actions: list[dict], hand: Hand, melds: list[Meld]
    ) -> dict:
        """选择响应动作

        策略：胡 > 杠 > 碰 > 吃 > 过
        """
        for action in actions:
            if action["action"] == PlayerAction.WIN:
                return action
        for action in actions:
            if action["action"] == PlayerAction.KONG:
                return action
        for action in actions:
            if action["action"] == PlayerAction.PONG:
                # 碰后评估手牌质量
                return action
        for action in actions:
            if action["action"] == PlayerAction.CHI:
                return action
        return {"action": PlayerAction.PASS, "detail": None}

    def _evaluate_hand(self, hand: Hand, melds: list[Meld]) -> float:
        """评估手牌质量（越高越好）"""
        counter = hand.to_counter()
        score = 0.0

        # 检查听牌数量
        waits = get_winning_tiles(counter, melds)
        if waits:
            return 100 + len(waits) * 10

        for type_id, cnt in counter.items():
            if cnt == 0:
                continue
            tile = Tile(type_id * 4)
            if cnt == 3:
                score += 15  # 刻子加分
            elif cnt == 2:
                score += 5   # 对子加分
            elif cnt == 1:
                score -= 3   # 孤张扣分
                # 有相邻牌则加分（搭子潜力）
                if tile.is_number:
                    if counter.get(type_id - 1, 0) > 0:
                        score += 2
                    if counter.get(type_id + 1, 0) > 0:
                        score += 2
                    if counter.get(type_id - 2, 0) > 0 and counter.get(type_id - 1, 0) > 0:
                        score += 1
                    if counter.get(type_id + 1, 0) > 0 and counter.get(type_id + 2, 0) > 0:
                        score += 1

        return score + len(melds) * 8
