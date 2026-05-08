"""副露（吃、碰、杠）"""

from enum import Enum, auto
from core.tile import Tile


class MeldType(Enum):
    CHI = auto()       # 吃：同花色连续三张
    PONG = auto()      # 碰：三张相同
    KONG = auto()      # 明杠
    CONCEALED_KONG = auto()  # 暗杠
    SMALL_KONG = auto()  # 加杠（碰后补杠）


class Meld:
    """一组副露"""

    __slots__ = ("meld_type", "tiles", "from_player", "from_tile")

    def __init__(
        self,
        meld_type: MeldType,
        tiles: list[Tile],
        from_player: int = -1,
        from_tile: Tile | None = None,
    ):
        self.meld_type = meld_type
        self.tiles = sorted(tiles)
        self.from_player = from_player  # 来源玩家座位号
        self.from_tile = from_tile      # 被吃/碰/杠的那张牌

    @property
    def is_concealed(self) -> bool:
        return self.meld_type == MeldType.CONCEALED_KONG

    @property
    def is_kong(self) -> bool:
        return self.meld_type in (
            MeldType.KONG,
            MeldType.CONCEALED_KONG,
            MeldType.SMALL_KONG,
        )

    def display_name(self) -> str:
        names = "".join(t.display_name() for t in self.tiles)
        type_str = {
            MeldType.CHI: "吃",
            MeldType.PONG: "碰",
            MeldType.KONG: "杠",
            MeldType.CONCEALED_KONG: "暗杠",
            MeldType.SMALL_KONG: "加杠",
        }
        return f"{names}({type_str[self.meld_type]})"

    def __repr__(self):
        return self.display_name()
