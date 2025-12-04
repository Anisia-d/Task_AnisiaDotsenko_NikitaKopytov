import pygame
import random

WIDTH = 400
HEIGHT = 600
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN_doodle = (100, 200, 100) 
BLUE_platform = (100, 150, 250)  
RED_deadscreen = (255, 100, 100)  

GRAVITY = 0.5
JUMP_FORCE = -14
PLAYER_SPEED = 5
SCROLL = 200 # Порог высоты при котором камера движется вверх

PLATFORM_WIDTH = 60
PLATFORM_HEIGHT = 15
MAX_PLATFORM_GAP = 170


pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Doodle Jump")
clock = pygame.time.Clock()
font_score = pygame.font.SysFont('Arial', 30)
font_gameover = pygame.font.SysFont('Arial', 40)

class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 30, 30) # Герой 
        self.vel_y = 0 #исходная вертикальная скорость
    def move(self, score):
        dx = 0
        dy = 0
        #ускорение
        current_speed = 5 + (score / 1000) #горизонтальная скорость, зависящая от количества набранных очков
        
        # Управление
        key = pygame.key.get_pressed()
        if key[pygame.K_LEFT]:
            dx = -current_speed #горизонтальное движение направо
        if key[pygame.K_RIGHT]:
            dx = current_speed  #горизонтальное движение налево

        # Гравитация
        self.vel_y += GRAVITY #вклад гравитации в вертикальную скорость
        dy += self.vel_y #вертикальное движение под действием гравитации

        # Границы экрана 
        if self.rect.left + dx > WIDTH:
            self.rect.right = 0 #если левая граница объекта будет за левой гранью экрана, объект переместится правой стороной вплотную к правой границе экрана
        elif self.rect.right + dx < 0:
            self.rect.left = WIDTH #если правая граница объекта будет за правой гранью экрана, объект переместится левой стороной вплотную к левой границе экрана

        # Обновляем позицию rect
        self.rect.x += dx
        self.rect.y += dy
        
        return dy

    def draw(self, surface):
        # Рисуем тело 
        pygame.draw.circle(surface, GREEN_doodle, (self.rect.centerx, self.rect.centery), 15)
        # Рисуем глаза 
        eye_offset = -5
        pygame.draw.circle(surface, BLACK, (self.rect.centerx - 5, self.rect.centery - 5), 3)
        pygame.draw.circle(surface, BLACK, (self.rect.centerx + 5, self.rect.centery - 5), 3)

class Platform:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, PLATFORM_WIDTH, PLATFORM_HEIGHT) #коллизия платформы

    def draw(self, surface):
        pygame.draw.rect(surface, BLUE_platform, self.rect, border_radius=5) #рисуем платформу

def draw_text(text, font, text_col, x, y):
    img = font.render(text, 1, text_col) #задание текста как поверхности
    screen.blit(img, (x, y)) #отрисовка текста как поверхности на экране


def main():
    run = True
    game_over = False
    score = 0
    high_score = 0
    
    # Создание объектов
    doodler = Player(WIDTH // 2, HEIGHT - 150)
    platforms = []
    
    # Стартовая платформа
    platforms.append(Platform(WIDTH // 2 - 30, HEIGHT - 50))

    # Генерация начальных платформ
    for y in range(HEIGHT - 150, 0, -60): # Заполняем экран
        p_x = random.randint(0, WIDTH - PLATFORM_WIDTH)
        platforms.append(Platform(p_x, y))

    while run:
        clock.tick(FPS)
        
        if not game_over:
            screen.fill(WHITE)
            
            # Движение игрока
            dy = doodler.move(score)

            # Только если падаем вниз 
            if doodler.vel_y > 0:
                for platform in platforms:
                    # Проверяем столкновение + находимся ли мы над платформой в момент касания
                    if platform.rect.colliderect(doodler.rect):
                        if doodler.rect.bottom < platform.rect.bottom: 
                            doodler.vel_y = JUMP_FORCE
                            dy = doodler.vel_y # Корректируем смещение

            # Скрол экрана
            if doodler.rect.top <= SCROLL:
                # Если игрок выше порога, двигаем всё вниз
                if doodler.vel_y < 0:
                    scroll_y = -dy
                    score += int(scroll_y) # Очки за высоту
                    doodler.rect.y += scroll_y # Держим игрока на месте относительно экрана
                    for platform in platforms:
                        platform.rect.y += scroll_y
                        # Удаляем платформы, ушедшие вниз
                        if platform.rect.top >= HEIGHT:
                            platforms.remove(platform)

            # Генерация новых платформ
            # Генерируем, пока самая верхняя платформа ниже верхней границы экрана
            # Берем самую высокую платформу - с наименьшим y
            highest_platform = min(platforms, key=lambda p: p.rect.y)
            
            if highest_platform.rect.y > 0:
                # Генерируем новую выше
                # Расстояние гарантирует, что герой допрыгнет
                new_y = highest_platform.rect.y - random.randint(50, MAX_PLATFORM_GAP)
                new_x = random.randint(0, WIDTH - PLATFORM_WIDTH)
                platforms.append(Platform(new_x, new_y))

            # Отрисовка
            for platform in platforms:
                platform.draw(screen)
            
            doodler.draw(screen)
            
            draw_text(f"Score: {score}", font_score, BLACK, 10, 10)

            # Проверка на проигрыш 
            if doodler.rect.top > HEIGHT:
                game_over = True
        
        else:
            # Экран проигрыша
            # Затемняем экран, рисуем полупрозрачный слой
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(10) # Прозрачность
            overlay.fill(RED_deadscreen)
            screen.blit(overlay, (0,0))
            
            draw_text("GAME OVER", font_gameover, BLACK, 85, 200)
            draw_text(f"Final Score: {score}", font_score, BLACK, 100, 260)
            draw_text("Press SPACE to Restart", font_score, BLACK, 55, 320)

            key = pygame.key.get_pressed()
            if key[pygame.K_SPACE]:
                # Обновка переменных
                game_over = False
                score = 0
                doodler = Player(WIDTH // 2, HEIGHT - 150)
                platforms = []
                platforms.append(Platform(WIDTH // 2 - 30, HEIGHT - 50))
                for y in range(HEIGHT - 150, 0, -60):
                    p_x = random.randint(0, WIDTH - PLATFORM_WIDTH)
                    platforms.append(Platform(p_x, y))

        # Обработка событий на выход
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()