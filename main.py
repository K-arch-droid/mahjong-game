"""国标麻将游戏 - 入口"""

import sys
import os

# 确保项目根目录在Python路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.game_screen import GameScreen


def main():
    game = GameScreen()
    game.run()


if __name__ == "__main__":
    main()
