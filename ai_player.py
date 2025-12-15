"""
AI Player implementations using different algorithms
Includes: RandomAI, GreedyAI, DefensiveAI, and MinimaxAI
"""

import random
from game import Player
from config import SAFE_POSITIONS, WIN_POSITION


class AIPlayer:
    """Base class for AI players"""
    
    def __init__(self, name="AI"):
        self.name = name
        
    def choose_piece(self, player, dice_value, game_state):
        """
        Choose which piece to move
        Args:
            player: Player object
            dice_value: Current dice value
            game_state: Current game state dictionary
        Returns:
            piece_id to move
        """
        raise NotImplementedError("Subclass must implement choose_piece method")


class RandomAI(AIPlayer):
    """
    Algorithm: Random Selection
    Description: Randomly selects from available movable pieces
    Complexity: O(1)
    """
    
    def __init__(self):
        super().__init__("Random AI")
        
    def choose_piece(self, player, dice_value, game_state):
        """Randomly choose a movable piece"""
        movable = player.get_movable_pieces(dice_value)
        if not movable:
            return None
        return random.choice(movable).piece_id


class GreedyAI(AIPlayer):
    """
    Algorithm: Greedy Best-First
    Description: Always tries to advance the piece that's furthest ahead
    Prioritizes: Getting pieces to finish > Moving furthest piece > Entering new pieces
    Complexity: O(n) where n is number of pieces
    """
    
    def __init__(self):
        super().__init__("Greedy AI")
        
    def choose_piece(self, player, dice_value, game_state):
        """Choose piece using greedy strategy"""
        movable = player.get_movable_pieces(dice_value)
        if not movable:
            return None
            
        best_piece = None
        best_score = -1
        
        for piece in movable:
            score = self._evaluate_move(piece, dice_value, player, game_state)
            if score > best_score:
                best_score = score
                best_piece = piece
                
        return best_piece.piece_id if best_piece else None
        
    def _evaluate_move(self, piece, dice_value, player, game_state):
        """Evaluate how good a move is"""
        score = 0
        
        # Highest priority: Finishing a piece
        if piece.position + dice_value == WIN_POSITION:
            score += 1000
            
        # High priority: Move furthest piece
        if piece.position >= 0:
            score += piece.position * 2
            
        # Medium priority: Enter board with 6
        if piece.position == -1 and dice_value == 6:
            score += 50
            
        # Bonus: Move to safe position
        future_pos = piece.position + dice_value
        if future_pos in SAFE_POSITIONS:
            score += 20
            
        return score


class DefensiveAI(AIPlayer):
    """
    Algorithm: Defensive Strategy with Threat Assessment
    Description: Prioritizes safety and blocking opponents
    Key Features:
        - Avoids leaving pieces vulnerable
        - Prefers safe positions
        - Tries to block opponents when possible
        - Uses threat assessment to evaluate danger
    Complexity: O(n*m) where n is pieces, m is opponents
    """
    
    def __init__(self):
        super().__init__("Defensive AI")
        
    def choose_piece(self, player, dice_value, game_state):
        """Choose piece using defensive strategy"""
        movable = player.get_movable_pieces(dice_value)
        if not movable:
            return None
            
        best_piece = None
        best_score = -float('inf')
        
        for piece in movable:
            score = self._evaluate_defensive_move(piece, dice_value, player, game_state)
            if score > best_score:
                best_score = score
                best_piece = piece
                
        return best_piece.piece_id if best_piece else None
        
    def _evaluate_defensive_move(self, piece, dice_value, player, game_state):
        """Evaluate move with defensive considerations"""
        score = 0
        
        # Critical: Finish pieces
        if piece.position + dice_value == WIN_POSITION:
            return 10000
            
        future_pos = piece.position + dice_value
        
        # High priority: Move to safe positions
        if future_pos in SAFE_POSITIONS:
            score += 500
            
        # Evaluate current danger level
        current_danger = self._assess_threat(piece.position, player, game_state)
        future_danger = self._assess_threat(future_pos, player, game_state)
        
        # Prefer moves that reduce danger
        score += (current_danger - future_danger) * 100
        
        # Avoid very dangerous positions unless already there
        if future_danger > 2:
            score -= 200
            
        # Moderate priority: Advance pieces
        if piece.position >= 0:
            score += future_pos
            
        # Enter new pieces if safe
        if piece.position == -1 and dice_value == 6:
            entry_danger = self._assess_threat(0, player, game_state)
            if entry_danger < 2:
                score += 100
            else:
                score += 20
                
        # Bonus: Can capture opponent
        if self._can_capture_opponent(player, future_pos, game_state):
            score += 300
            
        return score
        
    def _assess_threat(self, position, player, game_state):
        """
        Assess threat level at a position
        Returns: Threat score (higher = more dangerous)
        """
        if position < 0 or position >= 52:
            return 0  # Home areas are safe
            
        if position in SAFE_POSITIONS:
            return 0  # Safe positions have no threat
            
        threat = 0
        
        # Check each opponent
        for player_state in game_state['players']:
            if player_state['id'] == player.player_id:
                continue
                
            for piece_state in player_state['pieces']:
                piece_pos = piece_state['position']
                if piece_pos < 0 or piece_state['is_finished']:
                    continue
                    
                # Calculate if opponent can reach this position
                # Check if within 1-6 moves
                distance = (position - piece_pos) % 52
                if 1 <= distance <= 6:
                    threat += (7 - distance)  # Closer = more threatening
                    
        return threat
        
    def _can_capture_opponent(self, player, position, game_state):
        """Check if moving to position would capture opponent"""
        if position < 0 or position >= 52 or position in SAFE_POSITIONS:
            return False
            
        for player_state in game_state['players']:
            if player_state['id'] == player.player_id:
                continue
                
            for piece_state in player_state['pieces']:
                if piece_state['position'] == position and not piece_state['is_finished']:
                    return True
                    
        return False


class MinimaxAI(AIPlayer):
    """
    Algorithm: Minimax with Alpha-Beta Pruning
    Description: Simulates future moves to find optimal strategy
    Features:
        - Looks ahead several moves
        - Evaluates multiple game outcomes
        - Uses alpha-beta pruning for efficiency
        - Considers both offensive and defensive plays
    Complexity: O(b^d) where b is branching factor, d is depth (optimized with pruning)
    """
    
    def __init__(self, depth=2):
        super().__init__("Minimax AI")
        self.depth = depth  # How many moves to look ahead
        
    def choose_piece(self, player, dice_value, game_state):
        """Choose piece using minimax algorithm"""
        movable = player.get_movable_pieces(dice_value)
        if not movable:
            return None
            
        if len(movable) == 1:
            return movable[0].piece_id
            
        best_piece = None
        best_value = -float('inf')
        
        for piece in movable:
            # Simulate move
            old_pos = piece.position
            piece.position = piece.position + dice_value if piece.position >= 0 else 0
            
            # Evaluate with minimax
            value = self._minimax(game_state, self.depth - 1, False, 
                                 -float('inf'), float('inf'), player.player_id)
            
            # Restore position
            piece.position = old_pos
            
            if value > best_value:
                best_value = value
                best_piece = piece
                
        return best_piece.piece_id if best_piece else None
        
    def _minimax(self, game_state, depth, is_maximizing, alpha, beta, player_id):
        """
        Minimax algorithm with alpha-beta pruning
        Args:
            game_state: Current game state
            depth: Remaining depth to search
            is_maximizing: True if maximizing player's turn
            alpha: Alpha value for pruning
            beta: Beta value for pruning
            player_id: ID of the player we're optimizing for
        """
        # Base case: reached depth limit or game over
        if depth == 0:
            return self._evaluate_state(game_state, player_id)
            
        if is_maximizing:
            max_value = -float('inf')
            # Simulate all possible moves for current player
            for dice in range(1, 7):  # All possible dice outcomes
                value = self._minimax(game_state, depth - 1, False, alpha, beta, player_id)
                max_value = max(max_value, value)
                alpha = max(alpha, value)
                if beta <= alpha:
                    break  # Beta cutoff
            return max_value
        else:
            min_value = float('inf')
            # Simulate opponent moves
            for dice in range(1, 7):
                value = self._minimax(game_state, depth - 1, True, alpha, beta, player_id)
                min_value = min(min_value, value)
                beta = min(beta, value)
                if beta <= alpha:
                    break  # Alpha cutoff
            return min_value
            
    def _evaluate_state(self, game_state, player_id):
        """
        Evaluate game state from perspective of player_id
        Returns: Score (higher is better for player)
        """
        score = 0
        
        # Find our player and opponents
        our_pieces = []
        opponent_pieces = []
        
        for player_state in game_state['players']:
            if player_state['id'] == player_id:
                our_pieces = player_state['pieces']
            else:
                opponent_pieces.extend(player_state['pieces'])
                
        # Evaluate our pieces
        for piece_state in our_pieces:
            pos = piece_state['position']
            
            # Finished pieces are most valuable
            if piece_state['is_finished']:
                score += 1000
            # Pieces on board
            elif pos >= 0:
                score += pos * 2  # Further is better
                # Bonus for being in home stretch
                if pos >= 52:
                    score += 100
                # Bonus for safe positions
                if pos in SAFE_POSITIONS:
                    score += 20
            # Pieces still in home
            else:
                score -= 10
                
        # Penalize opponent progress
        for piece_state in opponent_pieces:
            pos = piece_state['position']
            if piece_state['is_finished']:
                score -= 800
            elif pos >= 0:
                score -= pos
                
        return score


# AI Factory
def create_ai_player(ai_type="random"):
    """
    Factory function to create AI players
    Args:
        ai_type: Type of AI ("random", "greedy", "defensive", "minimax")
    Returns:
        AIPlayer instance
    """
    ai_types = {
        "random": RandomAI,
        "greedy": GreedyAI,
        "defensive": DefensiveAI,
        "minimax": MinimaxAI
    }
    
    ai_class = ai_types.get(ai_type.lower(), RandomAI)
    return ai_class()
