# Online Grocery Chain Operations Research System

This desktop application solves three key Operations Research problems for an Online Grocery Chain:

1.  **Simplex Problem (Linear Programming):** Optimizes production of meal kits and produce bundles to maximize profit.
2.  **Assignment Problem:** Assigns drivers to routes to minimize total time/cost.
3.  **Transportation Problem:** Optimizes shipping from Distribution Centers to Stores.

## Features

-   **Modern UI:** Built with `customtkinter` for a clean, dark-mode compatible interface.
-   **Solvers:**
    -   **Simplex:** Uses `PuLP` for optimization and sensitivity analysis (Shadow Prices).
    -   **Assignment:** Uses the Hungarian Algorithm (`scipy`).
    -   **Transportation:** Implements Vogel's Approximation Method (VAM) for initial solutions and Linear Programming for optimal solutions.
-   **Data Generation:** Includes buttons to generate random 10x10 datasets for testing.

## Installation

1.  Install Python 3.10+.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

Run the application:
```bash
python main.py
```

## Project Structure

-   `main.py`: The main GUI application.
-   `solvers.py`: Contains the logic for Simplex, Assignment, and Transportation algorithms.
-   `requirements.txt`: List of Python dependencies.
