# Neo-Noir Lord of the Rings SQL Quest

A browser-based neo-noir Lord of the Rings game built with Python, Flask, and SQLite. Players guide Frodo through a series of SQL query quests. The game rewards correct answers and penalizes unsafe or incorrect queries.

## Features

- Browser-based adventure with neo-noir styling
- SQL query quests from beginner to advanced
- Reward points and corruption penalty system
- Safe SQL validation and query execution against a local SQLite database
- Interactive progress tracking

## Setup

1. Create and activate a Python environment.
2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Initialize the database:

```powershell
python init_db.py
```

4. Run the game:

```powershell
python app.py
```

5. Open `http://127.0.0.1:5000` in your browser.

## Gameplay

- Use SQL `SELECT` statements to solve quests.
- Correct queries earn points.
- Wrong or unsafe queries increase corruption and reduce points.
- Progress through quests until Frodo reaches Mount Doom.
