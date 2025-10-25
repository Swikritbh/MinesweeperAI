#!/usr/bin/env python3
"""
MinesweeperAI - An intelligent AI agent that plays Minesweeper
Author: Swikrit Bhattarai
"""

import pygame
import numpy as np
import random
import time
from typing import List, Tuple, Set, Optional
from enum import Enum

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
CELL_SIZE = 30
BOARD_WIDTH = 16
BOARD_HEIGHT = 16
MINE_COUNT = 40

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

class CellState(Enum):
    HIDDEN = 0
    REVEALED = 1
    FLAGGED = 2

class GameState(Enum):
    PLAYING = 0
    WON = 1
    LOST = 2

class MinesweeperAI:
    def __init__(self, width=BOARD_WIDTH, height=BOARD_HEIGHT, mine_count=MINE_COUNT):
        self.width = width
        self.height = height
        self.mine_count = mine_count
        self.board = np.zeros((height, width), dtype=int)
        self.state = np.full((height, width), CellState.HIDDEN.value, dtype=int)
        self.game_state = GameState.PLAYING
        self.flagged_cells = set()
        self.revealed_cells = set()
        self.ai_moves = []
        
        # Initialize pygame
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("MinesweeperAI - Intelligent Minesweeper Solver")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        
        self.setup_board()
    
    def setup_board(self):
        """Initialize the game board with mines"""
        # Place mines randomly
        mine_positions = random.sample(
            [(i, j) for i in range(self.height) for j in range(self.width)],
            self.mine_count
        )
        
        for row, col in mine_positions:
            self.board[row][col] = -1  # -1 represents a mine
        
        # Calculate numbers for each cell
        for row in range(self.height):
            for col in range(self.width):
                if self.board[row][col] != -1:
                    count = self.count_adjacent_mines(row, col)
                    self.board[row][col] = count
    
    def count_adjacent_mines(self, row: int, col: int) -> int:
        """Count mines in adjacent cells"""
        count = 0
        for i in range(-1, 2):
            for j in range(-1, 2):
                if i == 0 and j == 0:
                    continue
                new_row, new_col = row + i, col + j
                if (0 <= new_row < self.height and 
                    0 <= new_col < self.width and 
                    self.board[new_row][new_col] == -1):
                    count += 1
        return count
    
    def get_adjacent_cells(self, row: int, col: int) -> List[Tuple[int, int]]:
        """Get all adjacent cells"""
        cells = []
        for i in range(-1, 2):
            for j in range(-1, 2):
                if i == 0 and j == 0:
                    continue
                new_row, new_col = row + i, col + j
                if (0 <= new_row < self.height and 0 <= new_col < self.width):
                    cells.append((new_row, new_col))
        return cells
    
    def reveal_cell(self, row: int, col: int) -> bool:
        """Reveal a cell and return True if it's safe"""
        if (row, col) in self.revealed_cells or (row, col) in self.flagged_cells:
            return True
        
        if self.board[row][col] == -1:  # Mine!
            self.game_state = GameState.LOST
            return False
        
        self.revealed_cells.add((row, col))
        self.state[row][col] = CellState.REVEALED.value
        
        # If it's a 0, reveal all adjacent cells
        if self.board[row][col] == 0:
            for adj_row, adj_col in self.get_adjacent_cells(row, col):
                if (adj_row, adj_col) not in self.revealed_cells:
                    self.reveal_cell(adj_row, adj_col)
        
        # Check win condition
        if len(self.revealed_cells) == self.width * self.height - self.mine_count:
            self.game_state = GameState.WON
        
        return True
    
    def flag_cell(self, row: int, col: int):
        """Flag a cell as a potential mine"""
        if (row, col) not in self.revealed_cells:
            if (row, col) in self.flagged_cells:
                self.flagged_cells.remove((row, col))
                self.state[row][col] = CellState.HIDDEN.value
            else:
                self.flagged_cells.add((row, col))
                self.state[row][col] = CellState.FLAGGED.value
    
    def ai_solve_step(self) -> bool:
        """AI makes one move using logical inference"""
        # Strategy 1: Direct logical inference
        for row in range(self.height):
            for col in range(self.width):
                if (row, col) in self.revealed_cells and self.board[row][col] > 0:
                    # Get adjacent hidden cells
                    hidden_adjacent = []
                    flagged_adjacent = []
                    
                    for adj_row, adj_col in self.get_adjacent_cells(row, col):
                        if (adj_row, adj_col) in self.flagged_cells:
                            flagged_adjacent.append((adj_row, adj_col))
                        elif (adj_row, adj_col) not in self.revealed_cells:
                            hidden_adjacent.append((adj_row, adj_col))
                    
                    # If flagged mines + hidden cells = number, all hidden are mines
                    if len(flagged_adjacent) + len(hidden_adjacent) == self.board[row][col]:
                        for mine_row, mine_col in hidden_adjacent:
                            self.flag_cell(mine_row, mine_col)
                            self.ai_moves.append(f"Flagged mine at ({mine_row}, {mine_col})")
                        return True
                    
                    # If flagged mines = number, all hidden are safe
                    elif len(flagged_adjacent) == self.board[row][col]:
                        for safe_row, safe_col in hidden_adjacent:
                            if self.reveal_cell(safe_row, safe_col):
                                self.ai_moves.append(f"Revealed safe cell at ({safe_row}, {safe_col})")
                            return True
        
        # Strategy 2: Probability-based decision
        best_prob = 1.0
        best_cell = None
        
        for row in range(self.height):
            for col in range(self.width):
                if (row, col) not in self.revealed_cells and (row, col) not in self.flagged_cells:
                    # Calculate probability of being safe
                    prob = self.calculate_safety_probability(row, col)
                    if prob < best_prob:
                        best_prob = prob
                        best_cell = (row, col)
        
        if best_cell and best_prob < 0.5:  # If probability is low, it's likely safe
            row, col = best_cell
            if self.reveal_cell(row, col):
                self.ai_moves.append(f"Probability-based reveal at ({row}, {col}) - Safety: {best_prob:.2f}")
            return True
        
        return False  # No move could be made
    
    def calculate_safety_probability(self, row: int, col: int) -> float:
        """Calculate the probability that a cell is safe"""
        # Simple heuristic: count revealed neighbors with numbers
        safe_indicators = 0
        total_indicators = 0
        
        for adj_row, adj_col in self.get_adjacent_cells(row, col):
            if (adj_row, adj_col) in self.revealed_cells and self.board[adj_row][adj_col] > 0:
                total_indicators += 1
                # Check if this number suggests the cell is safe
                hidden_count = 0
                flagged_count = 0
                
                for check_row, check_col in self.get_adjacent_cells(adj_row, adj_col):
                    if (check_row, check_col) not in self.revealed_cells:
                        if (check_row, check_col) in self.flagged_cells:
                            flagged_count += 1
                        else:
                            hidden_count += 1
                
                if flagged_count < self.board[adj_row][adj_col]:
                    safe_indicators += 1
        
        if total_indicators == 0:
            return 0.5  # No information
        
        return safe_indicators / total_indicators
    
    def draw_board(self):
        """Draw the game board"""
        self.screen.fill(WHITE)
        
        # Draw cells
        for row in range(self.height):
            for col in range(self.width):
                x = col * CELL_SIZE + 50
                y = row * CELL_SIZE + 50
                
                if (row, col) in self.revealed_cells:
                    # Revealed cell
                    color = WHITE
                    pygame.draw.rect(self.screen, color, (x, y, CELL_SIZE, CELL_SIZE))
                    pygame.draw.rect(self.screen, BLACK, (x, y, CELL_SIZE, CELL_SIZE), 1)
                    
                    if self.board[row][col] == -1:  # Mine
                        pygame.draw.circle(self.screen, RED, (x + CELL_SIZE//2, y + CELL_SIZE//2), 8)
                    elif self.board[row][col] > 0:  # Number
                        text = self.font.render(str(self.board[row][col]), True, BLACK)
                        text_rect = text.get_rect(center=(x + CELL_SIZE//2, y + CELL_SIZE//2))
                        self.screen.blit(text, text_rect)
                
                elif (row, col) in self.flagged_cells:
                    # Flagged cell
                    pygame.draw.rect(self.screen, RED, (x, y, CELL_SIZE, CELL_SIZE))
                    pygame.draw.rect(self.screen, BLACK, (x, y, CELL_SIZE, CELL_SIZE), 1)
                    # Draw flag
                    pygame.draw.polygon(self.screen, YELLOW, [
                        (x + 5, y + 5), (x + 20, y + 5), (x + 20, y + 15), (x + 5, y + 15)
                    ])
                
                else:
                    # Hidden cell
                    pygame.draw.rect(self.screen, GRAY, (x, y, CELL_SIZE, CELL_SIZE))
                    pygame.draw.rect(self.screen, BLACK, (x, y, CELL_SIZE, CELL_SIZE), 1)
        
        # Draw game status
        status_text = f"Game State: {self.game_state.name}"
        if self.game_state == GameState.PLAYING:
            status_text += f" | Revealed: {len(self.revealed_cells)} | Flagged: {len(self.flagged_cells)}"
        
        text = self.font.render(status_text, True, BLACK)
        self.screen.blit(text, (10, 10))
        
        # Draw AI moves
        y_offset = 40
        for i, move in enumerate(self.ai_moves[-5:]):  # Show last 5 moves
            text = self.font.render(move, True, BLACK)
            self.screen.blit(text, (10, y_offset + i * 20))
        
        pygame.display.flip()
    
    def run_game(self):
        """Main game loop"""
        running = True
        ai_mode = False
        step_mode = False
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_a:
                        ai_mode = not ai_mode
                        print("AI Mode:", "ON" if ai_mode else "OFF")
                    elif event.key == pygame.K_s:
                        step_mode = not step_mode
                        print("Step Mode:", "ON" if step_mode else "OFF")
                    elif event.key == pygame.K_r:
                        # Reset game
                        self.__init__(self.width, self.height, self.mine_count)
                        ai_mode = False
                        step_mode = False
                
                elif event.type == pygame.MOUSEBUTTONDOWN and self.game_state == GameState.PLAYING:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    col = (mouse_x - 50) // CELL_SIZE
                    row = (mouse_y - 50) // CELL_SIZE
                    
                    if 0 <= row < self.height and 0 <= col < self.width:
                        if event.button == 1:  # Left click - reveal
                            self.reveal_cell(row, col)
                        elif event.button == 3:  # Right click - flag
                            self.flag_cell(row, col)
            
            # AI moves
            if ai_mode and self.game_state == GameState.PLAYING:
                if step_mode:
                    # Step mode - one move per key press
                    if pygame.key.get_pressed()[pygame.K_SPACE]:
                        self.ai_solve_step()
                else:
                    # Continuous AI
                    if not self.ai_solve_step():
                        # If no logical move, make a random safe move
                        hidden_cells = [(r, c) for r in range(self.height) for c in range(self.width)
                                      if (r, c) not in self.revealed_cells and (r, c) not in self.flagged_cells]
                        if hidden_cells:
                            row, col = random.choice(hidden_cells)
                            self.reveal_cell(row, col)
                            self.ai_moves.append(f"Random move at ({row}, {col})")
            
            self.draw_board()
            self.clock.tick(60)
        
        pygame.quit()

def main():
    """Main function"""
    print("🧠 MinesweeperAI - Intelligent Minesweeper Solver")
    print("=" * 50)
    print("Controls:")
    print("  Left Click: Reveal cell")
    print("  Right Click: Flag cell")
    print("  A: Toggle AI mode")
    print("  S: Toggle step mode")
    print("  R: Reset game")
    print("  Space: Next AI move (in step mode)")
    print("=" * 50)
    
    game = MinesweeperAI()
    game.run_game()

if __name__ == "__main__":
    main()
