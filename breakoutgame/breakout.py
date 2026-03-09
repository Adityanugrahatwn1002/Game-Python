import pygame
import sys
import random

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
PADDLE_WIDTH = 100
PADDLE_HEIGHT = 15
BALL_SIZE = 10
BRICK_WIDTH = 75
BRICK_HEIGHT = 20
BRICK_ROWS = 8
BRICK_COLS = 10
BRICK_PADDING = 5

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)
PINK = (255, 192, 203)

BRICK_COLORS = [RED, ORANGE, YELLOW, GREEN, CYAN, BLUE, PURPLE, PINK]

class Particle:
    def __init__(self, x, y, dx, dy, color, life):
        self.x = x
        self.y = y
        self.dx = dx
        self.dy = dy
        self.color = color
        self.life = life
        self.max_life = life
    
    def update(self):
        self.x += self.dx
        self.y += self.dy
        self.life -= 1
    
    def draw(self, screen):
        if self.life > 0:
            alpha = max(50, int(255 * self.life / self.max_life))
            surface = pygame.Surface((4, 4), pygame.SRCALPHA)
            surface.fill((*self.color, alpha))
            screen.blit(surface, (int(self.x), int(self.y)))

class Paddle:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, PADDLE_WIDTH, PADDLE_HEIGHT)
        self.speed = 8
    
    def move_left(self):
        if self.rect.left > 0:
            self.rect.x -= self.speed
    
    def move_right(self):
        if self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed
    
    def draw(self, screen):
        pygame.draw.rect(screen, WHITE, self.rect)

class Ball:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.dx = 4.0
        self.dy = -4.0
        self.rect = pygame.Rect(x, y, BALL_SIZE, BALL_SIZE)
        self.stuck = True
    
    def update(self, paddle):
        if self.stuck:
            self.x = paddle.rect.centerx - BALL_SIZE // 2
            self.y = paddle.rect.top - BALL_SIZE
            self.rect.x = int(self.x)
            self.rect.y = int(self.y)
            return
        
        self.x += self.dx
        self.y += self.dy
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
        
        if self.rect.left <= 0 or self.rect.right >= SCREEN_WIDTH:
            self.dx = -self.dx
            if self.rect.left <= 0:
                self.rect.left = 0
                self.x = float(self.rect.x)
            else:
                self.rect.right = SCREEN_WIDTH
                self.x = float(self.rect.x)
        
        if self.rect.top <= 0:
            self.dy = -self.dy
            self.rect.top = 0
            self.y = float(self.rect.y)
    
    def launch(self):
        self.stuck = False
    
    def reset(self, paddle):
        self.stuck = True
        self.dx = 4.0
        self.dy = -4.0
    
    def paddle_collision(self, paddle):
        if not self.stuck and self.rect.colliderect(paddle.rect) and self.dy > 0:
            hit_pos = (self.rect.centerx - paddle.rect.centerx) / (PADDLE_WIDTH / 2)
            self.dx = 4 * hit_pos
            self.dy = -abs(self.dy)
            self.rect.bottom = paddle.rect.top
            self.y = float(self.rect.y)
            return True
        return False
    
    def draw(self, screen):
        pygame.draw.rect(screen, WHITE, self.rect)

class Brick:
    def __init__(self, x, y, color):
        self.rect = pygame.Rect(x, y, BRICK_WIDTH, BRICK_HEIGHT)
        self.color = color
        self.destroyed = False
    
    def draw(self, screen):
        if not self.destroyed:
            pygame.draw.rect(screen, self.color, self.rect)
            pygame.draw.rect(screen, WHITE, self.rect, 1)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Breakout Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)
        self.background = pygame.image.load("background.Jpg").convert()
        self.background = pygame.transform.scale(self.background, (SCREEN_WIDTH, SCREEN_HEIGHT))
        self.particles = []
        self.game_over_blink = 0
        self.reset_game()
    
    def reset_game(self):
        self.paddle = Paddle(SCREEN_WIDTH // 2 - PADDLE_WIDTH // 2, SCREEN_HEIGHT - 50)
        self.ball = Ball(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.bricks = []
        self.score = 0
        self.lives = 3
        self.game_over = False
        self.won = False
        self.game_over_blink = 0
        
        total_brick_width = BRICK_COLS * (BRICK_WIDTH + BRICK_PADDING) - BRICK_PADDING
        start_x = (SCREEN_WIDTH - total_brick_width) // 2
        start_y = 50
        
        for row in range(BRICK_ROWS):
            for col in range(BRICK_COLS):
                x = start_x + col * (BRICK_WIDTH + BRICK_PADDING)
                y = start_y + row * (BRICK_HEIGHT + BRICK_PADDING)
                color = BRICK_COLORS[row % len(BRICK_COLORS)]
                self.bricks.append(Brick(x, y, color))

    def spawn_explosion(self, x, y, color):
        for _ in range(20):
            dx = (random.random() - 0.5) * 4
            dy = (random.random() - 0.5) * 4
            self.particles.append(Particle(x, y, dx, dy, color, 30))

    def spawn_trail(self, x, y):
        self.particles.append(Particle(x, y, 0, 0, WHITE, 15))

    def spawn_sparks(self, x, y):
        for _ in range(10):
            dx = (random.random() - 0.5) * 3
            dy = -random.random() * 3
            self.particles.append(Particle(x, y, dx, dy, YELLOW, 20))

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.ball.stuck:
                        self.ball.launch()
                    elif self.game_over or self.won:
                        self.reset_game()
                elif event.key == pygame.K_ESCAPE:
                    return False
        return True

    def update(self):
        if self.game_over or self.won:
            return

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.paddle.move_left()
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.paddle.move_right()

        self.ball.update(self.paddle)

        if self.ball.paddle_collision(self.paddle):
            self.spawn_sparks(self.ball.rect.centerx, self.ball.rect.bottom)

        for brick in self.bricks:
            if not brick.destroyed and self.ball.rect.colliderect(brick.rect):
                brick.destroyed = True
                self.score += 10
                self.ball.dy = -self.ball.dy
                self.spawn_explosion(brick.rect.centerx, brick.rect.centery, brick.color)
                break

        if self.ball.rect.top > SCREEN_HEIGHT:
            self.lives -= 1
            if self.lives <= 0:
                self.game_over = True
            else:
                self.ball.reset(self.paddle)

        if all(brick.destroyed for brick in self.bricks):
            self.won = True

        self.spawn_trail(self.ball.rect.centerx, self.ball.rect.centery)

        for p in self.particles[:]:
            p.update()
            if p.life <= 0:
                self.particles.remove(p)

    def draw_lives(self):
        # Ukuran logo love
        heart_size = 20
        padding = 10
        x_start = SCREEN_WIDTH - padding - heart_size
        
        for i in range(self.lives):
            x = x_start - i * (heart_size + padding)
            y = padding
            
            # Gambar love sederhana dengan 2 lingkaran dan segitiga di bawah
            # Lingkaran kiri
            pygame.draw.circle(self.screen, RED, (x + heart_size // 4, y + heart_size // 4), heart_size // 4)
            # Lingkaran kanan
            pygame.draw.circle(self.screen, RED, (x + 3 * heart_size // 4, y + heart_size // 4), heart_size // 4)
            # Segitiga bawah (mengisi bentuk love)
            points = [
                (x + heart_size // 8, y + heart_size // 4),
                (x + 7 * heart_size // 8, y + heart_size // 4),
                (x + heart_size // 2, y + heart_size)
            ]
            pygame.draw.polygon(self.screen, RED, points)    
            

    def draw(self):
        self.screen.blit(self.background, (0, 0))

        self.draw_lives()

        for p in self.particles:
            p.draw(self.screen)

        self.paddle.draw(self.screen)
        self.ball.draw(self.screen)

        for brick in self.bricks:
            brick.draw(self.screen)

        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect()
        score_rect.bottomleft = (10, SCREEN_HEIGHT - 40)
        self.screen.blit(score_text, score_rect)

        if self.ball.stuck and not self.game_over and not self.won:
            instruction = self.font.render("Press SPACE to launch ball", True, WHITE)
            text_rect = instruction.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100))
            self.screen.blit(instruction, text_rect)

        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))

            self.game_over_blink += 1
            if (self.game_over_blink // 30) % 2 == 0:
                game_over_text = self.big_font.render("GAME OVER", True, RED)
                game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30))
                self.screen.blit(game_over_text, game_over_rect)

            restart_text = self.font.render("Press SPACE to restart", True, WHITE)
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40))
            self.screen.blit(restart_text, restart_rect)

        if self.won:
            win_text = self.big_font.render("YOU WIN!", True, GREEN)
            restart_text = self.font.render("Press SPACE to play again", True, WHITE)
            self.screen.blit(win_text, win_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))
            self.screen.blit(restart_text, restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40)))

        controls = self.font.render("Controls: A/D or Arrow Keys to move, ESC to quit", True, WHITE)
        controls_rect = controls.get_rect(midbottom=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 10))
        self.screen.blit(controls, controls_rect)

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(60)

if __name__ == "__main__":
    game = Game()
    game.run()
    pygame.quit()
    sys.exit()