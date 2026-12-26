"""An optional Controller+ host, with no listener on the Python side."""
import base64
import io
import ipaddress
import json
import queue
import subprocess
import threading
import time
from pathlib import Path

import pygame


def local_ip(text):
    address = ipaddress.IPv4Address(text)
    if text == "127.0.0.1" or any(address in ipaddress.ip_network(block)
                                  for block in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")):
        return text
    raise ValueError("Choose loopback or your private Wi-Fi IPv4 address")


def read_messages(pipe, messages):
    with pipe:
        for line in pipe:
            messages.put(json.loads(line))


class Link:
    def __init__(self, sdk, bind):
        self.sdk = sdk
        self.bind = local_ip(bind)
        self.child = None
        self.qr = None
        self.error = False

    def start(self):
        self.messages = queue.SimpleQueue()
        try:
            self.child = subprocess.Popen(
                ["node", str(Path(__file__).with_name("host.mjs")), str(self.sdk), self.bind],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                text=True, encoding="utf-8",
            )
        except OSError:
            self.error = True
            return
        self.error = False
        self.deadline = time.monotonic() + 10
        threading.Thread(target=read_messages, args=(self.child.stdout, self.messages),
                         daemon=True).start()

    def poll(self):
        if not self.child:
            return
        if self.child.poll() is not None or (not self.qr and time.monotonic() > self.deadline):
            raise OSError("Phone host unavailable")
        while not self.messages.empty():
            msg = self.messages.get()
            if msg["type"] == "invite":
                self.code = msg["code"]
                self.qr = pygame.image.load(io.BytesIO(base64.b64decode(msg["qr"])))
            else:
                yield msg

    def view(self, device, view):
        self.child.stdin.write(json.dumps({"id": device, "view": view}) + "\n")
        self.child.stdin.flush()

    def close(self):
        if self.child:
            try:
                self.child.stdin.close()
            except OSError:
                pass
            try:
                self.child.wait(timeout=1)
            except subprocess.TimeoutExpired:
                self.child.kill()
                self.child.wait()
        self.child = self.qr = None
