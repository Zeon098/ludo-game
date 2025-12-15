"""
Main entry point for Ludo Game
Handles game mode selection and initialization
"""

import pygame
from game import LudoGame
from gui import LudoGUI
from config import *


class GameMenu:
    """Menu system for game mode selection"""
    
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Ludo Game - Main Menu")
        self.font = pygame.font.Font(None, 48)
        self.small_font = pygame.font.Font(None, 32)
        self.tiny_font = pygame.font.Font(None, 24)
        
    def draw_text(self, text, font, color, y, center=True):
        """Draw text on screen"""
        text_surface = font.render(text, True, color)
        if center:
            text_rect = text_surface.get_rect(center=(WINDOW_WIDTH // 2, y))
        else:
            text_rect = text_surface.get_rect(topleft=(50, y))
        self.screen.blit(text_surface, text_rect)
        
    def draw_button(self, text, y, color, width=500):
        """Draw a menu button and return its rect"""
        x = (WINDOW_WIDTH - width) // 2
        rect = pygame.Rect(x, y, width, 60)
        
        pygame.draw.rect(self.screen, color, rect)
        pygame.draw.rect(self.screen, COLOR_BLACK, rect, 3)
        
        text_surface = self.small_font.render(text, True, COLOR_WHITE)
        text_rect = text_surface.get_rect(center=rect.center)
        self.screen.blit(text_surface, text_rect)
        
        return rect
        
    def show_main_menu(self):
        """Display main menu and get user choice"""
        running = True
        
        while running:
            self.screen.fill(COLOR_WHITE)
            
            # Title
            self.draw_text("LUDO GAME", self.font, COLOR_BLACK, 80)
            self.draw_text("AI Semester Project", self.small_font, COLOR_GRAY, 130)
            
            # Menu options
            btn_human = self.draw_button("1. Play Against AI", 250, COLOR_BLUE)
            btn_ai_demo = self.draw_button("2. Watch AI vs AI", 330, COLOR_GREEN)
            btn_multiplayer = self.draw_button("3. Multiplayer (All Human)", 410, COLOR_YELLOW)
            btn_custom = self.draw_button("4. Custom Game Setup", 490, COLOR_RED)
            btn_exit = self.draw_button("5. Exit", 570, COLOR_GRAY)
            
            # Instructions
            self.draw_text("Click a button or press the number key", 
                          self.tiny_font, COLOR_GRAY, 700)
            
            pygame.display.flip()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                    
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    pos = event.pos
                    if btn_human.collidepoint(pos):
                        return self.setup_human_vs_ai()
                    elif btn_ai_demo.collidepoint(pos):
                        return self.setup_ai_demo()
                    elif btn_multiplayer.collidepoint(pos):
                        return self.setup_multiplayer()
                    elif btn_custom.collidepoint(pos):
                        return self.setup_custom()
                    elif btn_exit.collidepoint(pos):
                        return None
                        
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        return self.setup_human_vs_ai()
                    elif event.key == pygame.K_2:
                        return self.setup_ai_demo()
                    elif event.key == pygame.K_3:
                        return self.setup_multiplayer()
                    elif event.key == pygame.K_4:
                        return self.setup_custom()
                    elif event.key == pygame.K_5 or event.key == pygame.K_ESCAPE:
                        return None
                        
        return None
        
    def setup_human_vs_ai(self):
        """Setup game: Human vs 3 AI opponents"""
        game = LudoGame(num_players=4, ai_players=[1, 2, 3])
        ai_types = {
            1: "greedy",      # Green - Greedy AI
            2: "defensive",   # Yellow - Defensive AI
            3: "minimax"      # Blue - Minimax AI
        }
        return game, ai_types
        
    def setup_ai_demo(self):
        """Setup demo: All AI players"""
        running = True
        
        while running:
            self.screen.fill(COLOR_WHITE)
            
            self.draw_text("AI vs AI Demo", self.font, COLOR_BLACK, 80)
            self.draw_text("Select AI types for each player:", self.small_font, COLOR_GRAY, 150)
            
            # AI type selection
            btn_all_random = self.draw_button("All Random AI", 220, COLOR_BLUE, 400)
            btn_all_greedy = self.draw_button("All Greedy AI", 300, COLOR_GREEN, 400)
            btn_mixed = self.draw_button("Mixed (All 4 types)", 380, COLOR_YELLOW, 400)
            btn_back = self.draw_button("Back", 500, COLOR_GRAY, 300)
            
            pygame.display.flip()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    pos = event.pos
                    if btn_all_random.collidepoint(pos):
                        game = LudoGame(num_players=4, ai_players=[0, 1, 2, 3])
                        ai_types = {0: "random", 1: "random", 2: "random", 3: "random"}
                        return game, ai_types
                    elif btn_all_greedy.collidepoint(pos):
                        game = LudoGame(num_players=4, ai_players=[0, 1, 2, 3])
                        ai_types = {0: "greedy", 1: "greedy", 2: "greedy", 3: "greedy"}
                        return game, ai_types
                    elif btn_mixed.collidepoint(pos):
                        game = LudoGame(num_players=4, ai_players=[0, 1, 2, 3])
                        ai_types = {
                            0: "random",     # Red
                            1: "greedy",     # Green
                            2: "defensive",  # Yellow
                            3: "minimax"     # Blue
                        }
                        return game, ai_types
                    elif btn_back.collidepoint(pos):
                        return self.show_main_menu()
                        
        return None
        
    def setup_multiplayer(self):
        """Setup game: All human players"""
        game = LudoGame(num_players=4, ai_players=[])
        return game, {}
        
    def setup_custom(self):
        """Setup custom game configuration"""
        running = True
        selected_ai = {0: None, 1: None, 2: None, 3: None}
        ai_options = ["Human", "Random", "Greedy", "Defensive", "Minimax"]
        
        while running:
            self.screen.fill(COLOR_WHITE)
            
            self.draw_text("Custom Game Setup", self.font, COLOR_BLACK, 50)
            self.draw_text("Click to cycle AI type for each player:", 
                          self.tiny_font, COLOR_GRAY, 100)
            
            # Player selection boxes
            y_start = 180
            player_rects = []
            
            for i in range(4):
                x = 150 if i % 2 == 0 else 450
                y = y_start + (i // 2) * 150
                
                color = PLAYER_COLORS[i]
                rect = pygame.Rect(x, y, 250, 100)
                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, COLOR_BLACK, rect, 3)
                
                # Player name
                name = PLAYER_NAMES[i]
                text = self.small_font.render(name, True, COLOR_WHITE)
                text_rect = text.get_rect(center=(x + 125, y + 30))
                self.screen.blit(text, text_rect)
                
                # AI type
                ai_idx = selected_ai[i] if selected_ai[i] is not None else 0
                ai_text = ai_options[ai_idx]
                text = self.tiny_font.render(ai_text, True, COLOR_WHITE)
                text_rect = text.get_rect(center=(x + 125, y + 65))
                self.screen.blit(text, text_rect)
                
                player_rects.append((rect, i))
                
            # Start and back buttons
            btn_start = self.draw_button("Start Game", 550, COLOR_GREEN, 300)
            btn_back = self.draw_button("Back", 640, COLOR_GRAY, 300)
            
            pygame.display.flip()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    pos = event.pos
                    
                    # Check player boxes
                    for rect, player_id in player_rects:
                        if rect.collidepoint(pos):
                            current = selected_ai[player_id] if selected_ai[player_id] is not None else 0
                            selected_ai[player_id] = (current + 1) % len(ai_options)
                            
                    # Check buttons
                    if btn_start.collidepoint(pos):
                        # Create game based on selections
                        ai_players = [i for i in range(4) if selected_ai[i] != 0]
                        game = LudoGame(num_players=4, ai_players=ai_players)
                        
                        ai_type_map = {
                            1: "random",
                            2: "greedy",
                            3: "defensive",
                            4: "minimax"
                        }
                        
                        ai_types = {}
                        for i in range(4):
                            if selected_ai[i] and selected_ai[i] > 0:
                                ai_types[i] = ai_type_map[selected_ai[i]]
                                
                        return game, ai_types
                        
                    elif btn_back.collidepoint(pos):
                        return self.show_main_menu()
                        
        return None


def main():
    """Main function"""
    print("=" * 60)
    print("LUDO GAME - AI SEMESTER PROJECT")
    print("=" * 60)
    print("\nFeatures:")
    print("  • 4 Different AI Algorithms:")
    print("    - Random AI: Random move selection")
    print("    - Greedy AI: Best-first strategy")
    print("    - Defensive AI: Threat-aware with safety priority")
    print("    - Minimax AI: Game tree search with alpha-beta pruning")
    print("\n  • Multiple Game Modes")
    print("  • Clean GUI with Pygame")
    print("  • Full Ludo rules implementation")
    print("=" * 60)
    
    menu = GameMenu()
    result = menu.show_main_menu()
    
    if result:
        game, ai_types = result
        gui = LudoGUI(game, ai_types)
        gui.run()
    
    pygame.quit()


if __name__ == "__main__":
    main()
