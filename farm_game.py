import os
import random
import sys
import pygame

BASE_DIR = os.path.dirname(__file__)
ASSET_DIR = os.path.join(BASE_DIR, 'assets')
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 60

GRID_WIDTH = 10
GRID_HEIGHT = 8
TILE_W = 96
TILE_H = 48
CENTER_X = 400
CENTER_Y = 80

MARKET_PRICES = {'water': 2, 'seeds': 4, 'fertilizer': 10}

ASSETS = {
    'grass': os.path.join(ASSET_DIR, 'tile_grass.png'),
    'dirt': os.path.join(ASSET_DIR, 'tile_dirt.png'),
    'seedling': os.path.join(ASSET_DIR, 'crop_seedling.png'),
    'growing': os.path.join(ASSET_DIR, 'crop_growing.png'),
    'ready': os.path.join(ASSET_DIR, 'crop_ready.png'),
    'market': os.path.join(ASSET_DIR, 'market.png'),
    'inventory': os.path.join(ASSET_DIR, 'inventory.png'),
    'water': os.path.join(ASSET_DIR, 'water.png'),
    'seed': os.path.join(ASSET_DIR, 'seed.png'),
    'fertilizer': os.path.join(ASSET_DIR, 'fertilizer.png'),
}

TOOLS = [
    {'name': 'till', 'label': 'Till (1)'},
    {'name': 'plant', 'label': 'Plant (2)'},
    {'name': 'water', 'label': 'Water (3)'},
    {'name': 'harvest', 'label': 'Harvest (4)'},
    {'name': 'fertilize', 'label': 'Fertilize (5)'}
]


class Button:
    def __init__(self, rect, label, action=None):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.action = action

    def draw(self, surface, font, active=False):
        color = (66, 135, 245) if active else (255, 255, 255)
        border = (41, 90, 165)
        pygame.draw.rect(surface, (255, 255, 255, 220), self.rect, border_radius=14)
        pygame.draw.rect(surface, border, self.rect, 2, border_radius=14)
        text = font.render(self.label, True, color)
        surface.blit(text, text.get_rect(center=self.rect.center))

    def clicked(self, pos):
        return self.rect.collidepoint(pos)


def iso_to_screen(x, y):
    screen_x = (x - y) * (TILE_W / 2) + CENTER_X
    screen_y = (x + y) * (TILE_H / 2) + CENTER_Y
    return int(screen_x), int(screen_y)


def screen_to_iso(mx, my):
    dx = mx - CENTER_X
    dy = my - CENTER_Y
    x = int(round((dy / (TILE_H / 2) + dx / (TILE_W / 2)) / 2))
    y = int(round((dy / (TILE_H / 2) - dx / (TILE_W / 2)) / 2))
    return x, y


def load_assets():
    loaded = {}
    for key, path in ASSETS.items():
        loaded[key] = pygame.image.load(path).convert_alpha()
    return loaded


def create_grid():
    return [
        [
            {
                'tilled': False,
                'planted': False,
                'stage': 0,
                'watered': False,
            }
            for _ in range(GRID_WIDTH)
        ]
        for _ in range(GRID_HEIGHT)
    ]


def clamp(value, minimum, maximum):
    return max(minimum, min(value, maximum))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption('Isometric Farm Game')
    clock = pygame.time.Clock()
    font = pygame.font.SysFont('Arial', 18)
    small_font = pygame.font.SysFont('Arial', 16)
    title_font = pygame.font.SysFont('Arial', 22, bold=True)

    assets = load_assets()
    grid = create_grid()

    state = {
        'coins': 20,
        'water': 3,
        'seeds': 5,
        'fertilizer': 0,
        'harvest': 0,
        'tool': 'till',
        'rain': False,
        'last_rain': 0,
        'rain_duration': 0,
        'last_growth': 0,
    }

    tool_buttons = []
    for index, tool in enumerate(TOOLS):
        rect = (900, 430 + index * 42, 340, 38)
        tool_buttons.append(Button(rect, tool['label'], action=tool['name']))

    market_buttons = [
        Button((930, 80 + i * 46, 290, 38), f'Buy {name.title()} {price}¢', action=key)
        for i, (key, name, price) in enumerate(
            [('water', 'water', MARKET_PRICES['water']),
             ('seeds', 'seeds', MARKET_PRICES['seeds']),
             ('fertilizer', 'fertilizer', MARKET_PRICES['fertilizer'])]
        )
    ]

    running = True
    while running:
        dt = clock.tick(FPS)
        now = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                if mx > 880:
                    for button in market_buttons:
                        if button.clicked((mx, my)):
                            item = button.action
                            price = MARKET_PRICES[item]
                            if state['coins'] >= price:
                                state[item] += 1
                                state['coins'] -= price
                            break
                    for button in tool_buttons:
                        if button.clicked((mx, my)):
                            state['tool'] = button.action
                            break
                else:
                    gx, gy = screen_to_iso(mx, my)
                    if 0 <= gx < GRID_WIDTH and 0 <= gy < GRID_HEIGHT:
                        cell = grid[gy][gx]
                        if state['tool'] == 'till':
                            cell['tilled'] = True
                            cell['planted'] = False
                            cell['stage'] = 0
                            cell['watered'] = False
                        elif state['tool'] == 'plant' and cell['tilled'] and not cell['planted'] and state['seeds'] > 0:
                            cell['planted'] = True
                            cell['stage'] = 1
                            cell['watered'] = False
                            state['seeds'] -= 1
                        elif state['tool'] == 'water' and cell['planted'] and state['water'] > 0:
                            cell['watered'] = True
                            state['water'] -= 1
                        elif state['tool'] == 'fertilize' and cell['planted'] and state['fertilizer'] > 0:
                            cell['stage'] = clamp(cell['stage'] + 1, 1, 4)
                            state['fertilizer'] -= 1
                        elif state['tool'] == 'harvest' and cell['planted'] and cell['stage'] >= 4:
                            cell['tilled'] = False
                            cell['planted'] = False
                            cell['stage'] = 0
                            cell['watered'] = False
                            state['coins'] += 8
                            state['harvest'] += 1

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    state['tool'] = 'till'
                elif event.key == pygame.K_2:
                    state['tool'] = 'plant'
                elif event.key == pygame.K_3:
                    state['tool'] = 'water'
                elif event.key == pygame.K_4:
                    state['tool'] = 'harvest'
                elif event.key == pygame.K_5:
                    state['tool'] = 'fertilize'

        if now - state['last_growth'] > 2200:
            state['last_growth'] = now
            for row in grid:
                for cell in row:
                    if cell['planted']:
                        speed = 1.5 if cell['watered'] or state['rain'] else 1.0
                        if random.random() < 0.32 * speed:
                            cell['stage'] = clamp(cell['stage'] + 1, 1, 4)
                        cell['watered'] = False

        if not state['rain'] and now - state['last_rain'] > 8000 and random.random() < 0.18:
            state['rain'] = True
            state['rain_duration'] = now
            state['last_rain'] = now
        elif state['rain'] and now - state['rain_duration'] > 5200:
            state['rain'] = False

        screen.fill((130, 200, 255))
        pygame.draw.rect(screen, (128, 190, 114), (0, WINDOW_HEIGHT // 2, WINDOW_WIDTH, WINDOW_HEIGHT // 2))

        for gy in range(GRID_HEIGHT):
            for gx in range(GRID_WIDTH):
                cell = grid[gy][gx]
                sx, sy = iso_to_screen(gx, gy)
                screen.blit(assets['grass'], (sx - TILE_W // 2, sy - TILE_H // 2))
                if cell['tilled']:
                    screen.blit(assets['dirt'], (sx - TILE_W // 2, sy - TILE_H // 2))
                if cell['planted']:
                    sprite = assets['seedling'] if cell['stage'] < 2 else assets['growing'] if cell['stage'] < 4 else assets['ready']
                    screen.blit(sprite, (sx - sprite.get_width() // 2, sy - sprite.get_height() + 12))
                pygame.draw.polygon(screen, (0, 0, 0, 40), [
                    (sx, sy - TILE_H // 2),
                    (sx + TILE_W // 2, sy),
                    (sx, sy + TILE_H // 2),
                    (sx - TILE_W // 2, sy),
                ], 1)

        pygame.draw.rect(screen, (255, 255, 255, 240), (880, 16, 380, 280), border_radius=24)
        pygame.draw.rect(screen, (170, 180, 220), (930, 60, 290, 90), border_radius=18)
        screen.blit(assets['market'], (900, 72))
        screen.blit(title_font.render('Market', True, (25, 40, 90)), (935, 66))
        for i, button in enumerate(market_buttons):
            button.draw(screen, small_font)
            label = small_font.render(f'Price: {MARKET_PRICES[button.action]}¢', True, (35, 60, 95))
            screen.blit(label, (button.rect.left + 8, button.rect.bottom - 20))

        pygame.draw.rect(screen, (255, 255, 255, 240), (880, 306, 380, 240), border_radius=24)
        pygame.draw.rect(screen, (190, 220, 255), (930, 340, 290, 40), border_radius=14)
        screen.blit(assets['inventory'], (900, 346))
        screen.blit(title_font.render('Inventory', True, (20, 40, 90)), (935, 344))

        inventory_texts = [
            f'Coins: {state["coins"]}¢',
            f'Water: {state["water"]}',
            f'Seeds: {state["seeds"]}',
            f'Fertilizer: {state["fertilizer"]}',
            f'Harvest: {state["harvest"]}',
            f'Weather: {'Raining' if state['rain'] else 'Dry'}',
        ]
        for i, text in enumerate(inventory_texts):
            screen.blit(small_font.render(text, True, (30, 40, 60)), (900, 390 + i * 24))

        pygame.draw.rect(screen, (245, 248, 255), (880, 560, 380, 140), border_radius=22)
        screen.blit(title_font.render('Tools', True, (25, 45, 80)), (900, 568))
        for button in tool_buttons:
            button.draw(screen, small_font, active=(state['tool'] == button.action))

        tip = 'Click tiles to use the selected tool. Buy water from the market when needed.'
        screen.blit(small_font.render(tip, True, (40, 40, 60)), (24, WINDOW_HEIGHT - 34))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()
