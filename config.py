"""
Configuration file for Ludo Game
Contains all constants, colors, and board positions
"""

# Window settings
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 900
FPS = 60

# Colors (RGB)
COLOR_RED = (220, 20, 60)
COLOR_GREEN = (34, 139, 34)
COLOR_YELLOW = (255, 215, 0)
COLOR_BLUE = (30, 144, 255)
COLOR_WHITE = (255, 255, 255)
COLOR_BLACK = (0, 0, 0)
COLOR_GRAY = (128, 128, 128)
COLOR_LIGHT_GRAY = (200, 200, 200)
COLOR_BOARD = (245, 222, 179)

# Game settings
BOARD_SIZE = 600
BOARD_OFFSET_X = 100
BOARD_OFFSET_Y = 100
CELL_SIZE = 40

# Player colors mapping
PLAYER_COLORS = {
    0: COLOR_RED,
    1: COLOR_GREEN,
    2: COLOR_YELLOW,
    3: COLOR_BLUE
}

PLAYER_NAMES = {
    0: "Red",
    1: "Green",
    2: "Yellow",
    3: "Blue"
}

# Ludo board path positions (clockwise from each player's start)
# Each player has a unique path that eventually leads to their home column

def get_board_positions():
    """
    Returns the positions for all cells on the Ludo board.
    Format: (x, y) in grid coordinates (0-14, 0-14)
    """
    positions = []
    
    # RED player path (starts at position 0)
    # Starting square (1, 6)
    red_start = [
        (1, 6), (2, 6), (3, 6), (4, 6), (5, 6),  # 0-4: Left side going right
        (6, 5), (6, 4), (6, 3), (6, 2), (6, 1), (6, 0),  # 5-10: Going up
        (7, 0), (8, 0),  # 11-12: Top edge
        (8, 1), (8, 2), (8, 3), (8, 4), (8, 5),  # 13-17: Going down
        (9, 6), (10, 6), (11, 6), (12, 6), (13, 6),  # 18-22: Right side
        (14, 6), (14, 7), (14, 8),  # 23-25: Right corner
        (13, 8), (12, 8), (11, 8), (10, 8), (9, 8),  # 26-30: Coming back left
        (8, 9), (8, 10), (8, 11), (8, 12), (8, 13), (8, 14),  # 31-36: Going down
        (7, 14), (6, 14),  # 37-38: Bottom edge
        (6, 13), (6, 12), (6, 11), (6, 10), (6, 9),  # 39-43: Going up
        (5, 8), (4, 8), (3, 8), (2, 8), (1, 8),  # 44-48: Left side
        (0, 8), (0, 7), (0, 6),  # 49-51: Back to start corner
    ]
    
    # HOME paths (final 6 squares leading to center)
    red_home = [(1, 7), (2, 7), (3, 7), (4, 7), (5, 7), (6, 7)]  # 52-57
    green_home = [(7, 1), (7, 2), (7, 3), (7, 4), (7, 5), (7, 6)]  # For Green
    yellow_home = [(13, 7), (12, 7), (11, 7), (10, 7), (9, 7), (8, 7)]  # For Yellow
    blue_home = [(7, 13), (7, 12), (7, 11), (7, 10), (7, 9), (7, 8)]  # For Blue
    
    return {
        'main_path': red_start,
        'red_home': red_home,
        'green_home': green_home,
        'yellow_home': yellow_home,
        'blue_home': blue_home
    }

# Starting positions for each player (where pieces wait before entering)
HOME_POSITIONS = {
    0: [(2, 2), (2, 4), (4, 2), (4, 4)],  # Red
    1: [(2, 10), (2, 12), (4, 10), (4, 12)],  # Green
    2: [(10, 10), (10, 12), (12, 10), (12, 12)],  # Yellow
    3: [(10, 2), (10, 4), (12, 2), (12, 4)]  # Blue
}

# Entry positions (where pieces enter the main path)
ENTRY_POSITIONS = {
    0: 0,   # Red enters at position 0
    1: 13,  # Green enters at position 13
    2: 26,  # Yellow enters at position 26
    3: 39   # Blue enters at position 39
}

# Safe positions (where pieces cannot be captured)
SAFE_POSITIONS = [0, 8, 13, 21, 26, 34, 39, 47]

# Winning positions
WIN_POSITION = 57  # All pieces must reach this position to win
