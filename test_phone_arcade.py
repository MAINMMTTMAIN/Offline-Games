"""No SDK or network required. Use SDL's private display even on a desktop."""
import os
import unittest
from collections import defaultdict
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame

from main import screen
from phone.link import Link, local_ip
from phone_arcade import Arcade


class PhoneTests(unittest.TestCase):
    def setUp(self):
        self.app = Arcade(screen, Link("missing", "127.0.0.1"))
        self.app.link.view = lambda device, view: None
        self.addCleanup(self.app.disconnect)

    def join(self, device, seat):
        self.app.message(dict(type="join", id=device))
        self.tap(device, seat)

    def tap(self, device, action):
        self.app.send_views()
        self.app.message(dict(type="menu", id=device, action=action,
                              version=self.app.views[device][1]))

    def pad(self, device, *keys):
        self.app.message(dict(type="pad", id=device, keys=[i in keys for i in range(4)]))

    def test_bind_and_missing_node(self):
        for address in ("0.0.0.0", "example.org", "172.32.0.1", "::", "127.1", "192.0.2.1"):
            with self.assertRaises(ValueError):
                local_ip(address)
        for address in ("192.168.0.1", "172.16.1.2", "10.1.2.3", "127.0.0.1"):
            self.assertEqual(local_ip(address), address)
        with patch.dict(os.environ, PATH=""):
            self.app.key(pygame.K_c)
        self.assertTrue(self.app.link.error)
        self.app.key(pygame.K_SPACE)
        self.app.key(pygame.K_SPACE)
        self.assertEqual(self.app.phase(), "Playing")

    def test_solo_and_reservations(self):
        a = self.app
        self.join("p1", "p1")
        self.join("p2", "p2")
        self.tap("p2", "play")
        self.assertEqual(a.seats, ["p1", None])
        self.assertIsNone(a.game)
        self.tap("p1", "mode")
        a.key(pygame.K_2)
        self.tap("p2", "p2")
        self.assertEqual(a.device(1), "Keyboard")
        a.key(pygame.K_2)
        self.tap("p2", "p2")
        self.tap("p1", "mode")
        self.assertFalse(a.solo)
        self.tap("p1", "release")
        self.assertEqual(a.seats, [None, "p2"])

    def test_snake_independent_turns_and_pause(self):
        a = self.app
        a.key(pygame.K_m)
        self.join("p1", "p2")
        self.join("p2", "p1")
        self.tap("p1", "play")
        self.tap("p2", "start")
        g = a.game
        self.pad("p2", 3)  # Cannot reverse
        self.assertEqual(g.next_dir1, (-1, 0))
        self.pad("p2", 0)
        self.pad("p1", 1)
        g.last_move_time = -1000
        a.frame([])
        self.assertEqual((g.dir1, g.dir2), ((0, -1), (0, 1)))
        self.tap("p2", "pause")
        self.pad("p2", 2)
        self.assertEqual(g.next_dir1, g.dir1)
        self.tap("p1", "back")
        self.assertIsNone(a.game)

    def test_pong_hold_drop_resume_and_leave(self):
        a = self.app
        a.key(pygame.K_g)
        a.key(pygame.K_m)
        self.join("p1", "p1")
        self.join("p2", "p2")
        self.tap("p2", "play")
        self.tap("p1", "start")
        g = a.game
        g.score1 = 3
        y = g.p1.rect.y
        self.pad("p1", 0)
        self.pad("p2", 1)
        a.frame([])
        self.assertEqual((g.p1.rect.y, g.p2.rect.y), (y-g.p1.speed, y+g.p2.speed))
        a.message(dict(type="leave", id="p1"))
        self.assertTrue(a.paused)
        self.assertFalse(a.held)
        a.message(dict(type="join", id="p1"))
        self.tap("p1", "resume")
        a.frame([])
        self.assertEqual(g.p1.rect.y, y-g.p1.speed)
        self.assertEqual(g.score1, 3)
        self.assertEqual(a.seats, ["p1", "p2"])
        a.message(dict(type="removed", id="p1"))
        self.assertEqual(a.seats, [None, "p2"])

    def test_mixed_both_ways(self):
        a = self.app
        a.key(pygame.K_m)
        self.join("p1", "p1")
        for slot in ("p1", "p2"):
            self.tap("p1", slot)
            self.tap("p1", "play")
            self.tap("p1", "start")
            self.pad("p1", 0)
            key = pygame.K_s if slot == "p1" else pygame.K_DOWN
            a.game.last_move_time = -1000
            a.frame([pygame.event.Event(pygame.KEYDOWN, key=key)])
            d = (a.game.dir1, a.game.dir2)
            self.assertEqual(d if slot == "p1" else d[::-1], ((0, -1), (0, 1)))
            a.key(pygame.K_ESCAPE)
            a.key(pygame.K_g)
            self.tap("p1", "play")
            self.tap("p1", "start")
            self.pad("p1", 0)
            y = a.game.p1.rect.y
            key = pygame.K_DOWN if slot == "p1" else pygame.K_s
            with patch("pygame.key.get_pressed", return_value=defaultdict(int, {key: 1})):
                a.frame([])
            paddles = (a.game.p1.rect.y, a.game.p2.rect.y)
            self.assertEqual(paddles if slot == "p1" else paddles[::-1], (y-7, y+7))
            a.key(pygame.K_ESCAPE)
            a.key(pygame.K_g)
            self.tap("p1", "release")
