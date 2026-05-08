"""国标麻将番型定义

番型从高到低排列，互斥规则见 EXCLUSIVE_RULES
"""

from dataclasses import dataclass


@dataclass
class FanType:
    """番型定义"""
    name: str        # 番型名称
    fan: int         # 番数
    description: str  # 简要说明


# ===== 88番 =====
BIG_FOUR_WINDS = FanType("大四喜", 88, "和牌中有东南西北四副刻子")
BIG_THREE_DRAGONS = FanType("大三元", 88, "和牌中有中发白三副刻子")
NINE_GATES = FanType("九莲宝灯", 88, "同花色1112345678999+任意一张该花色牌")
FOUR_KONGS = FanType("四杠", 88, "和牌中有四副杠子")
SEVEN_CONSECUTIVE_PAIRS = FanType("连七对", 88, "同花色七个连续递增的对子")
THIRTEEN_ORPHANS = FanType("十三幺", 88, "由三种数牌的1和9及东南西北中发白组成")
ALL_GREEN = FanType("绿一色", 88, "由23468条和发财组成的和牌")

# ===== 64番 =====
ALL_TERMINALS = FanType("清幺九", 64, "所有牌都是1或9")
LITTLE_FOUR_WINDS = FanType("小四喜", 64, "和牌中有三副风牌刻子及一对风牌作将")
LITTLE_THREE_DRAGONS = FanType("小三元", 64, "和牌中有两副箭牌刻子及一对箭牌作将")
ALL_HONORS = FanType("字一色", 64, "所有牌都是字牌")
FOUL_HAND = FanType("四暗刻", 64, "和牌中有四副暗刻")

# ===== 48番 =====
FOUR_CONCEALED_PUNGS = FanType("四暗刻", 48, "和牌中有四副暗刻（无杠）")

# ===== 32番 =====
PURE_TERMINALS = FanType("清幺九", 32, "由1和9的数牌组成的和牌")

# ===== 24番 =====
THREE_CONCEALED_PUNGS = FanType("三暗刻", 24, "和牌中有三副暗刻")
ALL_PUNGS = FanType("碰碰胡", 24, "和牌由四副刻子及一对将牌组成")
HALF_FLUSH = FanType("混一色", 24, "和牌由一种花色的数牌及字牌组成")
PURE_STRAIGHT = FanType("一色三步高", 24, "同花色三副依次递增一位的顺子")

# ===== 16番 =====
ALL_TYPES = FanType("五门齐", 16, "和牌中万条筒风箭五种牌都有")
MIXED_STRAIGHT = FanType("全带幺", 16, "和牌中每副牌组和将牌都含有1或9")

# ===== 12番 =====
LESSER_HONORS_AND_KNITTED = FanType("全不靠", 12, "由单张的三种花色数牌和字牌组成的特殊和牌")

# ===== 8番 =====
MIXED_TERMINALS = FanType("混幺九", 8, "由1和9的数牌及字牌组成")

# ===== 6番 =====
FULL_FLUSH = FanType("清一色", 6, "和牌由一种花色的数牌组成")
THREE_KONGS = FanType("三杠", 6, "和牌中有三副杠子")

# ===== 4番 =====
SEVEN_PAIRS = FanType("七对", 4, "七个对子组成的和牌")

# ===== 2番 =====
DRAGON_PUNG = FanType("箭刻", 2, "和牌中有箭牌的刻子")
PREVALENT_WIND = FanType("门风刻", 2, "和牌中有与门风相同的风牌刻子")
SEAT_WIND = FanType("圈风刻", 2, "和牌中有与圈风相同的风牌刻子")
CONCEALED_HAND = FanType("门前清", 2, "没有吃碰杠的和牌")
ALL_CHOWS = FanType("平和", 2, "四副顺子及一对数牌作将的和牌")
PURE_DOUBLE_CHOW = FanType("一般高", 2, "同花色两副相同的顺子")
MIXED_DOUBLE_CHOW = FanType("喜相逢", 2, "不同花色两副同数字的顺子")
SHORT_STRAIGHT = FanType("连六", 2, "同花色两副相连的顺子")
TWO_TERMINAL_SETS = FanType("老少副", 2, "同花色123和789两副顺子")
ALL_SIMPLES = FanType("断幺", 2, "所有牌都是中间张（无19和字牌）")

# ===== 1番 =====
PURE_SHIFTED_CHOWS = FanType("三色三步高", 1, "三种花色各一副依次递增一位的顺子")
PURE_SHIFTED_PUNGS = FanType("三色三同刻", 1, "三种花色各一副同数字的刻子")
NO_POINT_HAND = FanType("无番和", 1, "不符合任何番型的和牌")
MIXED_TRIPLE_CHOW = FanType("三色三同顺", 1, "三种花色各一副同数字的顺子")
MIXED_TRIPLE_PUNG = FanType("三色三同刻", 1, "三种花色各一副同数字的刻子")
QUICK_WIN = FanType("妙手回春", 1, "自摸牌墙最后一张牌和牌")
LAST_TILE = FanType("海底捞月", 1, "和打出的最后一张牌")
KONG_FLOWER = FanType("杠上开花", 1, "杠后补牌自摸和牌")
ROB_KONG = FanType("抢杠和", 1, "别人加杠时和那张牌")
REPLACEMENT_WIN = FanType("妙手回春", 1, "杠后补牌自摸和牌")

# 所有番型列表（从高到低）
ALL_FAN_TYPES = [
    # 88番
    BIG_FOUR_WINDS, BIG_THREE_DRAGONS, NINE_GATES, FOUR_KONGS,
    SEVEN_CONSECUTIVE_PAIRS, THIRTEEN_ORPHANS, ALL_GREEN,
    # 64番
    ALL_TERMINALS, LITTLE_FOUR_WINDS, LITTLE_THREE_DRAGONS,
    ALL_HONORS, FOUR_CONCEALED_PUNGS,
    # 48番
    # 32番
    PURE_TERMINALS,
    # 24番
    THREE_CONCEALED_PUNGS, ALL_PUNGS, HALF_FLUSH, PURE_STRAIGHT,
    # 16番
    ALL_TYPES, MIXED_STRAIGHT,
    # 12番
    LESSER_HONORS_AND_KNITTED,
    # 8番
    MIXED_TERMINALS,
    # 6番
    FULL_FLUSH, THREE_KONGS,
    # 4番
    SEVEN_PAIRS,
    # 2番
    DRAGON_PUNG, PREVALENT_WIND, SEAT_WIND, CONCEALED_HAND,
    ALL_CHOWS, PURE_DOUBLE_CHOW, MIXED_DOUBLE_CHOW,
    SHORT_STRAIGHT, TWO_TERMINAL_SETS, ALL_SIMPLES,
    # 1番
    PURE_SHIFTED_CHOWS, PURE_SHIFTED_PUNGS, NO_POINT_HAND,
    MIXED_TRIPLE_CHOW, MIXED_TRIPLE_PUNG,
    QUICK_WIN, LAST_TILE, KONG_FLOWER, ROB_KONG,
]

# 互斥规则：高番包含低番时，只计高番
EXCLUSIVE_RULES = [
    ("大四喜", "门风刻"), ("大四喜", "圈风刻"), ("大四喜", "碰碰胡"),
    ("大三元", "箭刻"),
    ("九莲宝灯", "清一色"), ("九莲宝灯", "门前清"),
    ("连七对", "七对"), ("连七对", "清一色"), ("连七对", "门前清"),
    ("十三幺", "五门齐"),
    ("清幺九", "碰碰胡"), ("清幺九", "断幺"),
    ("字一色", "碰碰胡"),
    ("小四喜", "门风刻"), ("小四喜", "圈风刻"),
    ("小三元", "箭刻"),
    ("混幺九", "碰碰胡"),
    ("清一色", "混一色"), ("清一色", "平和"),
    ("碰碰胡", "平和"),
    ("七对", "门前清"),
    ("断幺", "平和"),
    ("门前清", "平和"),
]
