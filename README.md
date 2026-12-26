<p align="center">
  <img src="assets/myicon.png" width ="300" alt="Arcade Icon">
</p>
 
# 🎮 Python Offline Arcade

![Python Version](https://img.shields.io/badge/python-3.x-blue.svg)
![Pygame Version](https://img.shields.io/badge/pygame-enabled-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

A beautifully designed collection of classic offline multiplayer games built with Python and Pygame. Featuring a unified cyberpunk/neon theme, this arcade brings your favorite tabletop and logic games to your screen.

## ✨ Features
* **Welcome Page:** A beautiful introductory screen that greets you before entering the arcade.
* **Unified UI/UX:** A sleek arcade menu to select and launch games seamlessly.
* **Local Multiplayer:** Grab a friend and play together on the same keyboard/screen.
* **Persian Language Support:** Custom utility rendering for right-to-left fonts.
* **Single-Player AI:** Challenge intelligent bots in Chess, Tic-Tac-Toe, Dots and Boxes, Snake Duel, Pac-Man, Backgammon, Connect Four, Bomberman, Pong, Flappy Bird, and Billiards.
* **Current Games Included:**
  * ♔♕♖♗♘♙ Chess
  * ⚅🎲 Backgammon
  * ❌🟢 Tic-Tac-Toe
  * 🐍 Snake Duel
  * 💣💥 Minesweeper
  * 🐉🎲➡⬆ Snakes and Ladders
  * •🖊️▀▄▀▄▀▄ Dots and Boxes 
  * 🎴🤔❓ Memory Cards
  * 🚢 Battleship
  * ᗧ•••ᗣ Two-Player Pac-Man
  * 🔴🟡 Connect Four
  * 💣🔥 Bomberman
  * 🪓🌲 Lumberjack Battle
  * ⌨👨‍💻 Typing Race
  * 🎱 Billiards (8-Ball with physics)
  * 🐤🕹️ Flappy Birds
  * 🏓 Pong (with power-ups)

## 📸 Game Previews

| **Billiards** | **Flappy Birds** |
| :---: | :---: |
| ![billiards](assets/billiards.png) | ![flappybird](assets/flappybird.png) |
| **Bomberman** | **Backgammon** |
| ![bomberman](assets/bomberman.png) | ![backgammon](assets/backgammon.png) |
| **Pacman Duel** | **Memory Cards** |
| ![pacman](assets/pacman.png) | ![Memory](assets/MemoryCardGame.png) |
| **Dots and Boxes** | **Snake Duel** |
| ![Dots](assets/DotsAndBoxes.png) | ![Snake](assets/Snakeduel.png) |
| **Battleship** | **Lumberjack** |
| ![battleship](assets/battleship.png) | ![lumberjack_battle](assets/lumberjack_battle.png) |
| **SnakeLadders** | **Tic Tac Toe** |
| ![snakeandladders](assets/SnakeLadders.png) | ![tictactoe](assets/tictactoe.png) |

## 🤖 AI Implementation
I have implemented intelligent, custom-built AI agents for several major games to provide a challenging single-player experience. Each AI is tailored to the specific rules and tactical depth of the game:

* **Chess:** Implemented using a **Greedy Material Evaluation Heuristic**. The bot leverages the `python-chess` framework to scan all `legal_moves`, simulates potential captures, and scores them based on standard chess weights (Pawn: 1, Knight/Bishop: 3, Rook: 5, Queen: 9) to execute the highest-value tactical move.
* **Backgammon:** Features a **Rule-Based Heuristic Agent** designed around standard backgammon probabilities and risk management:
    * **Valid Move Evaluation:** Automatically calculates all combinations of available dice rolls.
    * **Strategic Priority:** Prioritizes hitting opponent blots (exposed checkers), creating secure blocks (anchors) with two or more checkers, and moving vulnerable home-board pieces to safety.
    * **Bearing Off:** Optimizes efficiency during the final phase to bear off checkers as quickly as possible.
* **Snake Duel:** Utilizes a multi-layered pathfinding and survival process:
    * **BFS (Breadth-First Search):** Calculates the absolute shortest path to food items.
    * **Flood Fill Algorithm:** Acts as a vital survival mechanism, performing real-time spatial analysis of the remaining grid to avoid trapping itself in "dead ends."
* **Dots and Boxes:** Employs a strategic priority-based agent:
    * **Capture Optimization:** Prioritizes lines that immediately complete a box for scoring.
    * **Chain Control:** Evaluates potential board outcomes to avoid creating the 3rd edge of any box, preventing the opponent from capturing multiple boxes in a chain.
* **Tic-Tac-Toe:** Utilizes the **Minimax algorithm** to ensure perfect play, making the AI unbeatable in this mode.
* **Two-Player Pac-Man:** Features an advanced dual-layered AI system for both ghosts and bots:
    * **Ghost AI:** Implements precise pathfinding mimicking the original arcade logic, with states for Chase, Scatter, Frightened, and Dead. Ghosts dynamically calculate optimal routes and retreat intelligently when frightened.
    * **Hard Bot AI:** Utilizes Breadth-First Search (BFS) for dot consumption while maintaining a real-time "Ghost Danger Map" to predict and evade incoming ghost paths, ensuring maximum survivability.
* **Connect Four:** Utilizes the **Minimax algorithm** with alpha-beta pruning. It evaluates the board state by scoring potential 4-in-a-row windows, ensuring optimal drops and proactively blocking player wins.
* **Bomberman:** Features a dynamic **Relentless Hunt AI** that balances survival and aggression:
    * **Survival & Pathfinding:** Uses BFS and a real-time Danger Map to evade active bombs and flames.
    * **Strategic Combat:** Opportunistically plants bombs when aligned with the player, collects power-ups, and breaks soft walls to reach the target.

## 📂 Project Architecture
<details>
<summary><b>Click to expand full Directory Tree</b></summary>

```text
Offline_Games/
│   assets/
│   ├───sounds/
│   base_game.py                      # Base class for game structure blueprint
│   main.py                           # Main application entry point & Arcade Hub menu
│   myicon.ico                        # Main application icon
│   persian_utils.py                  # Custom utilities for Persian RTL text rendering
│   setup_chess.py                    # Setup configuration script for Chess module
│   Vazirmatn-VariableFont_wght.ttf   # Custom Persian font asset
│   requirements.txt                  # Project dependencies
│   LICENSE                           # MIT License file
│   README.md                         # Project documentation
│   
└───games/                            # Package containing all core game modules
    │   __init__.py
    │
    ├───billiards/
    │   │ game.py
    │   │ icon.png
    │   │
    │   └───assets/
    │       ├───images/          # ball_1.png ... ball_16.png, cue.png, table.png
    │       └───sounds/          # cue.wav, cushion.wav, hit.wav, pocket.wav
    │
    ├───flappy_bird/
    │   │ game.py
    │   │ icon.png
    │
    ├───pong/
    │   │ game.py
    │   │ icon.png
    │
    ├───backgammon/
    │       game.py                   # Backgammon logic and board renderer
    │       icon.png                  # Game icon asset
    │       
    ├───battleship/
    │       game.py                   # Battleship naval warfare logic
    │       icon.png                  # Game icon asset
    │       
    ├───bomberman/
    │       game.py                   # Bomberman classic explosive action
    │       icon.png                  # Game icon asset
    │       
    ├───chess/
    │   │   game.py                   # Chess logic and UI wrapper
    │   │   icon.png                  # Game icon asset
    │   │   
    │   └───assets/pieces/            # Visual chess piece sprites (Black & White)
    │           bb.png, bk.png, bn.png, bp.png, bq.png, br.png
    │           wb.png, wk.png, wn.png, wp.png, wq.png, wr.png
    │           
    ├───connect_four/
    │       game.py                   # Connect Four grid and win checking logic
    │       icon.png                  # Game icon asset
    │       
    ├───dots_and_boxes/
    │       game.py                   # Dots and boxes grid calculation & UI
    │       icon.png                  # Game icon asset
    │
    ├───lumberjack_battle/
    │       sounds/
    │             chop.wav, crack.wav, die.wav            
    │       game.py                  
    │       icon.png                  # Game icon asset
    │  
    ├───memory_cards/
    │       game.py                   # Memory puzzle card matrix logic
    │       barbie.png, book.png, cat.png, computer.png, ... (Card pictures)
    │       icon.png                  # Game icon asset
    │       
    ├───minesweeper/
    │       game.py                   # Grid mine generation and logic
    │       icon.png                  # Game icon asset
    │       
    ├───pacman_duel/
    │   │   game.py                   # Pac-Man entities, maze logic, and AI
    │   │   maze.py                   # Classic map layout and grid definitions
    │   │   icon.png                  # Game icon asset
    │   │   
    │   └───pacman_sounds/            # Original sound effects (waka, eat, death, etc.)
    │           
    ├───SnakeLadders/
    │       game.py                   # Board traversal and dice-rolling logic
    │       icon.png                  # Game icon asset
    │       
    ├───snake_duel/
    │       sounds/                   
    │       game.py                   # Core duel mechanics and UI
    │       icon.png                  # Game icon asset
    │
    ├───typing_race/
    │       game.py                   
    │       icon.png                  # Game icon asset
    │
    └───tic_tac_toe/
            game.py                   # Grid matrix and Minimax state logic
            icon.png                  # Game icon asset
```
</details>

## 🚀 How to Play 

### For Casual Players (No code required)
1. Go to the [Releases](../../releases) page of this repository.
2. Download the latest `offline_games.exe` file.
3. Run the file and enjoy the games!

### For Developers
To run the game from the source code:
1. Clone this repository:
   ```bash
   git clone https://github.com/MAINMMTTMAIN/Offline-Games.git
   ```
2. Install the required dependencies:

   ```bash
   pip install -r requirements.txt
   ```
   
3. Run the main file:

   ```bash
   python main.py
   ```
   or
   
   ```bash
   py main.py
   ```
   
### Optional phone controls for Snake Duel and Pong

`python main.py` and the pip requirements stay offline. A separate source launcher
lets you play either game against its bot, use one phone and a keyboard in either
order, or pair two phones. Keyboard play also works if you skip pairing.

For phone play, prepare a separate, trusted checkout with Git, Node 22+ and npm.
From the arcade directory after installing the Python requirements, run:

```sh
git clone --depth 1 --branch v0.40.5 https://github.com/controller-plus/sdk.git ../sdk
test "$(git -C ../sdk rev-parse HEAD)" = 35e3a4132e9a8eced61333e1b179463ba9e55c09 &&
  npm --prefix ../sdk ci --omit=dev --ignore-scripts --no-audit --no-fund
python phone_arcade.py --sdk ../sdk --bind 192.168.1.20
```

Replace the example address with **this computer's private Wi-Fi IPv4 address**.
Omit `--bind` for a same-computer loopback test. Use trusted Wi-Fi only. Anyone
with the QR on that network can join an open slot. HTTP and WebSocket traffic
is unencrypted. Do not forward ports or share the invitation.

* Choose **Snake Duel** or **Pong** with G. M switches between bot and two players,
  D changes difficulty. Use N before connecting for the original name setup.
  Press 1 or 2 to reserve a keyboard seat or reopen it. The bot keeps P2 in solo.
* Press C to start the local Controller+ host. On the same Wi-Fi, scan the QR
  on the computer with your phone camera, open it in your browser and tap
  **Join P1** or **Join P2**. The room label is for identification only.
  No signup or app install. Use the phone menu to choose a game, play and start.
* Tap directions in Snake Duel (keyboard P1 arrows, P2 WASD). Hold up or down
  in Pong (P1 W/S, P2 arrows). Pause on the phone or press F1 for pairing
  during play. Resume, return to the menu or choose Rematch after a round.
* A drop pauses play and keeps the seat for up to five minutes. Keep the tab
  open for automatic recovery. Disconnect on the phone to free its slot.
  C in the launcher or pause panel cancels pairing or closes **all** connections.
  If hosting fails, check the address, dependencies and clean SDK revision,
  then retry with C or continue on the keyboard. Esc returns to the menu.

Only C starts Node. It loads the pinned SDK's `adapters/node-host.mjs`
(`ControllerHost`, `serveControllerAssets`, ws and QR support). The phone loads
the local controls and SDK `src/client.mjs` Session modules over HTTP and talks
only to that host's WebSocket. No hosted relay, Internet lookup or telemetry
is needed during play. The SDK handles pairing, connection status and temporary
seat tickets. The browser keeps the invitation and rotating resume ticket in
tab session storage for reloads. Python receives the QR, room label, temporary
device IDs and button or menu actions over child pipes. Phones receive game,
phase and seat controls. Names, scores and game objects stay on the computer.

The SDK is separate and source-available under the
[Controller+ SDK Integration License v0.1](https://github.com/controller-plus/sdk/blob/35e3a4132e9a8eced61333e1b179463ba9e55c09/LICENSE.md).
Keep its license and copyright notices with any SDK copies. Run
`python -m unittest -v test_phone_arcade` for offline input and seat tests.

## 🗺️ Roadmap (Upcoming Features)
I am actively working on adding more games and features. Contributions are highly welcome!

[ ] 🎳 Bowling

[ ] ✂️ Rock Paper Scissors

[ ] 🎯 Darts

[ ] 🛸 Space Shooter (1v1)


## 🤝 Contributing

Got an idea for a new game? Want to improve the AI or the UI? Pull requests are more than welcome!

1. Fork the project

2. Create your feature branch (git checkout -b feature/AmazingFeature)

3. Commit your changes (git commit -m 'Add some AmazingFeature')

4. Push to the branch (git push origin feature/AmazingFeature)

5. Open a Pull Request

## 📜 License
Distributed under the MIT License. See LICENSE for more information.

Made with ❤️ and Python
