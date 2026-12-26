"""Optional local phone controls for Snake Duel and Pong. See README.md."""
import argparse
from pathlib import Path

import pygame

from phone.link import Link, local_ip

GAMES = ("Snake Duel", "Pong")
COLORS = (("#32ff32", "#3296ff"), ("#00ffff", "#ff00ff"))
LEVELS = ("low", "medium", "hard")
DIRECTIONS = ((0, -1), (0, 1), (-1, 0), (1, 0))


def phone(device):
    return "Phone " + device[1:]


class Arcade:
    games = GAMES

    @property
    def colors(self):
        return COLORS[self.selection]

    def __init__(self, screen, link):
        from main import GameSession
        self.session = GameSession()
        self.screen = screen
        self.link = link
        self.selection = 0
        self.solo = True
        self.level = "medium"
        self.names = ["Player 1", "Player 2"]
        self.game = None
        self.paused = False
        self.running = True
        self.seats = [None, None]
        self.keyboard = [False, False]
        self.connected = set()
        self.held = {}
        self.views = {}
        self.version = 0

    def phase(self):
        if not self.game:
            return "Choose a game"
        if self.paused:
            return "Paused"
        if self.game.state in ("GUIDE", "START"):
            return "Ready"
        if self.game.state == "GAME_OVER":
            return "Game over"
        return "Playing"

    def device(self, seat):
        if seat == 1 and self.solo:
            return "Bot / " + self.level.title()
        owner = self.seats[seat]
        if owner:
            return phone(owner) + ("" if owner in self.connected else " reconnecting")
        if self.keyboard[seat]:
            return "Keyboard"
        return "Open / keyboard"

    def available(self, seat):
        return not (self.seats[seat] or self.keyboard[seat] or (seat == 1 and self.solo))

    def options(self, device):
        # The same list drives the phone UI and authorizes its menu events.
        if device not in self.seats:
            return {"p" + str(i+1): "Join P" + str(i+1) for i in range(2) if self.available(i)}
        if not self.game:
            buttons = {"play": "Play " + GAMES[self.selection],
                       "game": "Choose " + GAMES[1-self.selection]}
            if self.solo:
                buttons.update(mode="Two players", level="Bot: " + self.level.title())
            elif self.available(1):
                buttons["mode"] = "Play vs bot"
            buttons["release"] = "Release seat"
            return buttons
        if self.paused:
            return {"resume": "Resume", "back": "Back to menu"}
        if self.phase() == "Playing":
            return {"pause": "Pause"}
        return {"start": "Rematch" if self.phase() == "Game over" else "Start",
                "back": "Back to menu"}

    def send_views(self):
        for device in self.connected:
            seat = self.seats.index(device) if device in self.seats else None
            view = dict(kind="arcade", game=GAMES[self.selection], phase=self.phase(),
                        phone=phone(device), seat=seat, colors=COLORS[self.selection],
                        players=[self.device(0), self.device(1)], options=self.options(device))
            if self.views.get(device, (None,))[0] != view:
                self.version += 1
                self.views[device] = (view, self.version)
                self.link.view(device, dict(view, version=self.version))

    def pause(self, paused):
        self.paused = paused
        self.held.clear()
        if self.game and not self.selection:
            if paused:
                self.game.next_dir1, self.game.next_dir2 = self.game.dir1, self.game.dir2
            self.game.last_move_time = pygame.time.get_ticks()

    def action(self, action, device=None):
        if action in ("p1", "p2"):
            self.seats[int(action[1])-1] = device
        elif action == "release":
            self.seats[self.seats.index(device)] = None
        elif action == "game":
            self.selection = 1 - self.selection
        elif action == "level":
            self.level = LEVELS[(LEVELS.index(self.level)+1) % len(LEVELS)]
        elif action == "mode":
            self.solo = not self.solo
        elif action == "play":
            from games.pong.game import Pong
            from games.snake_duel.game import SnakeDuel
            self.session.is_single_player = self.solo
            self.session.bot_difficulty = "easy" if self.selection and self.level == "low" else self.level
            self.session.player1_name = self.names[0]
            self.session.player2_name = "Bot" if self.solo else self.names[1]
            self.game = (SnakeDuel, Pong)[self.selection](self.screen, self.session)
            self.lobby_keys = self.keyboard.copy()
            for i in range(2):
                if self.available(i):
                    self.keyboard[i] = True
        elif action == "start":
            if self.game.state == "GAME_OVER":
                self.game.reset_game()
            self.game.state = "PLAY" if self.selection else "PLAYING"
            self.pause(False)
        elif action == "back":
            self.game = None
            self.keyboard = self.lobby_keys
            self.pause(False)
        elif action in ("pause", "resume"):
            self.pause(action == "pause")

    def message(self, msg):
        device, kind = msg["id"], msg["type"]
        if kind == "join":
            self.connected.add(device)
            self.views.pop(device, None)
        elif kind in ("leave", "removed"):
            self.connected.discard(device)
            self.views.pop(device, None)
            self.held.pop(device, None)
            if device in self.seats:
                if self.phase() == "Playing":
                    self.pause(True)
                if kind == "removed":
                    self.seats[self.seats.index(device)] = None
        elif device in self.connected:
            if kind == "menu" and self.views.get(device, (None, None))[1] == msg["version"]:
                if msg["action"] in self.options(device):
                    self.views.pop(device)
                    self.action(msg["action"], device)
            elif kind == "pad" and device in self.seats and self.phase() == "Playing":
                old = self.held.get(device, (False,) * 4)
                self.held[device] = msg["keys"]
                if not self.selection:
                    for key, direction in enumerate(DIRECTIONS):
                        if msg["keys"][key] and not old[key]:
                            self.game.turn(self.seats.index(device)+1, direction)

    def disconnect(self):
        if self.phase() == "Playing":
            self.pause(True)
        self.link.close()
        self.seats = [None, None]
        self.connected.clear()
        self.held.clear()
        self.views.clear()

    def key(self, key):
        if key == pygame.K_ESCAPE:
            if self.game:
                self.action("back")
            elif self.link.child:
                self.disconnect()
            else:
                self.running = False
        elif self.game and key == pygame.K_F1:
            self.pause(not self.paused)
        elif self.game and not self.paused:
            if self.phase() == "Ready" and (self.selection or key == pygame.K_SPACE):
                self.action("start")
            elif self.phase() == "Game over" and key == (pygame.K_r if self.selection else pygame.K_SPACE):
                self.action("start")
            elif self.phase() == "Playing" and key == pygame.K_SPACE:
                self.pause(True)
        elif key == pygame.K_c:
            if self.link.child:
                self.disconnect()
            else:
                self.link.start()
        elif key in (pygame.K_1, pygame.K_2):
            seat = key - pygame.K_1
            if self.available(seat) or self.keyboard[seat]:
                self.keyboard[seat] = not self.keyboard[seat]
                if self.game:
                    self.lobby_keys[seat] = self.keyboard[seat]
        elif key in (pygame.K_SPACE, pygame.K_RETURN):
            self.action("resume" if self.game else "play")
        elif not self.game:
            if key == pygame.K_g:
                self.action("game")
            elif key == pygame.K_m and (self.solo or self.available(1)):
                self.action("mode")
            elif key == pygame.K_d and self.solo:
                self.action("level")
            elif key == pygame.K_n and not self.link.child:
                self.session.player1_name, self.session.player2_name = self.names
                self.session.get_player_names()
                self.names[0] = self.session.player1_name
                self.solo = self.session.is_single_player
                self.level = self.session.bot_difficulty
                if not self.solo:
                    self.names[1] = self.session.player2_name
                self.keyboard = [False, False]

    def frame(self, events, menu=None):
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
            elif menu and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not self.game or self.paused:
                    menu.click(self, event.pos)
            elif event.type == pygame.KEYDOWN:
                self.key(event.key)
                if self.game and not self.paused and not self.selection and event.key != pygame.K_SPACE:
                    self.game.handle_events([event])
        try:
            for msg in self.link.poll():
                self.message(msg)
        except OSError:
            self.disconnect()
            self.link.error = True
        if self.game and not self.paused:
            if self.selection:
                moves = [self.held.get(d, (0, 0)) for d in self.seats]
                self.game.update([keys[1] - keys[0] for keys in moves])
            else:
                self.game.update()
            if self.phase() != "Playing":
                self.held.clear()
        try:
            self.send_views()
        except OSError:
            self.disconnect()
            self.link.error = True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, default=Path(__file__).resolve().parents[1] / "sdk",
                        help="Clean Controller+ v0.40.5 checkout (default: ../sdk)")
    parser.add_argument("--bind", type=local_ip, default="127.0.0.1",
                        help="This computer's private Wi-Fi IPv4 address (default: loopback)")
    args = parser.parse_args()
    from main import screen, clock
    from phone.menu import Menu
    arcade = Arcade(screen, Link(args.sdk.resolve(), args.bind))
    menu = Menu(screen)
    try:
        while arcade.running:
            arcade.frame(pygame.event.get(), menu)
            menu.draw(arcade)
            pygame.display.flip()
            clock.tick(60)
    finally:
        arcade.disconnect()
        pygame.quit()


if __name__ == "__main__":
    main()
