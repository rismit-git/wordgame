import pygame
import random
import time
import sys

class MazeGame:
    def __init__(self, width=21, height=21, cell_size=30):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.maze = [[1] * width for _ in range(height)]  # 1 = wall, 0 = path
        self.player_pos = [1, 1]  # Upper left
        self.goal_pos = [height // 2, width // 2]  # Middle
        self.time_left = 60
        self.start_time = 0
        self.game_over = False
        self.won = False
        
        # Colors
        self.BLACK = (0, 0, 0)
        self.WHITE = (255, 255, 255)
        self.BLUE = (0, 100, 255)
        self.RED = (255, 0, 0)
        self.GREEN = (0, 255, 0)
        self.GRAY = (50, 50, 50)
        
        # Pygame setup
        self.screen_width = width * cell_size
        self.screen_height = height * cell_size + 100
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Maze Game - 60 Second Challenge")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 24)
    def generate_maze(self):
        """Generate maze using recursive backtracking algorithm"""
        # Start from position (1, 1)
        stack = [(1, 1)]
        self.maze[1][1] = 0
        
        while stack:
            x, y = stack[-1]
            neighbors = []
            
            # Check all 4 directions (2 cells away to maintain walls)
            for dx, dy in [(0, -2), (0, 2), (-2, 0), (2, 0)]:
                nx, ny = x + dx, y + dy
                if 0 < nx < self.height - 1 and 0 < ny < self.width - 1:
                    if self.maze[nx][ny] == 1:
                        neighbors.append((nx, ny, dx, dy))
            
            if neighbors:
                nx, ny, dx, dy = random.choice(neighbors)
                # Carve path
                self.maze[nx][ny] = 0
                # Carve wall between current and next
                self.maze[x + dx // 2][y + dy // 2] = 0
                stack.append((nx, ny))
            else:
                stack.pop()
        
        # Ensure player start and goal are paths
        self.maze[1][1] = 0
        self.maze[self.goal_pos[0]][self.goal_pos[1]] = 0
        
        # Ensure goal is not occupied by walls nearby
        for i in range(max(0, self.goal_pos[0] - 1), min(self.height, self.goal_pos[0] + 2)):
            for j in range(max(0, self.goal_pos[1] - 1), min(self.width, self.goal_pos[1] + 2)):
                self.maze[i][j] = 0
    
    def draw_maze(self):
        """Draw the maze on screen"""
        # Draw maze grid
        for i in range(self.height):
            for j in range(self.width):
                x = j * self.cell_size
                y = i * self.cell_size
                
                if [i, j] == self.goal_pos:
                    # Goal - RED
                    pygame.draw.rect(self.screen, self.RED, (x, y, self.cell_size, self.cell_size))
                elif [i, j] == self.player_pos:
                    # Player - BLUE
                    pygame.draw.rect(self.screen, self.BLUE, (x, y, self.cell_size, self.cell_size))
                elif self.maze[i][j] == 1:
                    # Wall - BLACK
                    pygame.draw.rect(self.screen, self.BLACK, (x, y, self.cell_size, self.cell_size))
                else:
                    # Path - WHITE
                    pygame.draw.rect(self.screen, self.WHITE, (x, y, self.cell_size, self.cell_size))
                    pygame.draw.rect(self.screen, self.GRAY, (x, y, self.cell_size, self.cell_size), 1)
    
    def draw_ui(self):
        """Draw UI elements"""
        ui_y = self.height * self.cell_size
        
        # Draw UI background
        pygame.draw.rect(self.screen, self.GRAY, (0, ui_y, self.screen_width, 100))
        
        # Draw timer
        timer_color = self.RED if self.time_left <= 10 else self.GREEN
        time_text = self.font_large.render(f"Time: {self.time_left}s", True, timer_color)
        self.screen.blit(time_text, (20, ui_y + 10))
        
        # Draw position
        pos_text = self.font_small.render(f"Position: [{self.player_pos[0]}, {self.player_pos[1]}]", True, self.WHITE)
        self.screen.blit(pos_text, (20, ui_y + 50))
        
        # Draw goal position
        goal_text = self.font_small.render(f"Goal: [{self.goal_pos[0]}, {self.goal_pos[1]}]", True, self.WHITE)
        self.screen.blit(goal_text, (self.screen_width // 2 + 50, ui_y + 50))
    
    def move_player(self, direction):
        """Move player in specified direction"""
        new_x, new_y = self.player_pos[0], self.player_pos[1]
        
        if direction == 'up':
            new_x -= 1
        elif direction == 'down':
            new_x += 1
        elif direction == 'left':
            new_y -= 1
        elif direction == 'right':
            new_y += 1
        
        # Check boundaries and walls
        if 0 <= new_x < self.height and 0 <= new_y < self.width:
            if self.maze[new_x][new_y] == 0:  # 0 = path
                self.player_pos = [new_x, new_y]
                
                # Check if reached goal
                if self.player_pos == self.goal_pos:
                    self.won = True
                    self.game_over = True
    
    def update_timer(self):
        """Update remaining time"""
        elapsed = time.time() - self.start_time
        self.time_left = max(0, 60 - int(elapsed))
        
        if self.time_left <= 0:
            self.game_over = True
    
    def draw_end_screen(self):
        """Draw the end game screen"""
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(200)
        overlay.fill(self.BLACK)
        self.screen.blit(overlay, (0, 0))
        
        if self.won:
            title = self.font_large.render("🎉 YOU WON! 🎉", True, self.GREEN)
            message = self.font_small.render(f"Time Remaining: {self.time_left}s", True, self.WHITE)
        else:
            title = self.font_large.render("⏱️ TIME'S UP! 💀", True, self.RED)
            message = self.font_small.render("You didn't reach the goal in time...", True, self.WHITE)
        
        instruction = self.font_small.render("Press SPACE to play again or ESC to quit", True, self.WHITE)
        
        title_rect = title.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 50))
        message_rect = message.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
        instruction_rect = instruction.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 50))
        
        self.screen.blit(title, title_rect)
        self.screen.blit(message, message_rect)
        self.screen.blit(instruction, instruction_rect)
    
    def play(self):
        """Main game loop"""
        self.generate_maze()
        self.start_time = time.time()
        
        running = True
        show_end_screen = False
        
        while running:
            self.clock.tick(60)  # 60 FPS
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                
                if event.type == pygame.KEYDOWN:
                    if not self.game_over:
                        # Only cursor keys for movement
                        if event.key == pygame.K_UP:
                            self.move_player('up')
                        elif event.key == pygame.K_DOWN:
                            self.move_player('down')
                        elif event.key == pygame.K_LEFT:
                            self.move_player('left')
                        elif event.key == pygame.K_RIGHT:
                            self.move_player('right')
                    else:
                        # End screen controls
                        if event.key == pygame.K_SPACE:
                            return True  # Play again
                        elif event.key == pygame.K_ESCAPE:
                            return False  # Quit
            
            # Update game state
            if not self.game_over:
                self.update_timer()
            
            # Draw everything
            self.screen.fill(self.WHITE)
            self.draw_maze()
            self.draw_ui()
            
            if self.game_over:
                self.draw_end_screen()
            
            pygame.display.flip()
        
        return False


def main():
    pygame.init()
    
    play_again = True
    
    while play_again:
        game = MazeGame(width=21, height=21, cell_size=30)
        play_again = game.play()
    
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
