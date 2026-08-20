import pygame
import sys
import json
import os
from datetime import datetime

# 1. Настройка звука и инициализация
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.init()

# Настройки окна
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Мяу-Платформер")

# --- ФУНКЦИИ ДЛЯ РАБОТЫ С РЕЙТИНГОМ ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RATINGS_FILE = os.path.join(BASE_DIR, 'ratings.json')

def load_ratings():
    """Загружает рейтинг из файла"""
    if os.path.exists(RATINGS_FILE):
        try:
            with open(RATINGS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_rating(name, coins, level):
    """Сохраняет результат игрока в рейтинг"""
    ratings = load_ratings()
    
    # Ищем существующий результат с таким же именем
    existing_index = -1
    for i, rating in enumerate(ratings):
        if rating['name'].lower() == name.lower():
            existing_index = i
            break
    
    if existing_index != -1:
        # Если результат существует, обновляем только если новый результат лучше
        if coins > ratings[existing_index]['coins']:
            ratings[existing_index] = {
                'name': name,
                'coins': coins,
                'level': level,
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
    else:
        # Если результата нет, добавляем новый
        ratings.append({
            'name': name,
            'coins': coins,
            'level': level,
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
    
    # Сортируем по монетам в обратном порядке
    ratings = sorted(ratings, key=lambda x: x['coins'], reverse=True)
    
    # Сохраняем в файл
    try:
        with open(RATINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(ratings, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def get_top_ratings(limit=5):
    """Возвращает топ рейтинг"""
    ratings = load_ratings()
    return ratings[:limit]

# Цвета
SKY_BLUE = (135, 206, 235)
#SKY_BLUE = (255, 50, 50)
WHITE    = (255, 255, 255)
GREEN    = (34, 139, 34)
BROWN    = (139, 69, 19)
PINK     = (255, 105, 180)
YELLOW   = (255, 215, 0)
RED      = (255, 50, 50)
BLACK    = (0, 0, 0)

# --- ПУТИ К РЕСУРСАМ ---
ASSETS_PATH = {
    'music': os.path.join(BASE_DIR, 'music.mp3'),
    'player_image': os.path.join(BASE_DIR, 'player.png'),
    'meow_sound': os.path.join(BASE_DIR, 'meow.wav'),
    'cat_head': os.path.join(BASE_DIR, 'cat_head.png'),
}

# --- ЗАГРУЗКА РЕСУРСОВ ---

# Фоновая музыка
try:
    pygame.mixer.music.load(ASSETS_PATH['music'])
    pygame.mixer.music.set_volume(0.2)
    pygame.mixer.music.play(-1)
except Exception:
    print("Предупреждение: music.mp3 не найден.")

# Игрок и звуки
try:
    player_image = pygame.image.load(ASSETS_PATH['player_image']).convert_alpha()
    player_image = pygame.transform.scale(player_image, (50, 50))
    meow_sound = pygame.mixer.Sound(ASSETS_PATH['meow_sound'])
except Exception:
    # Если файлов нет, создаем заплатку
    player_image = pygame.Surface((50, 50))
    player_image.fill((50, 150, 255))
    meow_sound = None
    print("Предупреждение: player.png или meow.wav не найдены.")

# Кошачьи головы - монеты для сбора
try:
    cat_head_image = pygame.image.load(ASSETS_PATH['cat_head']).convert_alpha()
    cat_head_image = pygame.transform.scale(cat_head_image, (30, 30))
except Exception:
    cat_head_image = None
    print("Предупреждение: cat_head.png не найден.")

# --- ЭКРАН ВВОДА ИМЕНИ ---
player_name = ""
input_active = True
font_input = pygame.font.SysFont("Roboto", 40)

# Показываем рейтинг перед началом игры
show_ratings = True
while show_ratings:
    screen.fill(SKY_BLUE)
    
    title_font = pygame.font.SysFont("Roboto", 36, bold=True)
    title_text = title_font.render("ТОП ИГРОКОВ", True, BLACK)
    screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 15))
    
    # Загружаем рейтинг
    top_ratings = get_top_ratings(5)
    
    # Параметры таблицы
    table_x = 30
    table_y = 65
    col_widths = [40, 120, 120, 100, 140]  # Место, Имя, Монеты, Уровень, Дата
    row_height = 35
    
    # Шрифты
    font_header = pygame.font.SysFont("Roboto", 22, bold=True)
    font_row = pygame.font.SysFont("Roboto", 20)
    
    # Заголовки таблицы
    headers = ["#", "Имя", "Монеты", "Уровень", "Дата"]
    header_y = table_y
    
    # Рисуем фон заголовка
    pygame.draw.rect(screen, (100, 100, 100), (table_x, header_y, sum(col_widths), row_height))
    
    # Рисуем заголовки
    x_offset = table_x
    for i, header in enumerate(headers):
        header_surface = font_header.render(header, True, WHITE)
        screen.blit(header_surface, (x_offset + 8, header_y + 8))
        # Граница колонки
        pygame.draw.line(screen, BLACK, (x_offset + col_widths[i], header_y), 
                        (x_offset + col_widths[i], header_y + row_height), 2)
        x_offset += col_widths[i]
    
    # Рисуем строки таблицы
    if top_ratings:
        for row_idx, rating in enumerate(top_ratings):
            row_y = header_y + row_height + row_idx * row_height
            
            # Чередуем цвета строк
            if row_idx % 2 == 0:
                pygame.draw.rect(screen, (200, 200, 200), (table_x, row_y, sum(col_widths), row_height))
            else:
                pygame.draw.rect(screen, (230, 230, 230), (table_x, row_y, sum(col_widths), row_height))
            
            # Данные для строки
            row_data = [
                str(row_idx + 1),
                rating['name'][:12],  # Ограничиваем длину имени
                str(rating['coins']),
                str(rating['level']),
                rating['date'][:10]  # Только дата без времени
            ]
            
            # Рисуем ячейки
            x_offset = table_x
            for col_idx, (data, width) in enumerate(zip(row_data, col_widths)):
                text_surface = font_row.render(data, True, BLACK)
                # Центрируем текст в ячейке
                text_x = x_offset + (width - text_surface.get_width()) // 2
                screen.blit(text_surface, (text_x, row_y + 8))
                
                # Граница колонки
                pygame.draw.line(screen, BLACK, (x_offset + width, row_y), 
                                (x_offset + width, row_y + row_height), 1)
                x_offset += width
            
            # Нижняя граница строки
            pygame.draw.line(screen, BLACK, (table_x, row_y + row_height), 
                            (table_x + sum(col_widths), row_y + row_height), 1)
    else:
        no_ratings_text = font_row.render("Рейтинг пуст. Будь первым!", True, BLACK)
        screen.blit(no_ratings_text, (WIDTH // 2 - no_ratings_text.get_width() // 2, 200))
    
    # Внешние границы таблицы
    if top_ratings:
        pygame.draw.line(screen, BLACK, (table_x, header_y), (table_x, header_y + row_height * (len(top_ratings) + 1)), 2)
        pygame.draw.line(screen, BLACK, (table_x + sum(col_widths), header_y), 
                        (table_x + sum(col_widths), header_y + row_height * (len(top_ratings) + 1)), 2)
        pygame.draw.line(screen, BLACK, (table_x, header_y), (table_x + sum(col_widths), header_y), 2)
    
    # Кнопка для продолжения
    continue_font = pygame.font.SysFont("Roboto", 24)
    continue_text = continue_font.render("Нажмите SPACE для продолжения...", True, YELLOW)
    screen.blit(continue_text, (WIDTH // 2 - continue_text.get_width() // 2, HEIGHT - 80))
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                show_ratings = False
    
    pygame.display.flip()

while input_active:
    screen.fill(SKY_BLUE)
    
    prompt_text = font_input.render("Введите ваше имя и нажмите ENTER:", True, BLACK)
    screen.blit(prompt_text, (WIDTH // 2 - prompt_text.get_width() // 2, 200))
    
    input_rect = pygame.Rect(WIDTH // 2 - 150, 260, 300, 50)
    pygame.draw.rect(screen, WHITE, input_rect)
    pygame.draw.rect(screen, BLACK, input_rect, 2)
    
    name_surface = font_input.render(player_name, True, BLACK)
    screen.blit(name_surface, (input_rect.x + (input_rect.width - name_surface.get_width()) // 2, input_rect.y + 5))
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                if player_name == "": player_name = "Игрок"
                input_active = False
            elif event.key == pygame.K_BACKSPACE:
                player_name = player_name[:-1]
            else:
                if len(player_name) < 15:
                    player_name += event.unicode
    pygame.display.flip()

# --- ВЫБОР СЛОЖНОСТИ ---
selected_difficulty = None
difficulty_selection_active = True
font_difficulty = pygame.font.SysFont("Roboto", 40)

difficulty_levels = {
    'easy': {'name': 'Легкий', 'gravity': 0.5, 'color': GREEN},
    'normal': {'name': 'Сложный', 'gravity': 0.8, 'color': YELLOW},
    'expert': {'name': 'Супер профи', 'gravity': 1.2, 'color': RED}
}

while difficulty_selection_active:
    screen.fill(SKY_BLUE)
    
    title_text = pygame.font.SysFont("Roboto", 40, bold=True).render("Выберите сложность:", True, BLACK)
    screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 40))
    
    # Кнопка Легкий
    easy_rect = pygame.Rect(WIDTH // 2 - 160, 140, 320, 80)
    # Тень для объема
    shadow_rect = easy_rect.copy()
    shadow_rect.y += 5
    pygame.draw.rect(screen, (0, 100, 0), shadow_rect, border_radius=15)
    # Основная кнопка с закругленными углами
    pygame.draw.rect(screen, GREEN, easy_rect, border_radius=15)
    pygame.draw.rect(screen, (0, 80, 0), easy_rect, 3, border_radius=15)
    # Глянцевый эффект (светлая линия сверху)
    shine_rect = pygame.Rect(easy_rect.x + 10, easy_rect.y + 5, easy_rect.width - 20, 10)
    pygame.draw.rect(screen, (150, 255, 150), shine_rect, border_radius=8)
    easy_text1 = font_difficulty.render("Легкий", True, BLACK)
    screen.blit(easy_text1, (easy_rect.x + (easy_rect.width - easy_text1.get_width()) // 2, easy_rect.y + 15))
    
    # Кнопка Сложный
    normal_rect = pygame.Rect(WIDTH // 2 - 160, 240, 320, 80)
    # Тень для объема
    shadow_rect = normal_rect.copy()
    shadow_rect.y += 5
    pygame.draw.rect(screen, (139, 100, 0), shadow_rect, border_radius=15)
    # Основная кнопка с закругленными углами
    pygame.draw.rect(screen, YELLOW, normal_rect, border_radius=15)
    pygame.draw.rect(screen, (100, 80, 0), normal_rect, 3, border_radius=15)
    # Глянцевый эффект (светлая линия сверху)
    shine_rect = pygame.Rect(normal_rect.x + 10, normal_rect.y + 5, normal_rect.width - 20, 10)
    pygame.draw.rect(screen, (255, 255, 180), shine_rect, border_radius=8)
    normal_text1 = font_difficulty.render("Сложный", True, BLACK)
    screen.blit(normal_text1, (normal_rect.x + (normal_rect.width - normal_text1.get_width()) // 2, normal_rect.y + 15))
    
    # Кнопка Супер профи
    expert_rect = pygame.Rect(WIDTH // 2 - 160, 340, 320, 80)
    # Тень для объема
    shadow_rect = expert_rect.copy()
    shadow_rect.y += 5
    pygame.draw.rect(screen, (100, 0, 0), shadow_rect, border_radius=15)
    # Основная кнопка с закругленными углами
    pygame.draw.rect(screen, RED, expert_rect, border_radius=15)
    pygame.draw.rect(screen, (150, 0, 0), expert_rect, 3, border_radius=15)
    # Глянцевый эффект (светлая линия сверху)
    shine_rect = pygame.Rect(expert_rect.x + 10, expert_rect.y + 5, expert_rect.width - 20, 10)
    pygame.draw.rect(screen, (255, 150, 150), shine_rect, border_radius=8)
    expert_text1 = font_difficulty.render("Супер профи", True, WHITE)
    expert_text2 = font_difficulty.render("Гравитация: 1.2", True, WHITE)
    screen.blit(expert_text1, (expert_rect.x + (expert_rect.width - expert_text1.get_width()) // 2, expert_rect.y + 15))
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            if easy_rect.collidepoint(mouse_pos):
                selected_difficulty = 'easy'
                difficulty_selection_active = False
            elif normal_rect.collidepoint(mouse_pos):
                selected_difficulty = 'normal'
                difficulty_selection_active = False
            elif expert_rect.collidepoint(mouse_pos):
                selected_difficulty = 'expert'
                difficulty_selection_active = False
    
    pygame.display.flip()

# --- ВЫБОР УРОВНЯ ---
selected_level = None
level_selection_active = True
font_level = pygame.font.SysFont("Roboto", 40)

while level_selection_active:
    screen.fill(SKY_BLUE)
    
    title_text = pygame.font.SysFont("Roboto", 40, bold=True).render("Выберите уровень:", True, BLACK)
    screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 100))
    
    # Показываем выбранную сложность
    difficulty_name = difficulty_levels[selected_difficulty]['name']
    difficulty_info = pygame.font.SysFont("Roboto", 40).render(f"Сложность: {difficulty_name}", True, difficulty_levels[selected_difficulty]['color'])
    screen.blit(difficulty_info, (WIDTH // 2 - difficulty_info.get_width() // 2, 30))
    
    # Кнопка уровень 1
    level1_rect = pygame.Rect(WIDTH // 2 - 150, 200, 300, 60)
    pygame.draw.rect(screen, GREEN, level1_rect)
    pygame.draw.rect(screen, BLACK, level1_rect, 3)
    level1_text = font_level.render("Розовое безумие", True, BLACK)
    screen.blit(level1_text, (level1_rect.x + (level1_rect.width - level1_text.get_width()) // 2, level1_rect.y + 12))
    
    # Кнопка уровень 2
    level2_rect = pygame.Rect(WIDTH // 2 - 150, 290, 300, 60)
    pygame.draw.rect(screen, YELLOW, level2_rect)
    pygame.draw.rect(screen, BLACK, level2_rect, 3)
    level2_text = font_level.render("Котовасия", True, BLACK)
    screen.blit(level2_text, (level2_rect.x + (level2_rect.width - level2_text.get_width()) // 2, level2_rect.y + 12))
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            if level1_rect.collidepoint(mouse_pos):
                selected_level = 1
                level_selection_active = False
            elif level2_rect.collidepoint(mouse_pos):
                selected_level = 2
                level_selection_active = False
    
    pygame.display.flip()

# --- ОПРЕДЕЛЕНИЕ УРОВНЕЙ ---
def get_level_data(level):
    if level == 1:
        platforms = [
            pygame.Rect(0, 500, 400, 100),     # 1. Старт
            pygame.Rect(500, 400, 150, 50),    # 2
            pygame.Rect(750, 300, 150, 50),    # 3
            pygame.Rect(1000, 450, 400, 150),  # 4. Остров
            pygame.Rect(1500, 350, 100, 50),   # 5
            pygame.Rect(1750, 350, 100, 50),   # 6
            pygame.Rect(2000, 450, 200, 50),   # 7
            pygame.Rect(2300, 350, 150, 50),   # 8
            pygame.Rect(2600, 250, 150, 50),   # 9
            pygame.Rect(2900, 400, 300, 50),   # 10
            pygame.Rect(3300, 300, 100, 50),   # 11
            pygame.Rect(3550, 300, 100, 50),   # 12
            pygame.Rect(3800, 450, 400, 100),  # 13
            pygame.Rect(4350, 350, 150, 50),   # 14
            pygame.Rect(4650, 250, 100, 50),   # 15
            pygame.Rect(4900, 400, 200, 50),   # 16
            pygame.Rect(5200, 300, 150, 50),   # 17
            pygame.Rect(5500, 450, 800, 150),  # 18. Финал
        ]
        
        checkpoints = [
            pygame.Rect(1100, 410, 30, 40),
            pygame.Rect(3050, 360, 30, 40),
            pygame.Rect(4000, 410, 30, 40),
            pygame.Rect(5550, 410, 30, 40),
        ]
        
        finish = pygame.Rect(6100, 400, 40, 50)
        
        trees = [
            pygame.Rect(150, 450, 30, 50),      # платформа 1
            pygame.Rect(1150, 400, 30, 50),     # платформа 4
            pygame.Rect(2050, 400, 30, 50),     # платформа 7
            pygame.Rect(2950, 350, 30, 50),     # платформа 10
            pygame.Rect(3900, 400, 30, 50),     # платформа 13
            pygame.Rect(5650, 400, 30, 50),     # платформа 18
        ]
        
        coins = [
            pygame.Rect(600, 340, 30, 30),
            pygame.Rect(900, 240, 30, 30),
            pygame.Rect(1200, 390, 30, 30),
            pygame.Rect(1700, 290, 30, 30),
            pygame.Rect(1900, 290, 30, 30),
            pygame.Rect(2100, 390, 30, 30),
            pygame.Rect(2400, 290, 30, 30),
            pygame.Rect(2750, 190, 30, 30),
            pygame.Rect(3100, 340, 30, 30),
            pygame.Rect(3400, 240, 30, 30),
            pygame.Rect(3650, 240, 30, 30),
            pygame.Rect(4000, 390, 30, 30),
            pygame.Rect(4500, 290, 30, 30),
            pygame.Rect(4800, 190, 30, 30),
            pygame.Rect(5050, 340, 30, 30),
            pygame.Rect(5300, 240, 30, 30),
            pygame.Rect(5700, 390, 30, 30),
        ]
    
    else:  # level == 2
        # Уровень 2 - в 2 раза длиннее
        platforms = [
            pygame.Rect(0, 500, 400, 100),     # 1. Старт
            pygame.Rect(500, 400, 150, 50),    # 2
            pygame.Rect(750, 300, 150, 50),    # 3
            pygame.Rect(1000, 450, 400, 150),  # 4. Остров
            pygame.Rect(1500, 350, 100, 50),   # 5
            pygame.Rect(1750, 350, 100, 50),   # 6
            pygame.Rect(2000, 450, 200, 50),   # 7
            pygame.Rect(2300, 350, 150, 50),   # 8
            pygame.Rect(2600, 250, 150, 50),   # 9
            pygame.Rect(2900, 400, 300, 50),   # 10
            pygame.Rect(3300, 300, 100, 50),   # 11
            pygame.Rect(3550, 300, 100, 50),   # 12
            pygame.Rect(3800, 450, 400, 100),  # 13
            pygame.Rect(4350, 350, 150, 50),   # 14
            pygame.Rect(4650, 250, 100, 50),   # 15
            pygame.Rect(4900, 400, 200, 50),   # 16
            pygame.Rect(5200, 300, 150, 50),   # 17
            pygame.Rect(5500, 450, 400, 100),  # 18
            pygame.Rect(6150, 350, 150, 50),   # 19
            pygame.Rect(6450, 300, 150, 50),   # 20
            pygame.Rect(6750, 450, 300, 100),  # 21
            pygame.Rect(7200, 350, 100, 50),   # 22
            pygame.Rect(7500, 350, 100, 50),   # 23
            pygame.Rect(7800, 450, 200, 50),   # 24
            pygame.Rect(8150, 350, 150, 50),   # 25
            pygame.Rect(8500, 250, 150, 50),   # 26
            pygame.Rect(8850, 400, 300, 50),   # 27
            pygame.Rect(9300, 300, 100, 50),   # 28
            pygame.Rect(9550, 300, 100, 50),   # 29
            pygame.Rect(9800, 450, 400, 100),  # 30
            pygame.Rect(10350, 350, 150, 50),  # 31
            pygame.Rect(10650, 250, 100, 50),  # 32
            pygame.Rect(10900, 400, 200, 50),  # 33
            pygame.Rect(11200, 300, 150, 50),  # 34
            pygame.Rect(11500, 450, 800, 150), # 35. Финал
        ]
        
        checkpoints = [
            pygame.Rect(1100, 410, 30, 40),
            pygame.Rect(3050, 360, 30, 40),
            pygame.Rect(4000, 410, 30, 40),
            pygame.Rect(7100, 410, 30, 40),
            pygame.Rect(9050, 360, 30, 40),
            pygame.Rect(10000, 410, 30, 40),
            pygame.Rect(11550, 410, 30, 40),
        ]
        
        finish = pygame.Rect(12200, 400, 40, 50)
        
        trees = [
            pygame.Rect(150, 450, 30, 50),
            pygame.Rect(1150, 400, 30, 50),
            pygame.Rect(2050, 400, 30, 50),
            pygame.Rect(2950, 350, 30, 50),
            pygame.Rect(3900, 400, 30, 50),
            pygame.Rect(5650, 400, 30, 50),
            pygame.Rect(7250, 400, 30, 50),
            pygame.Rect(8250, 350, 30, 50),
            pygame.Rect(9250, 400, 30, 50),
            pygame.Rect(10900, 400, 30, 50),
        ]
        
        coins = [
            pygame.Rect(600, 340, 30, 30),
            pygame.Rect(900, 240, 30, 30),
            pygame.Rect(1200, 390, 30, 30),
            pygame.Rect(1700, 290, 30, 30),
            pygame.Rect(1900, 290, 30, 30),
            pygame.Rect(2100, 390, 30, 30),
            pygame.Rect(2400, 290, 30, 30),
            pygame.Rect(2750, 190, 30, 30),
            pygame.Rect(3100, 340, 30, 30),
            pygame.Rect(3400, 240, 30, 30),
            pygame.Rect(3650, 240, 30, 30),
            pygame.Rect(4000, 390, 30, 30),
            pygame.Rect(4500, 290, 30, 30),
            pygame.Rect(4800, 190, 30, 30),
            pygame.Rect(5050, 340, 30, 30),
            pygame.Rect(5300, 240, 30, 30),
            pygame.Rect(5700, 390, 30, 30),
            pygame.Rect(6300, 290, 30, 30),
            pygame.Rect(6650, 240, 30, 30),
            pygame.Rect(7050, 390, 30, 30),
            pygame.Rect(7400, 290, 30, 30),
            pygame.Rect(7700, 290, 30, 30),
            pygame.Rect(8050, 390, 30, 30),
            pygame.Rect(8350, 290, 30, 30),
            pygame.Rect(8700, 190, 30, 30),
            pygame.Rect(9050, 340, 30, 30),
            pygame.Rect(9400, 240, 30, 30),
            pygame.Rect(9650, 240, 30, 30),
            pygame.Rect(10000, 390, 30, 30),
            pygame.Rect(10500, 290, 30, 30),
            pygame.Rect(10800, 190, 30, 30),
            pygame.Rect(11050, 340, 30, 30),
            pygame.Rect(11300, 240, 30, 30),
            pygame.Rect(11700, 390, 30, 30),
        ]
    
    return platforms, checkpoints, finish, trees, coins

# Загрузка данных выбранного уровня
platforms, checkpoints_objects, finish_flag, trees, cat_coins = get_level_data(selected_level)

# --- ПАРАМЕТРЫ МИРА ---
player_rect = player_image.get_rect(x=50, y=400)
player_vel_y = 0
player_speed = 6
jump_power = -16
gravity = difficulty_levels[selected_difficulty]['gravity']  # Гравитация зависит от сложности

checkpoint = [50, 400]
camera_x = 0
game_won = False
on_ground = False
victory_time = None  # Время начала победы для таймера
last_meow_time = 0  # Для ограничения частоты звука "мяу" в победном танце

# Создаем резервную копию монет для перезагрузки игры
cat_coins_backup = [pygame.Rect(coin.x, coin.y, coin.width, coin.height) for coin in cat_coins]

# Счётчик собранных монет
collected_coins = 0

# Система жизней
lives = 3
game_over = False
game_over_time = None

# Переменная для отслеживания прохождения уровней
total_coins = 0  # Общее количество монет за всю игру
completed_levels = 0  # Количество пройденных уровней

# Выбираем дизайн в зависимости от уровня
if selected_level == 1:
    bg_color = SKY_BLUE
    platform_color = PINK
    platform_top_color = GREEN
else:  # level 2
    bg_color = (70, 130, 180)  # Стальной синий
    platform_color = (100, 200, 255)  # Голубой
    platform_top_color = (0, 200, 100)  # Ярко-зеленый

# Облака (декоративные)
clouds = [
    {'x': 100, 'y': 100, 'width': 80, 'height': 40},
    {'x': 350, 'y': 80, 'width': 100, 'height': 45},
    {'x': 700, 'y': 120, 'width': 90, 'height': 40},
    {'x': 1100, 'y': 60, 'width': 110, 'height': 50},
    {'x': 1600, 'y': 100, 'width': 85, 'height': 40},
    {'x': 2100, 'y': 75, 'width': 95, 'height': 45},
    {'x': 2700, 'y': 110, 'width': 100, 'height': 40},
    {'x': 3200, 'y': 90, 'width': 90, 'height': 45},
    {'x': 3900, 'y': 70, 'width': 105, 'height': 40},
    {'x': 4500, 'y': 100, 'width': 95, 'height': 45},
    {'x': 5200, 'y': 80, 'width': 110, 'height': 40},
]

# Добавляем дополнительные облака для второго уровня
if selected_level == 2:
    clouds.extend([
        {'x': 6100, 'y': 70, 'width': 100, 'height': 45},
        {'x': 6800, 'y': 110, 'width': 90, 'height': 40},
        {'x': 7600, 'y': 80, 'width': 110, 'height': 50},
        {'x': 8300, 'y': 100, 'width': 85, 'height': 40},
        {'x': 9100, 'y': 75, 'width': 95, 'height': 45},
        {'x': 9700, 'y': 110, 'width': 100, 'height': 40},
        {'x': 10400, 'y': 90, 'width': 90, 'height': 45},
        {'x': 11100, 'y': 70, 'width': 105, 'height': 40},
    ])

# --- ИГРОВОЙ ЦИКЛ ---
clock = pygame.time.Clock()
run = True

while run:
    screen.fill(bg_color)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        # Обработка нажатия кнопки "Начать заново" (только если не используется автоматический таймер)
        if game_won and victory_time is not None and (pygame.time.get_ticks() - victory_time) / 1000.0 < 5:
            # Таймер активен, события обрабатываются в секции рисования
            pass
        elif game_over and event.type == pygame.KEYDOWN:
            # Если игра окончена, можно нажать SPACE для перезагрузки
            if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                game_over = False
                game_over_time = None
                lives = 3
                player_rect = player_image.get_rect(x=50, y=400)
                player_vel_y = 0
                checkpoint = [50, 400]
                camera_x = 0
                cat_coins = [pygame.Rect(coin.x, coin.y, coin.width, coin.height) for coin in cat_coins_backup]
                collected_coins = 0
                total_coins = 0
                completed_levels = 0
        elif game_won and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                # Перезагрузка игры (обычный перезапуск того же уровня)
                game_won = False
                victory_time = None
                lives = 3
                player_rect = player_image.get_rect(x=50, y=400)
                player_vel_y = 0
                checkpoint = [50, 400]
                camera_x = 0
                # Восстанавливаем монеты и сбрасываем счётчик
                cat_coins = [pygame.Rect(coin.x, coin.y, coin.width, coin.height) for coin in cat_coins_backup]
                collected_coins = 0

    # 1. Управление
    if not game_won and not game_over:
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player_rect.x > 0: 
            player_rect.x -= player_speed
        if keys[pygame.K_RIGHT]: 
            player_rect.x += player_speed
        if (keys[pygame.K_SPACE] or keys[pygame.K_UP]) and on_ground:
            player_vel_y = jump_power
    elif game_won:
        # Победный танец
        if on_ground:
            player_vel_y = -12
            if meow_sound and pygame.time.get_ticks() - last_meow_time > 500:
                meow_sound.play()
                last_meow_time = pygame.time.get_ticks()

    # 2. Физика
    player_vel_y += gravity
    player_rect.y += player_vel_y

    # 3. Столкновения с платформами
    on_ground = False
    for plat in platforms:
        if player_rect.colliderect(plat):
            if player_vel_y > 0 and player_rect.bottom <= plat.top + player_vel_y + 1:
                player_rect.bottom = plat.top
                player_vel_y = 0
                on_ground = True

    # 3.5 Столкновения с деревьями (можно прыгать на них, но нельзя ходить сквозь них)
    for tree in trees:
        if player_rect.colliderect(tree):
            # Столкновение сверху - можно прыгать на дерево и стоять на нём
            if player_vel_y > 0 and player_rect.bottom <= tree.top + player_vel_y + 5:
                player_rect.bottom = tree.top
                player_vel_y = 0
                on_ground = True
            # Столкновение слева
            elif player_rect.right > tree.left and player_rect.right <= tree.left + 10:
                player_rect.right = tree.left
            # Столкновение справа
            elif player_rect.left < tree.right and player_rect.left >= tree.right - 10:
                player_rect.left = tree.right

    # 4. Работа чекпоинтов
    for cp in checkpoints_objects:
        if player_rect.colliderect(cp):
            checkpoint = [cp.x, cp.y - 10]

    # 4.5 Сбор кошачьих монет
    coins_to_remove = []
    for i, coin in enumerate(cat_coins):
        if player_rect.colliderect(coin):
            coins_to_remove.append(i)
            collected_coins += 1
    
    # Удаляем собранные монеты (в обратном порядке, чтобы не нарушить индексы)
    for i in reversed(coins_to_remove):
        cat_coins.pop(i)

    # 5. Проверка победы
    if player_rect.colliderect(finish_flag) and not game_won:
        game_won = True
        victory_time = pygame.time.get_ticks()  # Запускаем таймер победы
        total_coins += collected_coins  # Добавляем монеты к общему счету
        completed_levels += 1  # Увеличиваем счетчик пройденных уровней

    # 6. Падение в бездну
    if player_rect.y > HEIGHT and not game_over:
        if meow_sound: meow_sound.play()
        lives -= 1
        if lives <= 0:
            game_over = True
            game_over_time = pygame.time.get_ticks()
        else:
            # Возвращаем игрока на чекпоинт
            player_rect.x, player_rect.y = checkpoint[0], checkpoint[1]
            player_vel_y = 0
            # Возвращаем камеру
            camera_x = max(0, player_rect.x - WIDTH // 2)

    # 7. Движение камеры (плавное слежение)
    if not game_won:
        camera_x = max(0, player_rect.x - WIDTH // 2)

    # --- 8. ОТРИСОВКА ---
    # Рисуем облака (прозрачные)
    for cloud in clouds:
        cloud_surface = pygame.Surface((cloud['width'], cloud['height']), pygame.SRCALPHA)
        # Рисуем облако как 3 круга
        pygame.draw.circle(cloud_surface, (255, 255, 255, 150), (cloud['width'] // 4, cloud['height'] // 2), cloud['height'] // 2)
        pygame.draw.circle(cloud_surface, (255, 255, 255, 150), (cloud['width'] // 2, cloud['height'] // 2), cloud['height'] // 2 + 5)
        pygame.draw.circle(cloud_surface, (255, 255, 255, 150), (3 * cloud['width'] // 4, cloud['height'] // 2), cloud['height'] // 2)
        rel_x = cloud['x'] - camera_x
        screen.blit(cloud_surface, (rel_x, cloud['y']))
    
    # Рисуем платформы
    for plat in platforms:
        rel_x = plat.x - camera_x
        pygame.draw.rect(screen, platform_color, (rel_x, plat.y, plat.width, plat.height))
        pygame.draw.rect(screen, platform_top_color, (rel_x, plat.y, plat.width, 10))
    
    # Рисуем деревья
    for tree in trees:
        rel_x = tree.x - camera_x
        # Ствол дерева (коричневый прямоугольник)
        pygame.draw.rect(screen, (101, 50, 15), (rel_x, tree.y, tree.width, tree.height))
        # Крона дерева (зеленый треугольник)
        triangle_points = [
            (rel_x + tree.width // 2, tree.y - 25),
            (rel_x - 10, tree.y),
            (rel_x + tree.width + 10, tree.y)
        ]
        pygame.draw.polygon(screen, (0, 100, 0), triangle_points)
    
    # Рисуем кошачьи монеты
    for coin in cat_coins:
        rel_x = coin.x - camera_x
        if cat_head_image:
            screen.blit(cat_head_image, (rel_x, coin.y))
        else:
            pygame.draw.circle(screen, (255, 150, 100), (rel_x + 15, coin.y + 15), 15)
    
    # Рисуем чекпоинты
    for cp in checkpoints_objects:
        pygame.draw.rect(screen, YELLOW, (cp.x - camera_x, cp.y, cp.width, cp.height))
        pygame.draw.rect(screen, BLACK, (cp.x - camera_x, cp.y, cp.width, cp.height), 2)

    # Рисуем финишный флаг
    pygame.draw.rect(screen, RED, (finish_flag.x - camera_x, finish_flag.y, finish_flag.width, finish_flag.height))
    pygame.draw.rect(screen, WHITE, (finish_flag.x - camera_x, finish_flag.y, 5, 50))

    # Рисуем игрока
    screen.blit(player_image, (player_rect.x - camera_x, player_rect.y))

    # Счётчик собранных монет в правом верхнем углу
    font_counter = pygame.font.SysFont("Roboto", 40, bold=True)
    coins_text = f"Монет: {total_coins + collected_coins}"
    coins_surface = font_counter.render(coins_text, True, YELLOW)
    screen.blit(coins_surface, (WIDTH - coins_surface.get_width() - 10, 10))

    # Счётчик жизней в левом верхнем углу
    lives_text = f"Жизни: {lives}"
    lives_surface = font_counter.render(lives_text, True, RED)
    screen.blit(lives_surface, (10, 10))
    
    # Счётчик уровней в центре сверху
    level_text = f"Уровень {selected_level} (Уровней пройдено: {completed_levels})"
    level_surface = pygame.font.SysFont("Roboto", 24).render(level_text, True, BLACK)
    screen.blit(level_surface, (WIDTH // 2 - level_surface.get_width() // 2, 10))

    # Текст победы
    if game_over:
        # Полупрозрачный фон
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        # Сообщение о поражении
        font_lose = pygame.font.SysFont("Roboto", 40, bold=True)
        lose_message = f"ИГРА ОКОНЧЕНА! {player_name} потерял все жизни."
        text_surface = font_lose.render(lose_message, True, RED)
        text_rect = text_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 80))
        screen.blit(text_surface, text_rect)
        
        # Количество собранных монет и уровней
        font_info = pygame.font.SysFont("Roboto", 32)
        total_info = f"Всего монет: {total_coins + collected_coins} | Уровней: {completed_levels}"
        total_surface = font_info.render(total_info, True, YELLOW)
        total_rect = total_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
        screen.blit(total_surface, total_rect)
        
        # Кнопка для перезагрузки
        font_button = pygame.font.SysFont("Roboto", 28)
        restart_text = "Нажмите SPACE для перезагрузки"
        restart_surface = font_button.render(restart_text, True, WHITE)
        restart_rect = restart_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 60))
        pygame.draw.rect(screen, RED, restart_rect.inflate(20, 20), 3)
        screen.blit(restart_surface, restart_rect)
        
        # Сохраняем результат при первом отображении Game Over
        if game_over_time is None or (pygame.time.get_ticks() - game_over_time) < 1000:
            # Сохраняем результат только один раз
            if game_over_time is not None and (pygame.time.get_ticks() - game_over_time) > 100 and game_over_time != -1:
                save_rating(player_name, total_coins + collected_coins, completed_levels)
                game_over_time = -1  # Помечаем, что сохранили

    # Текст победы
    if game_won:
        # Полупрозрачный фон
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        # Сообщение о победе
        font_win = pygame.font.SysFont("Roboto", 40, bold=True)
        win_message = f"УРА! МЯУ! Молодец, {player_name}!"
        text_surface = font_win.render(win_message, True, YELLOW)
        text_rect = text_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50))
        screen.blit(text_surface, text_rect)
        
        # Проверяем время прошедшее с момента победы
        if victory_time is not None:
            elapsed_time = (pygame.time.get_ticks() - victory_time) / 1000.0
            remaining_time = max(0, 5 - elapsed_time)
            
            if remaining_time > 0:
                # Показываем таймер
                font_button = pygame.font.SysFont("Roboto", 40)
                timer_text = f"Выбор уровня через {remaining_time:.1f} сек..."
                timer_surface = font_button.render(timer_text, True, WHITE)
                timer_rect = timer_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50))
                pygame.draw.rect(screen, RED, timer_rect.inflate(20, 20), 3)
                screen.blit(timer_surface, timer_rect)
            else:
                # 5 секунд прошло - показываем меню выбора уровней
                # Рисуем меню поверх экрана
                menu_y = HEIGHT // 2 - 80
                
                title_font = pygame.font.SysFont("Roboto", 40, bold=True)
                title_text = title_font.render("Выберите уровень:", True, WHITE)
                screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, menu_y))
                
                # Кнопка уровень 1
                level1_rect = pygame.Rect(WIDTH // 2 - 150, menu_y + 80, 300, 60)
                pygame.draw.rect(screen, GREEN, level1_rect)
                pygame.draw.rect(screen, WHITE, level1_rect, 3)
                level1_text = font_button.render("розовое безумие", True, BLACK)
                screen.blit(level1_text, (level1_rect.x + (level1_rect.width - level1_text.get_width()) // 2, level1_rect.y + 12))
                
                # Кнопка уровень 2
                level2_rect = pygame.Rect(WIDTH // 2 - 150, menu_y + 150, 300, 60)
                pygame.draw.rect(screen, YELLOW, level2_rect)
                pygame.draw.rect(screen, WHITE, level2_rect, 3)
                level2_text = font_button.render("Котовасия", True, BLACK)
                screen.blit(level2_text, (level2_rect.x + (level2_rect.width - level2_text.get_width()) // 2, level2_rect.y + 12))
                
                # Проверяем клик мыши на кнопки
                for event in pygame.event.get():
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        mouse_pos = event.pos
                        if level1_rect.collidepoint(mouse_pos):
                            # Загружаем уровень 1
                            platforms, checkpoints_objects, finish_flag, trees, cat_coins = get_level_data(1)
                            bg_color = SKY_BLUE
                            platform_color = PINK
                            platform_top_color = GREEN
                            game_won = False
                            victory_time = None
                            player_rect = player_image.get_rect(x=50, y=400)
                            player_vel_y = 0
                            checkpoint = [50, 400]
                            camera_x = 0
                            cat_coins_backup = [pygame.Rect(coin.x, coin.y, coin.width, coin.height) for coin in cat_coins]
                            collected_coins = 0
                            total_coins = 0
                            completed_levels = 0
                            selected_level = 1
                        elif level2_rect.collidepoint(mouse_pos):
                            # Загружаем уровень 2
                            platforms, checkpoints_objects, finish_flag, trees, cat_coins = get_level_data(2)
                            bg_color = (70, 130, 180)
                            platform_color = (100, 200, 255)
                            platform_top_color = (0, 200, 100)
                            game_won = False
                            victory_time = None
                            player_rect = player_image.get_rect(x=50, y=400)
                            player_vel_y = 0
                            checkpoint = [50, 400]
                            camera_x = 0
                            cat_coins_backup = [pygame.Rect(coin.x, coin.y, coin.width, coin.height) for coin in cat_coins]
                            # total_coins передаётся на второй уровень, collected_coins начинает отсчёт заново
                            collected_coins = 0
                            selected_level = 2

    pygame.display.flip()
    clock.tick(60)

pygame.quit()