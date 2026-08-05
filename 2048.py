import pygame
import numpy as np
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
WINDOW_SIZE = 600
GRID_SIZE = 4
CELL_SIZE = WINDOW_SIZE // GRID_SIZE
PADDING = 10
ANIMATION_SPEED = 0.2  # 調整動畫速度
FPS = 144  # 提高幀率以獲得更順暢的動畫

# Colors
BACKGROUND_COLOR = (250, 248, 239)
GRID_COLOR = (187, 173, 160)
EMPTY_CELL_COLOR = (205, 193, 180)

def get_cell_color(value):
    """根據數值動態生成顏色"""
    if value == 0:
        return EMPTY_CELL_COLOR
    elif value == 2:
        return (238, 228, 218)
    elif value == 4:
        return (237, 224, 200)
    
    # 對於更大的數字，使用循環漸變的顏色
    power = int(np.log2(value)) - 2  # 從2的3次方開始
    hue = (power * 20) % 360  # 每次變化20度色相
    saturation = min(0.8, 0.5 + power * 0.02)  # 隨著數字增大略微增加飽和度
    value = min(0.95, 0.85 + power * 0.01)  # 隨著數字增大略微增加明度
    
    # 將HSV轉換為RGB
    import colorsys
    rgb = colorsys.hsv_to_rgb(hue/360, saturation, value)
    return tuple(int(x * 255) for x in rgb)

def get_text_color(value):
    """根據背景色決定文字顏色"""
    if value <= 4:
        return (119, 110, 101)  # 深色文字
    return (249, 246, 242)      # 淺色文字

class Game2048:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
        pygame.display.set_caption('2048')
        self.grid = np.zeros((GRID_SIZE, GRID_SIZE), dtype=int)
        self.font = pygame.font.Font(None, 72)
        self.score = 0
        self.animations = []
        self.pending_grid = None
        self.new_tile_animation = None
        self.moving = False
        self.rendered_tiles = {}  # 新增：緩存已渲染的方塊
        self.add_new_tile(animation=False)
        self.add_new_tile(animation=False)

    def get_rendered_tile(self, value, scale=1.0):
        """獲取預渲染的方塊"""
        key = (value, scale)
        if key not in self.rendered_tiles:
            surface = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
            size = (CELL_SIZE - 2 * PADDING) * scale
            x_pos = PADDING + (CELL_SIZE - 2 * PADDING) * (1 - scale) / 2
            y_pos = PADDING + (CELL_SIZE - 2 * PADDING) * (1 - scale) / 2
            
            cell_rect = pygame.Rect(x_pos, y_pos, size, size)
            color = get_cell_color(value)
            pygame.draw.rect(surface, color, cell_rect, border_radius=8)
            
            if value != 0:
                text_color = get_text_color(value)
                # 根據數字位數調整字體大小
                digit_count = len(str(value))
                font_size = min(72, int(72 * (4 / max(4, digit_count))))
                font = pygame.font.Font(None, font_size)
                text = font.render(str(value), True, text_color)
                
                if scale != 1.0:
                    current_w = int(text.get_width() * scale)
                    current_h = int(text.get_height() * scale)
                    text = pygame.transform.smoothscale(text, (current_w, current_h))
                text_rect = text.get_rect(center=(CELL_SIZE // 2, CELL_SIZE // 2))
                surface.blit(text, text_rect)
            
            self.rendered_tiles[key] = surface
        
        return self.rendered_tiles[key]

    def clear_cache(self):
        """清理緩存中不再使用的方塊"""
        current_values = set([0])  # 始終保留空方塊
        # 收集當前網格中的所有值
        for row in self.grid:
            for value in row:
                current_values.add(value)
        if self.pending_grid is not None:
            for row in self.pending_grid:
                for value in row:
                    current_values.add(value)
        
        # 清理不再使用的緩存
        cached_keys = list(self.rendered_tiles.keys())
        for key in cached_keys:
            value, scale = key
            if value not in current_values:
                del self.rendered_tiles[key]

    def draw_tile(self, value, x, y, alpha=255, scale=1.0):
        # 獲取預渲染的方塊
        tile_surface = self.get_rendered_tile(value, scale)
        
        if alpha != 255:
            # 如果需要透明度，創建一個臨時副本
            temp_surface = tile_surface.copy()
            temp_surface.set_alpha(alpha)
            self.screen.blit(temp_surface, (x, y))
        else:
            self.screen.blit(tile_surface, (x, y))

    def add_new_tile(self, animation=True):
        grid = self.pending_grid if self.pending_grid is not None else self.grid
        empty_cells = [(i, j) for i in range(GRID_SIZE) for j in range(GRID_SIZE) if grid[i][j] == 0]
        if empty_cells:
            i, j = random.choice(empty_cells)
            value = 2 if random.random() < 0.9 else 4
            if self.pending_grid is not None:
                self.pending_grid[i][j] = value
            else:
                self.grid[i][j] = value
            if animation:
                self.new_tile_animation = [(i, j), value, 0]
                
        # 定期清理緩存
        if len(self.rendered_tiles) > 50:  # 當緩存太大時清理
            self.clear_cache()

    def draw(self):
        self.screen.fill(BACKGROUND_COLOR)
        
        # 繪製背景網格和空白格子
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                pygame.draw.rect(self.screen, GRID_COLOR,
                               (j * CELL_SIZE, i * CELL_SIZE, CELL_SIZE, CELL_SIZE))
                self.draw_tile(0, j * CELL_SIZE, i * CELL_SIZE)
        
        # 追踪活動中的方塊
        active_cells = set()
        for anim in self.animations:
            start_pos, end_pos, _, _ = anim
            active_cells.add((start_pos[0], start_pos[1]))
            active_cells.add((end_pos[0], end_pos[1]))
        
        if self.new_tile_animation:
            active_cells.add((self.new_tile_animation[0][0], self.new_tile_animation[0][1]))
        
        # 繪製靜態方塊
        current_grid = self.pending_grid if self.pending_grid is not None else self.grid
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                if (i, j) not in active_cells and current_grid[i][j] != 0:
                    self.draw_tile(current_grid[i][j], j * CELL_SIZE, i * CELL_SIZE)
        
        # 繪製移動動畫
        completed_animations = []
        for anim in self.animations:
            start_pos, end_pos, value, progress = anim
            if progress < 1:
                # 使用 ease-out-cubic 效果
                eased_progress = 1 - (1 - progress) * (1 - progress) * (1 - progress)
                x = start_pos[1] * CELL_SIZE + (end_pos[1] - start_pos[1]) * CELL_SIZE * eased_progress
                y = start_pos[0] * CELL_SIZE + (end_pos[0] - start_pos[0]) * CELL_SIZE * eased_progress
                self.draw_tile(value, x, y)
                anim[3] += ANIMATION_SPEED
            else:
                completed_animations.append(anim)
        
        # 繪製新方塊動畫
        if self.new_tile_animation:
            pos, value, progress = self.new_tile_animation
            if progress < 1:
                scale = progress * (1 + (1 - progress) * 0.2)  # ease-out-back 效果
                self.draw_tile(value, pos[1] * CELL_SIZE, pos[0] * CELL_SIZE, 255, scale)
                self.new_tile_animation[2] += ANIMATION_SPEED * 1.5
            else:
                self.new_tile_animation = None
        
        # 處理動畫完成
        if completed_animations:
            for anim in completed_animations:
                self.animations.remove(anim)
            if not self.animations:
                if self.pending_grid is not None:
                    self.grid = self.pending_grid.copy()
                    self.pending_grid = None
                    if not self.new_tile_animation:
                        self.add_new_tile()
                self.moving = False
        
        pygame.display.flip()

    def move(self, direction):
        if self.moving or self.animations:  # 如果正在移動或有動畫在進行，不處理新的移動
            return False
            
        self.moving = True  # 設置移動狀態
        moved = False
        merged = [[False] * GRID_SIZE for _ in range(GRID_SIZE)]
        self.animations.clear()
        self.pending_grid = np.copy(self.grid)

        if direction in ['UP', 'DOWN']:
            for j in range(GRID_SIZE):
                for i in range(GRID_SIZE) if direction == 'UP' else range(GRID_SIZE - 1, -1, -1):
                    if self.grid[i][j] != 0:
                        row = i
                        while (direction == 'UP' and row > 0) or (direction == 'DOWN' and row < GRID_SIZE - 1):
                            next_row = row - 1 if direction == 'UP' else row + 1
                            if self.pending_grid[next_row][j] == 0:
                                self.animations.append([(row, j), (next_row, j), self.grid[i][j], 0])
                                self.pending_grid[next_row][j] = self.pending_grid[row][j]
                                self.pending_grid[row][j] = 0
                                row = next_row
                                moved = True
                            elif (self.pending_grid[next_row][j] == self.pending_grid[row][j] and 
                                  not merged[next_row][j] and not merged[row][j]):
                                self.animations.append([(row, j), (next_row, j), self.grid[i][j], 0])
                                self.pending_grid[next_row][j] *= 2
                                self.score += self.pending_grid[next_row][j]
                                self.pending_grid[row][j] = 0
                                merged[next_row][j] = True
                                moved = True
                                break
                            else:
                                break

        elif direction in ['LEFT', 'RIGHT']:
            for i in range(GRID_SIZE):
                for j in range(GRID_SIZE) if direction == 'LEFT' else range(GRID_SIZE - 1, -1, -1):
                    if self.grid[i][j] != 0:
                        col = j
                        while (direction == 'LEFT' and col > 0) or (direction == 'RIGHT' and col < GRID_SIZE - 1):
                            next_col = col - 1 if direction == 'LEFT' else col + 1
                            if self.pending_grid[i][next_col] == 0:
                                self.animations.append([(i, col), (i, next_col), self.grid[i][j], 0])
                                self.pending_grid[i][next_col] = self.pending_grid[i][col]
                                self.pending_grid[i][col] = 0
                                col = next_col
                                moved = True
                            elif (self.pending_grid[i][next_col] == self.pending_grid[i][col] and 
                                  not merged[i][next_col] and not merged[i][col]):
                                self.animations.append([(i, col), (i, next_col), self.grid[i][j], 0])
                                self.pending_grid[i][next_col] *= 2
                                self.score += self.pending_grid[i][next_col]
                                self.pending_grid[i][col] = 0
                                merged[i][next_col] = True
                                moved = True
                                break
                            else:
                                break

        if not moved:
            self.pending_grid = None
        return moved

    def get_state(self, grid):
        """為 AI 提供當前網格狀態"""
        import torch
        state = np.copy(grid).flatten()
        encoded = np.zeros_like(state, dtype=np.float32)
        nonzero = state > 0
        encoded[nonzero] = np.log2(state[nonzero])
        state = encoded
        return torch.FloatTensor(state)

    def game_over(self):
        if 0 in self.grid:
            return False
        
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                current = self.grid[i][j]
                if (j < GRID_SIZE - 1 and current == self.grid[i][j + 1]) or \
                   (i < GRID_SIZE - 1 and current == self.grid[i + 1][j]):
                    return False
        return True

from agent_brain import Agent
import time

# ... (之前代碼保持不變)

def main():
    game = Game2048()
    clock = pygame.time.Clock()
    
    # 隱藏的 Nyx 標記：啟動大腦
    agent = Agent(state_size=16, action_size=4)
    directions = ['UP', 'DOWN', 'LEFT', 'RIGHT']
    episode = 0

    print("AI Mode Started. Press 'A' to toggle AI control.")
    ai_enabled = False

    while True:
        state_raw = game.get_state(game.grid)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_a:
                    ai_enabled = not ai_enabled
                    print(f"AI Control: {ai_enabled}")
                
                if not ai_enabled and not game.animations:
                    if event.key == pygame.K_UP: game.move('UP')
                    elif event.key == pygame.K_DOWN: game.move('DOWN')
                    elif event.key == pygame.K_LEFT: game.move('LEFT')
                    elif event.key == pygame.K_RIGHT: game.move('RIGHT')

        if ai_enabled and not game.animations and not game.moving:
            # AI 決策
            action_idx = agent.act(state_raw)
            direction = directions[action_idx]
            
            old_score = game.score
            moved = game.move(direction)
            
            # 簡單的 reward 邏輯
            reward = (game.score - old_score) if moved else -10
            done = game.game_over()
            next_state = agent.get_state(game.grid)
            
            agent.remember(state_raw, action_idx, reward, next_state, done)
            agent.train()
            
            if done:
                print(f"Episode: {episode}, Score: {game.score}")
                game.__init__()
                episode += 1
                if episode % 10 == 0:
                    agent.save("2048_ai.pth")

        game.draw()
        clock.tick(FPS)

if __name__ == "__main__":
    main()
