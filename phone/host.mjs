// Private child of phone_arcade.py. Only the controller page and SDK modules face the LAN.
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { createServer } from "node:http";
import { isIPv4 } from "node:net";
import { join } from "node:path";
import { createInterface } from "node:readline";
import { pathToFileURL } from "node:url";

const [sdk, bind] = process.argv.slice(2);
const revision = "35e3a4132e9a8eced61333e1b179463ba9e55c09";
const send = message => process.stdout.write(JSON.stringify(message) + "\n");
const git = (...args) => execFileSync("git", ["-C", sdk, ...args], { encoding: "utf8" }).trim();
const local = ip => isIPv4(ip) && /^(127\.0\.0\.1$|10\.|172\.(1[6-9]|2\d|3[01])\.|192\.168\.)/.test(ip);
if (process.stdout.isTTY || Number(process.versions.node.split(".")[0]) < 22 ||
    git("rev-parse", "HEAD") !== revision || git("status", "--porcelain") ||
    !local(bind) || git("rev-parse", "--show-prefix")) {
    process.exit(1);
}

const { ControllerHost, serveControllerAssets } =
    await import(pathToFileURL(join(sdk, "adapters/node-host.mjs")));
const html = readFileSync(new URL("./pad.html", import.meta.url));
const script = readFileSync(new URL("./pad.mjs", import.meta.url));
const css = readFileSync(new URL("./pad.css", import.meta.url));
const modules = new Set([
    "client", "connection-info", "controls", "feedback", "feedback-cues", "instruments",
    "motion-compatibility", "output", "peer", "player-connection", "protocol", "relays",
    "surface", "surface-patches", "wire",
].map(name => "/sdk/src/" + name + ".mjs"));
const server = createServer(async (req, res) => {
    res.setHeader("Cache-Control", "no-store");
    res.setHeader("Referrer-Policy", "no-referrer");
    res.setHeader("Content-Security-Policy", "default-src 'none'; script-src 'self'; " +
        "style-src 'self'; frame-ancestors 'none'; connect-src ws://" + address + "/ws");
    if (req.headers.host === address && req.method === "GET") {
        if (req.url === "/join") return res.writeHead(200, { "Content-Type": "text/html" }).end(html);
        if (req.url === "/pad.css") return res.writeHead(200, { "Content-Type": "text/css" }).end(css);
        if (req.url === "/pad.mjs") return res.writeHead(200, { "Content-Type": "text/javascript" }).end(script);
        if (modules.has(req.url) && await serveControllerAssets(req, res)) return;
    }
    res.writeHead(404).end();
});
server.on("connection", socket => {
    if (!local(socket.remoteAddress)) socket.destroy();
});
await new Promise(resolve => server.listen(0, bind, resolve));
const address = bind + ":" + server.address().port;
const host = new ControllerHost({
    server, origin: "http://" + address, maxPlayers: 2, features: [],
    game: { id: "offline-arcade", name: "Python Offline Arcade", controls: {} },
});

async function invite() {
    const qr = await host.qrPNG();
    send({ type: "invite", code: host.room, qr: qr.toString("base64") });
}
host.on("invitation", invite);
for (const type of ["join", "leave", "removed"]) {
    host.on(type, ({ playerId }) => send({ type, id: playerId }));
}
host.on("input", ({ playerId, input }) => {
    send({ type: "pad", id: playerId, keys: input.buttons.slice(12, 16).map(n => n >= 0.5) });
});
host.on("event", ({ playerId, event, payload }) => {
    if (event === "controller-leave") host.remove(playerId);
    if (event === "menu" && typeof payload?.action === "string" && payload.action.length <= 16 &&
        Number.isSafeInteger(payload.version)) {
        send({ type: "menu", id: playerId, action: payload.action, version: payload.version });
    }
});
host.on("error", () => process.exit(1));
const lines = createInterface({ input: process.stdin });
lines.on("line", line => {
    const { id, view } = JSON.parse(line);
    host.setView(id, view);
});
lines.on("close", async () => {
    // Tell the clients this is a deliberate end, so they do not keep trying to reconnect.
    host.off("invitation", invite);
    for (const id of host.players.keys()) host.remove(id);
    server.close();
    server.closeAllConnections();
    await host.close();
});
setTimeout(() => lines.close(), host.expires - Date.now()).unref();
await invite();
