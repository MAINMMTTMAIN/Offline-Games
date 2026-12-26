import pygame

from main import ACCENT_COLOR, BG_COLOR, PANEL_COLOR, TEXT_COLOR, resource_path
from persian_utils import reshape_persian

DIM = (173, 182, 213)
GOLD = (255, 215, 90)


class Menu:
    def __init__(self, screen):
        self.screen = screen
        self.panel = pygame.Surface((960, 600))
        self.fonts = {size: pygame.font.Font(resource_path("Vazirmatn-VariableFont_wght.ttf"), size)
                      for size in (17, 20, 25, 35)}

    def text(self, x, y, label, size=20, color=TEXT_COLOR, target=None):
        image = self.fonts[size].render(label, True, color)
        (target or self.panel).blit(image, image.get_rect(center=(x, y)))

    def button(self, x, y, width, label, color=ACCENT_COLOR, selected=False):
        box = pygame.Rect(x-width//2, y-24, width, 48)
        pygame.draw.rect(self.panel, color if selected else PANEL_COLOR, box, border_radius=10)
        pygame.draw.rect(self.panel, color, box, 2, border_radius=10)
        self.text(x, y, label, 20, BG_COLOR if selected else color)

    def click(self, app, pos):
        w, h = self.screen.get_size()
        scale = min(w/960, h/600)
        x, y = (pos[0] - w/2)/scale + 480, (pos[1] - h/2)/scale + 300
        if abs(x-733) <= 164 and abs(y-532) <= 24:
            app.key(pygame.K_c)
        elif 45 <= x <= 493:
            if abs(y-138) <= 24 and not app.game and (x > 269) != app.selection:
                app.key(pygame.K_g)
            elif abs(y-202) <= 23 and not app.game:
                app.key(pygame.K_d if app.solo and x > 269 else pygame.K_m)
            elif abs(y-267) <= 30:
                app.key(pygame.K_1)
            elif abs(y-341) <= 30:
                app.key(pygame.K_2)
            elif abs(y-464) <= 24:
                app.key(pygame.K_SPACE)

    def draw(self, app):
        if app.game and not app.paused:
            if not app.selection and app.game.state == "START":
                prompt = "Start on phone or press SPACE" if any(app.seats) else "Press SPACE to Start"
                p1 = app.device(0) if app.seats[0] else "Arrow keys"
                p2 = app.device(1) if app.seats[1] else ("Computer" if app.solo else "WASD")
                app.game.draw((prompt, p1, p2))
            else:
                app.game.draw()
            width, height = self.screen.get_size()
            self.text(width//2, 22, "F1   Phones & pause     /     Esc   Menu", 17, DIM, self.screen)
            for i in range(2):
                side = i if app.selection else 1-i
                self.text(width*(1+2*side)//4, height-23, "P%d   %s" % (i+1, app.device(i)),
                          17, app.colors[i], self.screen)
            return

        self.panel.fill(BG_COLOR)
        self.text(269, 48, "Paused" if app.paused else "Python Offline Arcade", 35)
        sub = "G   /   Switch game"
        if app.game:
            if app.selection:
                sub = f"P1   {app.game.score1}   :   {app.game.score2}   P2"
            else:
                wins = app.session.scores
                sub = f"Session wins     P1   {wins['player1']}   :   {wins['player2']}   P2"
        self.text(269, 97, sub, 17, DIM)
        for i, title in enumerate(app.games):
            self.button(154+230*i, 138, 218, title, ACCENT_COLOR, i == app.selection)
        mode = "P1 vs bot" if app.solo else "Two players"
        if not app.game and (app.solo or app.available(1)):
            mode = "M   " + mode
        if app.solo:
            mode += ("     /     D   " if not app.game else "     /     ") + app.level.title()
        self.text(269, 202, mode, 25)
        for i in range(2):
            y = 267 + i*74
            color = app.colors[i]
            pygame.draw.rect(self.panel, PANEL_COLOR, (45, y-30, 448, 60), border_radius=10)
            self.text(84, y, "P%d" % (i+1), 20, color)
            label = "Bot" if i and app.solo else reshape_persian(app.names[i])
            while self.fonts[17].size(label)[0] > 145:
                label = label[:-2] + "…"
            self.text(196, y, label, 17)
            self.text(380, y, app.device(i), 17, color)
        self.text(269, 401, "1 / 2   Lock or open a keyboard seat", 17, DIM)
        self.button(269, 464, 448, "Space   " + ("Resume" if app.game else "Play"), selected=True)
        if app.game:
            self.text(269, 540, "Esc   Back to menu", 17, DIM)
        elif app.link.child:
            self.text(269, 540, "Esc   Stop phone play", 17, DIM)
        else:
            self.text(269, 540, "N   Player setup     /     Esc   Exit", 17, DIM)

        pygame.draw.rect(self.panel, PANEL_COLOR, (534, 26, 398, 548), border_radius=20)
        self.text(733, 68, "Phone controls", 25, ACCENT_COLOR)
        link = app.link
        if link.qr:
            status = ", ".join("Phone " + d[1:] for d in sorted(app.connected))
            if any(d and d not in app.connected for d in app.seats):
                status = "Reconnecting..."
            else:
                status = "Paired   " + status if status else "Waiting for phones"
            self.text(733, 112, status, 20, GOLD)
            pygame.draw.rect(self.panel, "white", (585, 141, 296, 296), border_radius=8)
            self.panel.blit(pygame.transform.scale(link.qr, (280, 280)), (593, 149))
            hint = "Loopback test only" if link.bind == "127.0.0.1" else "Scan with camera, open in browser"
            self.text(733, 458, hint, 17)
            self.text(733, 486, "Room   " + link.code, 17, DIM)
        else:
            if link.error:
                self.text(733, 150, "Host unavailable", 25, GOLD)
                self.text(733, 195, "Check Node, SDK and Wi-Fi address.", 17)
            elif link.child:
                self.text(733, 173, "Connecting...", 25, GOLD)
            else:
                self.text(733, 160, "Pair up to two phones", 25)
                self.text(733, 203, "No account or app needed", 17, DIM)
            self.text(733, 282, "Controller+ on this computer", 20)
            self.text(733, 317, "Local HTTP + WebSocket only", 17, DIM)
            self.text(733, 365, "Use only on trusted Wi-Fi.", 17, DIM)
            if link.bind == "127.0.0.1":
                self.text(733, 436, "Loopback test only", 20, GOLD)
                self.text(733, 471, "Use --bind with your Wi-Fi IP for phones.", 17)
            else:
                self.text(733, 450, "Connect phones to the same Wi-Fi.", 17)
        action = "Retry" if link.error else "Connect phones"
        if link.child:
            action = "Disconnect all" if app.connected or any(app.seats) else "Cancel"
        self.button(733, 532, 328, "C   " + action)
        w, h = self.screen.get_size()
        scale = min(w/960, h/600)
        panel = pygame.transform.smoothscale(self.panel, (round(960*scale), round(600*scale)))
        self.screen.fill(BG_COLOR)
        self.screen.blit(panel, panel.get_rect(center=(w//2, h//2)))
