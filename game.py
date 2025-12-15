"""
Core game logic for Ludo
Contains Piece, Player, and LudoGame classes
"""

import random
from config import *


class Piece:
    """Represents a single game piece"""
    
    def __init__(self, player_id, piece_id):
        self.player_id = player_id
        self.piece_id = piece_id
        self.position = -1  # -1 means piece is in home (not on board)
        self.is_safe = False
        self.is_finished = False
        
    def reset(self):
        """Reset piece to initial state"""
        self.position = -1
        self.is_safe = False
        self.is_finished = False
        
    def can_move(self, dice_value):
        """Check if piece can move with given dice value"""
        if self.is_finished:
            return False
            
        # Piece in home needs 6 to enter
        if self.position == -1:
            return dice_value == 6
            
        # Check if move would exceed winning position
        new_position = self.position + dice_value
        if new_position > WIN_POSITION:
            return False
            
        return True
        
    def move(self, dice_value):
        """Move the piece by dice value"""
        if not self.can_move(dice_value):
            return False
            
        if self.position == -1:
            # Enter the board
            self.position = 0
        else:
            self.position += dice_value
            
        # Check if reached winning position
        if self.position == WIN_POSITION:
            self.is_finished = True
            
        return True


class Player:
    """Represents a player in the game"""
    
    def __init__(self, player_id, name, is_ai=False):
        self.player_id = player_id
        self.name = name
        self.is_ai = is_ai
        self.pieces = [Piece(player_id, i) for i in range(4)]
        self.color = PLAYER_COLORS[player_id]
        
    def reset(self):
        """Reset all pieces"""
        for piece in self.pieces:
            piece.reset()
            
    def get_movable_pieces(self, dice_value):
        """Get all pieces that can move with given dice value"""
        return [piece for piece in self.pieces if piece.can_move(dice_value)]
        
    def has_won(self):
        """Check if player has won (all pieces finished)"""
        return all(piece.is_finished for piece in self.pieces)
        
    def pieces_on_board(self):
        """Count pieces on the board"""
        return sum(1 for piece in self.pieces if piece.position >= 0 and not piece.is_finished)
        
    def pieces_in_home(self):
        """Count pieces still in home"""
        return sum(1 for piece in self.pieces if piece.position == -1)


class LudoGame:
    """Main game logic controller"""
    
    def __init__(self, num_players=4, ai_players=None):
        """
        Initialize game
        Args:
            num_players: Number of players (2-4)
            ai_players: List of player indices that should be AI (None = all human)
        """
        self.num_players = num_players
        self.players = []
        
        # Initialize players
        for i in range(num_players):
            is_ai = ai_players and i in ai_players
            player_name = f"AI {PLAYER_NAMES[i]}" if is_ai else PLAYER_NAMES[i]
            self.players.append(Player(i, player_name, is_ai))
            
        self.current_player = 0
        self.dice_value = 0
        self.game_over = False
        self.winner = None
        self.selected_piece = None
        self.extra_turn = False
        
        # Board positions
        self.board_positions = get_board_positions()
        
    def roll_dice(self):
        """Roll the dice"""
        self.dice_value = random.randint(1, 6)
        return self.dice_value
        
    def get_current_player(self):
        """Get current player object"""
        return self.players[self.current_player]
        
    def get_global_position(self, player_id, piece_position):
        """
        Convert player-relative position to global board position
        Args:
            player_id: Player ID (0-3)
            piece_position: Position relative to player's start
        Returns:
            Global position or None if in home column
        """
        if piece_position < 0:
            return None
            
        # Check if in home column (last 6 squares)
        if piece_position >= 52:
            return None  # Handle separately
            
        # Calculate global position on main path
        entry_pos = ENTRY_POSITIONS[player_id]
        global_pos = (entry_pos + piece_position) % 52
        
        return global_pos
        
    def get_board_coordinates(self, player_id, piece_position):
        """
        Get board grid coordinates for a piece
        Returns: (x, y) tuple or None
        """
        if piece_position < 0:
            # Piece in home area
            return HOME_POSITIONS[player_id][0]  # Default home position
            
        if piece_position >= 52:
            # Piece in home column
            home_offset = piece_position - 52
            home_paths = {
                0: self.board_positions['red_home'],
                1: self.board_positions['green_home'],
                2: self.board_positions['yellow_home'],
                3: self.board_positions['blue_home']
            }
            return home_paths[player_id][home_offset]
            
        # Piece on main path
        global_pos = self.get_global_position(player_id, piece_position)
        if global_pos is not None:
            return self.board_positions['main_path'][global_pos]
            
        return None
        
    def check_capture(self, player_id, new_position):
        """
        Check if moving to new_position captures opponent pieces
        Returns: List of captured pieces
        """
        captured = []
        
        # Can't capture in home column
        if new_position >= 52:
            return captured
            
        # Check if position is safe
        global_pos = self.get_global_position(player_id, new_position)
        if global_pos in SAFE_POSITIONS:
            return captured
            
        # Check all opponent pieces
        for player in self.players:
            if player.player_id == player_id:
                continue
                
            for piece in player.pieces:
                if piece.position == -1 or piece.is_finished:
                    continue
                    
                # Check if opponent piece is at same global position
                opponent_global = self.get_global_position(player.player_id, piece.position)
                if opponent_global == global_pos and piece.position < 52:
                    captured.append(piece)
                    
        return captured
        
    def move_piece(self, piece_id):
        """
        Move a piece for current player
        Returns: True if move was successful
        """
        player = self.get_current_player()
        piece = player.pieces[piece_id]
        
        if not piece.can_move(self.dice_value):
            return False
            
        # Store old position
        old_position = piece.position
        
        # Move the piece
        if not piece.move(self.dice_value):
            return False
            
        # Check for captures
        if piece.position < 52:  # Only on main path
            captured = self.check_capture(player.player_id, piece.position)
            for captured_piece in captured:
                captured_piece.reset()
                
        # Determine if player gets extra turn
        self.extra_turn = (self.dice_value == 6 or len(captured) > 0)
        
        return True
        
    def has_valid_moves(self):
        """Check if current player has any valid moves"""
        player = self.get_current_player()
        movable = player.get_movable_pieces(self.dice_value)
        return len(movable) > 0
        
    def next_turn(self):
        """Move to next player's turn"""
        if not self.extra_turn:
            self.current_player = (self.current_player + 1) % self.num_players
            
        self.extra_turn = False
        self.dice_value = 0
        self.selected_piece = None
        
        # Check for winner
        if self.get_current_player().has_won():
            self.game_over = True
            self.winner = self.current_player
            
    def reset_game(self):
        """Reset the entire game"""
        for player in self.players:
            player.reset()
        self.current_player = 0
        self.dice_value = 0
        self.game_over = False
        self.winner = None
        self.selected_piece = None
        self.extra_turn = False
        
    def get_game_state(self):
        """
        Get current game state for AI analysis
        Returns: Dictionary with game state information
        """
        state = {
            'current_player': self.current_player,
            'dice_value': self.dice_value,
            'players': []
        }
        
        for player in self.players:
            player_state = {
                'id': player.player_id,
                'pieces': [
                    {
                        'id': piece.piece_id,
                        'position': piece.position,
                        'is_finished': piece.is_finished
                    }
                    for piece in player.pieces
                ]
            }
            state['players'].append(player_state)
            
        return state
