"""
GUI for Ludo Game using Pygame
Handles rendering, animations, and user interactions
"""

import pygame
import sys
from game import LudoGame
from ai_player import create_ai_player
from config import *


class LudoGUI:
    """Main GUI class for Ludo game"""
    
    def __init__(self, game, ai_types=None):
        """
        Initialize GUI
        Args:
            game: LudoGame instance
            ai_types: Dictionary mapping player_id to AI type (e.g., {1: "greedy", 2: "defensive"})
        """
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Ludo Game - AI Project")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
        self.game = game
        self.ai_controllers = {}
        
        # Setup AI controllers
        if ai_types:
            for player_id, ai_type in ai_types.items():
                self.ai_controllers[player_id] = create_ai_player(ai_type)
                
        self.dice_rolled = False
        self.message = "Click 'Roll Dice' to start!"
        self.animation_queue = []
        
    def draw_board(self):
        """Draw the Ludo board"""
        self.screen.fill(COLOR_WHITE)
        
        # Draw board background
        board_rect = pygame.Rect(BOARD_OFFSET_X, BOARD_OFFSET_Y, BOARD_SIZE, BOARD_SIZE)
        pygame.draw.rect(self.screen, COLOR_BOARD, board_rect)
        pygame.draw.rect(self.screen, COLOR_BLACK, board_rect, 3)
        
        # Draw grid
        for i in range(15):
            for j in range(15):
                x = BOARD_OFFSET_X + i * CELL_SIZE
                y = BOARD_OFFSET_Y + j * CELL_SIZE
                rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(self.screen, COLOR_BLACK, rect, 1)
                
        # Draw home areas (colored corners)
        self._draw_home_areas()
        
        # Draw safe positions with stars
        self._draw_safe_positions()
        
        # Draw center (winning area)
        center_x = BOARD_OFFSET_X + 7 * CELL_SIZE
        center_y = BOARD_OFFSET_Y + 7 * CELL_SIZE
        pygame.draw.rect(self.screen, COLOR_LIGHT_GRAY, 
                        (center_x, center_y, CELL_SIZE, CELL_SIZE))
        
    def _draw_home_areas(self):
        """Draw colored home areas for each player"""
        home_areas = [
            (0, 0, 6, 6, COLOR_RED),      # Red (top-left)
            (0, 9, 6, 6, COLOR_GREEN),    # Green (bottom-left)
            (9, 9, 6, 6, COLOR_YELLOW),   # Yellow (bottom-right)
            (9, 0, 6, 6, COLOR_BLUE)      # Blue (top-right)
        ]
        
        for grid_x, grid_y, width, height, color in home_areas:
            x = BOARD_OFFSET_X + grid_x * CELL_SIZE
            y = BOARD_OFFSET_Y + grid_y * CELL_SIZE
            w = width * CELL_SIZE
            h = height * CELL_SIZE
            
            # Draw semi-transparent overlay
            s = pygame.Surface((w, h))
            s.set_alpha(100)
            s.fill(color)
            self.screen.blit(s, (x, y))
            pygame.draw.rect(self.screen, color, (x, y, w, h), 3)
            
    def _draw_safe_positions(self):
        """Draw stars on safe positions"""
        main_path = self.game.board_positions['main_path']
        
        for safe_idx in SAFE_POSITIONS:
            if safe_idx < len(main_path):
                grid_x, grid_y = main_path[safe_idx]
                x = BOARD_OFFSET_X + grid_x * CELL_SIZE + CELL_SIZE // 2
                y = BOARD_OFFSET_Y + grid_y * CELL_SIZE + CELL_SIZE // 2
                
                # Draw star
                pygame.draw.circle(self.screen, COLOR_YELLOW, (x, y), 8)
                pygame.draw.circle(self.screen, COLOR_BLACK, (x, y), 8, 2)
                
    def draw_pieces(self):
        """Draw all game pieces"""
        for player in self.game.players:
            for piece in player.pieces:
                self._draw_piece(player, piece)
                
    def _draw_piece(self, player, piece):
        """Draw a single piece"""
        if piece.is_finished:
            # Draw in center
            x = BOARD_OFFSET_X + 7 * CELL_SIZE + CELL_SIZE // 2
            y = BOARD_OFFSET_Y + 7 * CELL_SIZE + CELL_SIZE // 2
            # Offset finished pieces slightly
            offset = piece.piece_id * 8 - 12
            x += offset
        elif piece.position == -1:
            # Draw in home position
            home_pos = HOME_POSITIONS[player.player_id][piece.piece_id]
            grid_x, grid_y = home_pos
            x = BOARD_OFFSET_X + grid_x * CELL_SIZE + CELL_SIZE // 2
            y = BOARD_OFFSET_Y + grid_y * CELL_SIZE + CELL_SIZE // 2
        else:
            # Draw on board
            coords = self.game.get_board_coordinates(player.player_id, piece.position)
            if coords:
                grid_x, grid_y = coords
                x = BOARD_OFFSET_X + grid_x * CELL_SIZE + CELL_SIZE // 2
                y = BOARD_OFFSET_Y + grid_y * CELL_SIZE + CELL_SIZE // 2
            else:
                return
                
        # Draw piece
        color = player.color
        pygame.draw.circle(self.screen, color, (x, y), 15)
        pygame.draw.circle(self.screen, COLOR_BLACK, (x, y), 15, 2)
        
        # Draw piece number
        text = self.small_font.render(str(piece.piece_id + 1), True, COLOR_WHITE)
        text_rect = text.get_rect(center=(x, y))
        self.screen.blit(text, text_rect)
        
    def draw_ui(self):
        """Draw UI elements (dice, buttons, info)"""
        # Current player info
        player = self.game.get_current_player()
        info_text = f"Current: {player.name}"
        text = self.font.render(info_text, True, player.color)
        self.screen.blit(text, (20, 20))
        
        # Dice
        if self.game.dice_value > 0:
            self._draw_dice(700, 20, self.game.dice_value)
            
        # Roll dice button
        if not self.dice_rolled and not self.game.game_over:
            self._draw_button(300, 750, 200, 50, "Roll Dice", COLOR_BLUE)
            
        # Message
        msg_text = self.small_font.render(self.message, True, COLOR_BLACK)
        self.screen.blit(msg_text, (20, 820))
        
        # Game over
        if self.game.game_over:
            winner = self.game.players[self.game.winner]
            text = self.font.render(f"{winner.name} WINS!", True, winner.color)
            text_rect = text.get_rect(center=(WINDOW_WIDTH // 2, 750))
            self.screen.blit(text, text_rect)
            
            self._draw_button(250, 800, 300, 50, "New Game", COLOR_GREEN)
            
        # AI indicator
        if player.is_ai and not self.game.game_over:
            ai_type = ""
            if player.player_id in self.ai_controllers:
                ai_type = f" ({self.ai_controllers[player.player_id].name})"
            ai_text = self.small_font.render(f"AI is thinking...{ai_type}", True, COLOR_RED)
            self.screen.blit(ai_text, (20, 60))
            
    def _draw_dice(self, x, y, value):
        """Draw dice with given value"""
        dice_size = 60
        pygame.draw.rect(self.screen, COLOR_WHITE, (x, y, dice_size, dice_size))
        pygame.draw.rect(self.screen, COLOR_BLACK, (x, y, dice_size, dice_size), 3)
        
        # Draw dots based on value
        dot_positions = {
            1: [(30, 30)],
            2: [(15, 15), (45, 45)],
            3: [(15, 15), (30, 30), (45, 45)],
            4: [(15, 15), (45, 15), (15, 45), (45, 45)],
            5: [(15, 15), (45, 15), (30, 30), (15, 45), (45, 45)],
            6: [(15, 15), (45, 15), (15, 30), (45, 30), (15, 45), (45, 45)]
        }
        
        for dx, dy in dot_positions.get(value, []):
            pygame.draw.circle(self.screen, COLOR_BLACK, (x + dx, y + dy), 5)
            
    def _draw_button(self, x, y, width, height, text, color):
        """Draw a button"""
        pygame.draw.rect(self.screen, color, (x, y, width, height))
        pygame.draw.rect(self.screen, COLOR_BLACK, (x, y, width, height), 2)
        
        text_surf = self.font.render(text, True, COLOR_WHITE)
        text_rect = text_surf.get_rect(center=(x + width // 2, y + height // 2))
        self.screen.blit(text_surf, text_rect)
        
    def handle_click(self, pos):
        """Handle mouse click events"""
        if self.game.game_over:
            # Check new game button
            if 250 <= pos[0] <= 550 and 800 <= pos[1] <= 850:
                self.game.reset_game()
                self.dice_rolled = False
                self.message = "Click 'Roll Dice' to start!"
            return
            
        player = self.game.get_current_player()
        
        # Don't allow human interaction if it's AI's turn
        if player.is_ai:
            return
            
        # Roll dice button
        if not self.dice_rolled:
            if 300 <= pos[0] <= 500 and 750 <= pos[1] <= 800:
                self.roll_dice()
                return
                
        # Select piece to move
        if self.dice_rolled:
            piece_id = self.get_clicked_piece(pos)
            if piece_id is not None:
                self.move_piece(piece_id)
                
    def get_clicked_piece(self, pos):
        """Get piece ID that was clicked"""
        player = self.game.get_current_player()
        
        for piece in player.pieces:
            # Get piece position
            if piece.is_finished:
                x = BOARD_OFFSET_X + 7 * CELL_SIZE + CELL_SIZE // 2
                y = BOARD_OFFSET_Y + 7 * CELL_SIZE + CELL_SIZE // 2
                offset = piece.piece_id * 8 - 12
                x += offset
            elif piece.position == -1:
                home_pos = HOME_POSITIONS[player.player_id][piece.piece_id]
                grid_x, grid_y = home_pos
                x = BOARD_OFFSET_X + grid_x * CELL_SIZE + CELL_SIZE // 2
                y = BOARD_OFFSET_Y + grid_y * CELL_SIZE + CELL_SIZE // 2
            else:
                coords = self.game.get_board_coordinates(player.player_id, piece.position)
                if coords:
                    grid_x, grid_y = coords
                    x = BOARD_OFFSET_X + grid_x * CELL_SIZE + CELL_SIZE // 2
                    y = BOARD_OFFSET_Y + grid_y * CELL_SIZE + CELL_SIZE // 2
                else:
                    continue
                    
            # Check if click is within piece circle
            distance = ((pos[0] - x) ** 2 + (pos[1] - y) ** 2) ** 0.5
            if distance <= 15:
                return piece.piece_id
                
        return None
        
    def roll_dice(self):
        """Roll the dice"""
        self.game.roll_dice()
        self.dice_rolled = True
        self.message = f"Rolled {self.game.dice_value}!"
        
        # Check if player has valid moves
        if not self.game.has_valid_moves():
            self.message = "No valid moves. Next player's turn."
            pygame.time.set_timer(pygame.USEREVENT + 1, 1500)  # Auto next turn
            
    def move_piece(self, piece_id):
        """Move a piece"""
        if self.game.move_piece(piece_id):
            self.message = f"Moved piece {piece_id + 1}"
            self.dice_rolled = False
            
            # Check if game continues or next turn
            if not self.game.extra_turn:
                pygame.time.set_timer(pygame.USEREVENT + 2, 1000)
            else:
                self.message += " - Roll again!"
        else:
            self.message = "Invalid move. Choose another piece."
            
    def ai_turn(self):
        """Execute AI turn"""
        player = self.game.get_current_player()
        
        if not player.is_ai:
            return
            
        # Roll dice
        if not self.dice_rolled:
            pygame.time.wait(500)  # Delay for realism
            self.roll_dice()
            pygame.display.flip()
            pygame.time.wait(500)
            
        # Choose piece
        if self.dice_rolled and self.game.has_valid_moves():
            pygame.time.wait(800)  # AI "thinking" time
            
            ai_controller = self.ai_controllers.get(player.player_id)
            if ai_controller:
                game_state = self.game.get_game_state()
                piece_id = ai_controller.choose_piece(player, self.game.dice_value, game_state)
                
                if piece_id is not None:
                    self.move_piece(piece_id)
                    
    def run(self):
        """Main game loop"""
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos)
                elif event.type == pygame.USEREVENT + 1:
                    # Auto next turn (no valid moves)
                    self.game.next_turn()
                    self.dice_rolled = False
                    pygame.time.set_timer(pygame.USEREVENT + 1, 0)
                elif event.type == pygame.USEREVENT + 2:
                    # Next turn after move
                    self.game.next_turn()
                    pygame.time.set_timer(pygame.USEREVENT + 2, 0)
                    
            # Handle AI turns
            player = self.game.get_current_player()
            if player.is_ai and not self.game.game_over:
                self.ai_turn()
                
            # Draw everything
            self.draw_board()
            self.draw_pieces()
            self.draw_ui()
            
            pygame.display.flip()
            self.clock.tick(FPS)
            
        pygame.quit()
        sys.exit()
