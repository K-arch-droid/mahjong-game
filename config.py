"""全局配置"""

# 牌面尺寸
TILE_WIDTH = 40
TILE_HEIGHT = 56
TILE_GAP = 4

# 窗口尺寸
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800

# 颜色
COLOR_BG = (34, 100, 34)          # 牌桌绿
COLOR_TILE_FACE = (255, 255, 230)  # 牌面米白
COLOR_TILE_BACK = (70, 100, 160)   # 牌背蓝
COLOR_TILE_EDGE = (100, 80, 60)    # 牌边框
COLOR_TEXT = (30, 30, 30)          # 文字黑
COLOR_HIGHLIGHT = (255, 215, 0)    # 选中高亮金
COLOR_RED = (200, 30, 30)          # 红中/红字
COLOR_GREEN = (30, 150, 30)        # 发财绿
COLOR_BUTTON = (60, 60, 60)        # 按钮底色
COLOR_BUTTON_TEXT = (255, 255, 255)
COLOR_DISCARD = (200, 200, 180)    # 河牌
COLOR_DISCARD_HIGHLIGHT = (255, 100, 100)  # 最近打出的牌高亮

# 花色牌面底色
COLOR_TILE_WAN  = (255, 240, 230)  # 万：暖桃色
COLOR_TILE_TIAO = (230, 255, 230)  # 条：浅绿色
COLOR_TILE_TONG = (230, 240, 255)  # 筒：浅蓝色
COLOR_TILE_FENG = (255, 255, 230)  # 风：米白色
COLOR_TILE_JIAN = (255, 235, 255)  # 箭：浅紫色

# 游戏结束弹窗
COLOR_OVERLAY_WINDOW = (50, 50, 70)    # 弹窗面板
COLOR_OVERLAY_TITLE = (255, 215, 0)    # 金色标题
COLOR_OVERLAY_TEXT = (230, 230, 230)   # 浅灰文字
COLOR_OVERLAY_BUTTON = (80, 80, 120)   # 按钮底色

# 倒计时
TURN_TIME_LIMIT = 30                   # 每手限时30秒
COLOR_TIMER_NORMAL = (255, 255, 255)   # 白色（>10秒）
COLOR_TIMER_WARNING = (255, 200, 0)    # 黄色（5-10秒）
COLOR_TIMER_CRITICAL = (255, 50, 50)   # 红色（<5秒）

# 信息面板
COLOR_INFO_BG = (20, 60, 20)           # 信息面板背景

# 字体
FONT_NAME = "simhei"
FONT_SIZE_TILE = 20
FONT_SIZE_SMALL = 14
FONT_SIZE_NORMAL = 18
FONT_SIZE_LARGE = 28

# 游戏设置
NUM_PLAYERS = 4
TILES_PER_WALL = 136
DEAD_WALL_SIZE = 14   # 海底牌数
HAND_SIZE = 13

# 花色定义
SUIT_WAN = 0   # 万
SUIT_TIAO = 1  # 条
SUIT_TONG = 2  # 筒
SUIT_FENG = 3  # 风
SUIT_JIAN = 4  # 箭

SUIT_NAMES = {0: "万", 1: "条", 2: "筒", 3: "风", 4: "箭"}
RANK_NAMES = {
    3: {0: "东", 1: "南", 2: "西", 3: "北"},
    4: {0: "中", 1: "发", 2: "白"},
}

# 游戏状态
STATE_WAITING = "waiting"
STATE_DEALING = "dealing"
STATE_DRAW = "draw"
STATE_DISCARD = "discard"
STATE_WAIT_ACTION = "wait_action"
STATE_ROUND_END = "round_end"
