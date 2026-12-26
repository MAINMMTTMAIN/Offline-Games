import { Session } from "/sdk/src/client.mjs";
import { NEUTRAL } from "/sdk/src/controls.mjs";
import { parseJoinURL } from "/sdk/src/protocol.mjs";

const get = id => document.getElementById(id);
const main = document.querySelector("main");
const pad = get("pad");
const contacts = new Map();
let session, retryLimit, leaving = false;

function move() {
    const state = NEUTRAL();
    for (const button of contacts.values()) state.buttons[12 + button] = 1;
    Array.from(pad.children, (key, i) => key.classList.toggle("pressed", !!state.buttons[12 + i]));
    if (session?.ready) session.input(state, true);
}

function release() {
    contacts.clear();
    move();
}

Array.from(pad.children, (key, i) => {
    key.onpointerdown = event => {
        key.setPointerCapture(event.pointerId);
        contacts.set(event.pointerId, i);
        move();
    };
    key.onpointerup = key.onpointercancel = key.onlostpointercapture = event => {
        if (contacts.delete(event.pointerId)) move();
    };
    key.oncontextmenu = event => event.preventDefault();
    key.onkeydown = event => {
        if (event.key === " " || event.key === "Enter") {
            contacts.set(key, i);
            move();
        }
    };
    key.onkeyup = key.onblur = () => { if (contacts.delete(key)) move(); };
});
window.addEventListener("blur", release);
document.addEventListener("visibilitychange", release);
window.addEventListener("pagehide", () => { release(); session?.close(); });

function status(text) {
    release();
    get("identity").textContent = "Offline Arcade";
    get("phase").textContent = text;
    main.classList.remove("playing");
    pad.hidden = true;
    get("seats").replaceChildren();
    get("menu").replaceChildren();
    get("hint").textContent = "Scan the current code on your computer to join.";
}

function render({ view }) {
    if (view.kind !== "arcade" || leaving) return;
    const { phone, seat, colors, game, players, options, phase, version } = view;
    const assigned = seat !== null;
    const playing = assigned && phase === "Playing";
    if (!playing || pad.hidden) release();
    document.documentElement.style.setProperty("--accent", colors[seat] || "#00f0ff");
    get("identity").textContent = assigned ? "P" + (seat+1) + " / " + phone : phone;
    get("game").textContent = game;
    get("phase").textContent = phase;
    main.classList.toggle("playing", playing);
    pad.hidden = !playing;
    pad.classList.toggle("vertical", game === "Pong");
    pad.children[2].hidden = pad.children[3].hidden = game === "Pong";
    get("hint").textContent = assigned ? (game === "Pong" ?
        "Hold up or down to move your paddle." : "Tap a direction to turn your snake.") :
        Object.keys(options).length ? "Paired. Choose a player." : "No open seat. Check the computer.";
    get("seats").replaceChildren(...players.map((player, i) => {
        const label = document.createElement("div");
        label.style.color = colors[i];
        label.textContent = "P" + (i+1) + " / " + player;
        return label;
    }));
    get("menu").replaceChildren(...Object.entries(options).map(([action, label]) => {
        const button = document.createElement("button");
        button.textContent = label;
        button.onclick = () => session.event("menu", { action, version });
        return button;
    }));
}

function disconnect() {
    leaving = true;
    clearTimeout(retryLimit);
    status("Disconnected");
    if (session?.ready) session.event("controller-leave");
    session?.close();
    get("leave").hidden = true;
    try { sessionStorage.removeItem("arcade"); } catch {}
}
get("leave").onclick = disconnect;

function connect(retryInvite) {
    const invitation = location.href;
    const scanned = !!location.hash;
    history.replaceState(null, "", "/join");
    const endpoint = "ws://" + location.host + "/ws";
    let saved;
    try { saved = JSON.parse(sessionStorage.getItem("arcade")); } catch {}
    const qr = scanned ? parseJoinURL(invitation) : retryInvite || saved;
    if (!qr || qr.endpoint !== endpoint) throw Error();
    const client = new Session({ room: qr.room, token: qr.token, endpoint,
        name: "Phone", features: [], peer: false,
        relayMove: false, resume: saved?.room === qr.room ? saved.resume : null });
    session = client;
    session.on("welcome", ({ room, resume }) => {
        clearTimeout(retryLimit);
        retryLimit = null;
        try {
            sessionStorage.setItem("arcade", JSON.stringify({ endpoint, room, resume, token: qr.token }));
        } catch {}
    });
    session.on("view", render);
    session.on("disconnected", () => {
        if (leaving || client !== session) return;
        if (session.finalError) {
            try { sessionStorage.removeItem("arcade"); } catch {}
            clearTimeout(retryLimit);
            if (session.established) status("Session ended");
            session.close();
        } else if (session.established) {
            status("Reconnecting...");
            retryLimit ??= setTimeout(disconnect, 300000);
        }
    });
    session.connect().catch(error => {
        if (leaving) return;
        status(error.code === "room_full" ? "Room full" : "Could not join");
        if (!session.finalError) {
            const retry = document.createElement("button");
            retry.textContent = "Retry";
            retry.onclick = () => { session.close(); status("Connecting..."); connect(qr); };
            get("menu").append(retry);
        }
    });
}

window.addEventListener("pageshow", event => { if (event.persisted && !leaving) location.reload(); });
try { connect(); } catch { status("Scan again"); }
