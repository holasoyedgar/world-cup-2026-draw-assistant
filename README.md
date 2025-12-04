# FIFA World Cup 2026 Draw Assistant ⚽

A command-line logic engine designed to assist in conducting a **manual draw** for the FIFA World Cup 2026. 

Unlike a random generator that produces results instantly, this tool is meant to be used alongside a real-world draw (using balls or paper slips). It acts as the "computer brain" that enforces FIFA's complex geographical and mathematical constraints in real-time.

## The Problem

Conducting a World Cup draw with 48 teams is mathematically complex. You cannot simply place a team in the first available group because:
* **Geographic Separation:** Teams from the same confederation cannot clash (except UEFA).
* **Deadlocks:** A valid move in Pot 2 might make it mathematically impossible to finish the draw validly in Pot 4.
* **Seed Protection:** Top seeds have specific "Path" protections to ensure balanced brackets.

This tool solves these problems using a backtracking algorithm with lookahead capabilities.

## How to Use (Manual Draw)

1.  **Prepare your physical setup:**
    * Prepare 4 pots/bowls with the team names (or IDs) on paper slips/balls.
    * Ensure the Host Nations (Mexico, Canada, USA) are pre-assigned to their slots (A1, B1, D1) on your board.

2.  **Run the assistant:**
    ```bash
    python world_cup_draw.py
    ```

3.  **Conduct the draw:**
    * Draw a ball from the current Pot.
    * **Input the Team ID** into the terminal.
    * The tool will calculate the valid available groups, checking thousands of future possibilities to prevent deadlocks.
    * The tool will output the **Official Assignment** (e.g., `✅ ASSIGNED: Spain -> Group F`).
    * Place the ball in that group on your physical board.

4.  **Repeat** until all 48 teams are placed.

## Features

* **Real-time Validation:** Instantly checks strict constraints (e.g., "No more than 1 CONMEBOL team per group").
* **Host Protection:** Automatically handles the pre-assignment of Mexico, Canada, and USA while protecting their slots from other Pot 1 teams.
* **Deadlock Prevention:** Uses a "lookahead" logic to ensure that placing a team now won't break the draw 20 turns later (e.g., ensuring enough slots remain open for Asian teams in Pot 4).
* **Path Protection:** Respects the new bracket structure, separating Top 4 seeds into different bracket halves and color paths.

## Requirements

* Python 3.x
* No external libraries required.

## Disclaimer

This is a fan-made tool based on projected regulations for the 2026 tournament structure (12 groups of 4). It is intended for educational purposes and for fun, manual simulations of the draw procedure.
