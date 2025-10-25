#!/usr/bin/env python3
"""
MinesweeperAI Demo - Showcase the AI capabilities
Author: Swikrit Bhattarai
"""

import pygame
import numpy as np
import random
import time
from minesweeper_ai import MinesweeperAI

def run_ai_demo():
    """Run a demonstration of the AI solving minesweeper"""
    print("🧠 MinesweeperAI Demo - Watch the AI solve puzzles!")
    print("=" * 60)
    
    # Create a smaller board for demo
    game = MinesweeperAI(width=9, height=9, mine_count=10)
    
    print("🎮 Demo Controls:")
    print("  - The AI will solve the puzzle automatically")
    print("  - Press 'A' to toggle AI mode")
    print("  - Press 'S' to toggle step mode")
    print("  - Press 'R' to reset")
    print("  - Press 'SPACE' for next AI move (in step mode)")
    print("  - Close window to exit")
    print("=" * 60)
    
    # Initialize pygame for demo
    pygame.init()
    screen = pygame.display.set_mode((400, 500))
    pygame.display.set_caption("MinesweeperAI Demo - Watch the AI!")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 24)
    
    # Demo settings
    ai_mode = True
    step_mode = True
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_a:
                    ai_mode = not ai_mode
                    print(f"AI Mode: {'ON' if ai_mode else 'OFF'}")
                elif event.key == pygame.K_s:
                    step_mode = not step_mode
                    print(f"Step Mode: {'ON' if step_mode else 'OFF'}")
                elif event.key == pygame.K_r:
                    game = MinesweeperAI(width=9, height=9, mine_count=10)
                    print("Game Reset!")
                elif event.key == pygame.K_SPACE and step_mode and ai_mode:
                    if game.game_state.value == 0:  # Still playing
                        success = game.ai_solve_step()
                        if not success:
                            print("AI couldn't make a logical move, making random move...")
                            # Make a random move
                            hidden_cells = [(r, c) for r in range(game.height) for c in range(game.width)
                                          if (r, c) not in game.revealed_cells and (r, c) not in game.flagged_cells]
                            if hidden_cells:
                                row, col = random.choice(hidden_cells)
                                game.reveal_cell(row, col)
                                print(f"Random move at ({row}, {col})")
        
        # Auto AI moves (if not in step mode)
        if ai_mode and not step_mode and game.game_state.value == 0:
            if not game.ai_solve_step():
                # Random move if no logical move
                hidden_cells = [(r, c) for r in range(game.height) for c in range(game.width)
                              if (r, c) not in game.revealed_cells and (r, c) not in game.flagged_cells]
                if hidden_cells:
                    row, col = random.choice(hidden_cells)
                    game.reveal_cell(row, col)
        
        # Draw the demo
        screen.fill((255, 255, 255))
        
        # Draw board
        cell_size = 30
        for row in range(game.height):
            for col in range(game.width):
                x = col * cell_size + 50
                y = row * cell_size + 50
                
                if (row, col) in game.revealed_cells:
                    color = (255, 255, 255)
                    pygame.draw.rect(screen, color, (x, y, cell_size, cell_size))
                    pygame.draw.rect(screen, (0, 0, 0), (x, y, cell_size, cell_size), 1)
                    
                    if game.board[row][col] == -1:
                        pygame.draw.circle(screen, (255, 0, 0), (x + cell_size//2, y + cell_size//2), 8)
                    elif game.board[row][col] > 0:
                        text = font.render(str(game.board[row][col]), True, (0, 0, 0))
                        text_rect = text.get_rect(center=(x + cell_size//2, y + cell_size//2))
                        screen.blit(text, text_rect)
                
                elif (row, col) in game.flagged_cells:
                    pygame.draw.rect(screen, (255, 0, 0), (x, y, cell_size, cell_size))
                    pygame.draw.rect(screen, (0, 0, 0), (x, y, cell_size, cell_size), 1)
                else:
                    pygame.draw.rect(screen, (128, 128, 128), (x, y, cell_size, cell_size))
                    pygame.draw.rect(screen, (0, 0, 0), (x, y, cell_size, cell_size), 1)
        
        # Draw status
        status_text = f"Game: {game.game_state.name} | AI: {'ON' if ai_mode else 'OFF'}"
        text = font.render(status_text, True, (0, 0, 0))
        screen.blit(text, (10, 10))
        
        # Draw recent AI moves
        y_offset = 320
        for i, move in enumerate(game.ai_moves[-8:]):
            text = font.render(move, True, (0, 0, 0))
            screen.blit(text, (10, y_offset + i * 20))
        
        pygame.display.flip()
        clock.tick(10)  # Slower for demo
    
    pygame.quit()
    print("\n🎉 Demo completed! The AI showed its logical reasoning capabilities.")

if __name__ == "__main__":
    run_ai_demo()
