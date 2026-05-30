import os
import re
import sqlite3
from dotenv import load_dotenv
from flask import Flask, g, render_template, request, redirect, url_for, session, flash, jsonify

# Load environment variables from a .env file when present (development convenience)
load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Allow overriding the database path via environment (useful in production)
DB_PATH = os.environ.get("DB_PATH", os.path.join(BASE_DIR, "lotr_game.db"))

app = Flask(__name__)
# Use SECRET_KEY from environment in production; fall back to the dev key locally
app.secret_key = os.environ.get("SECRET_KEY", "neo_noir_lotr_secret_2026")

QUESTS = [
    {
        "id": 1,
        "title": "Beginner: Where is Frodo?",
        "prompt": "The first clue lies in the details of the hobbit. Find Frodo's current location using SQL.",
        "hints": [
            "Select name and location from the characters table.",
            "Filter by name = 'Frodo' to isolate his row.",
            "Example: SELECT name, location FROM characters WHERE name = 'Frodo'"
        ],
        "verify": {
            "type": "rows",
            "expected": [("Frodo", "Shire")],
            "columns": ["name", "location"],
        },
    },
    {
        "id": 2,
        "title": "Beginner: The Fellowship Allies",
        "prompt": "The Fellowship needs allies. List every member whose allegiance is 'Fellowship'.",
        "hints": [
            "Use the allegiance column in characters.",
            "Filter WHERE allegiance = 'Fellowship'.",
            "Example: SELECT name FROM characters WHERE allegiance = 'Fellowship' ORDER BY name"
        ],
        "verify": {
            "type": "set",
            "expected": {"Aragorn", "Boromir", "Frodo", "Gandalf", "Gimli", "Legolas", "Merry", "Pippin", "Sam"},
            "column": "name",
        },
    },
    {
        "id": 3,
        "title": "Beginner: Mordor Count",
        "prompt": "Mordor watches from within. Count how many characters are currently in Mordor.",
        "hints": [
            "COUNT(*) counts rows in a result.",
            "Filter characters by location = 'Mordor'.",
            "Example: SELECT COUNT(*) FROM characters WHERE location = 'Mordor'"
        ],
        "verify": {
            "type": "scalar",
            "expected": 2,
        },
    },
    {
        "id": 4,
        "title": "Beginner: One Ring Bearer",
        "prompt": "Only one ring binds them. Find the current bearer of the One Ring.",
        "hints": [
            "Join items and characters on owner_id.",
            "Filter items.name = 'One Ring'.",
            "Example: SELECT items.name, characters.name AS owner FROM items JOIN characters ON items.owner_id = characters.id WHERE items.name = 'One Ring'"
        ],
        "verify": {
            "type": "rows",
            "expected": [("One Ring", "Frodo")],
            "columns": ["item", "owner"],
        },
    },
    {
        "id": 5,
        "title": "Beginner: Fellowship Inventory",
        "prompt": "How many items are owned by characters loyal to the Fellowship?",
        "hints": [
            "Count items whose owner is in the Fellowship.",
            "Use a subquery or a JOIN to align owner_id with allegiance.",
            "Example: SELECT COUNT(*) FROM items WHERE owner_id IN (SELECT id FROM characters WHERE allegiance = 'Fellowship')"
        ],
        "verify": {
            "type": "scalar",
            "expected": 4,
        },
    },
    {
        "id": 6,
        "title": "Intermediate: Enemy Roster",
        "prompt": "List the names of all characters aligned with the Enemy.",
        "hints": [
            "Filter characters by allegiance = 'Enemy'.",
            "Order results alphabetically for consistent output.",
            "Example: SELECT name FROM characters WHERE allegiance = 'Enemy' ORDER BY name"
        ],
        "verify": {
            "type": "set",
            "expected": {"Gollum", "Sauron"},
            "column": "name",
        },
    },
    {
        "id": 7,
        "title": "Intermediate: Hobbit Names",
        "prompt": "Hobbits are small but mighty. List every Hobbit's name.",
        "hints": [
            "Filter characters by race = 'Hobbit'.",
            "Use ORDER BY name for stable order if you want rows.",
            "Example: SELECT name FROM characters WHERE race = 'Hobbit' ORDER BY name"
        ],
        "verify": {
            "type": "set",
            "expected": {"Frodo", "Gollum", "Merry", "Pippin", "Sam"},
            "column": "name",
        },
    },
    {
        "id": 8,
        "title": "Intermediate: Gandalf's Role",
        "prompt": "A wizard's staff is not enough. Find Gandalf's role.",
        "hints": [
            "Select name and role from characters.",
            "Filter WHERE name = 'Gandalf'.",
            "Example: SELECT name, role FROM characters WHERE name = 'Gandalf'"
        ],
        "verify": {
            "type": "rows",
            "expected": [("Gandalf", "Wizard")],
            "columns": ["name", "role"],
        },
    },
    {
        "id": 9,
        "title": "Intermediate: Ring Powers",
        "prompt": "Reveal each ring and the power it holds.",
        "hints": [
            "Use the rings table.",
            "Select name and power and sort by id.",
            "Example: SELECT name, power FROM rings ORDER BY id"
        ],
        "verify": {
            "type": "rows",
            "expected": [("One Ring", "Control and corruption"), ("Narya", "Inspiration")],
            "columns": ["name", "power"],
        },
    },
    {
        "id": 10,
        "title": "Intermediate: Item Owners",
        "prompt": "Match each item with its current owner.",
        "hints": [
            "Join items to characters on owner_id.",
            "Select the item name and owner name.",
            "Example: SELECT items.name AS item, characters.name AS owner FROM items JOIN characters ON items.owner_id = characters.id ORDER BY items.id"
        ],
        "verify": {
            "type": "rows",
            "expected": [("One Ring", "Frodo"), ("Sting", "Sam"), ("Anduril", "Aragorn"), ("Phial of Galadriel", "Gandalf")],
            "columns": ["item", "owner"],
        },
    },
    {
        "id": 11,
        "title": "Intermediate: Mordor Realm",
        "prompt": "Find the location that belongs to the Mordor region.",
        "hints": [
            "Use the locations table.",
            "Filter WHERE region = 'Mordor'.",
            "Example: SELECT name, region FROM locations WHERE region = 'Mordor'"
        ],
        "verify": {
            "type": "rows",
            "expected": [("Mount Doom", "Mordor")],
            "columns": ["name", "region"],
        },
    },
    {
        "id": 12,
        "title": "Intermediate: Anduril Origin",
        "prompt": "Where was Anduril forged? Return its origin.",
        "hints": [
            "Select name and origin from items.",
            "Filter WHERE name = 'Anduril'.",
            "Example: SELECT name, origin FROM items WHERE name = 'Anduril'"
        ],
        "verify": {
            "type": "rows",
            "expected": [("Anduril", "Narsil")],
            "columns": ["name", "origin"],
        },
    },
    {
        "id": 13,
        "title": "Intermediate: Rivendell Watch",
        "prompt": "Which Fellowship members are in Rivendell now?",
        "hints": [
            "Filter characters by location = 'Rivendell'.",
            "Order by name for stable output.",
            "Example: SELECT name FROM characters WHERE location = 'Rivendell' ORDER BY name"
        ],
        "verify": {
            "type": "set",
            "expected": {"Aragorn", "Boromir", "Gandalf", "Merry", "Pippin"},
            "column": "name",
        },
    },
    {
        "id": 14,
        "title": "Intermediate: Step Three",
        "prompt": "What location did Frodo reach on the third step of his journey?",
        "hints": [
            "Use the journeys table and filter by step = 3.",
            "Select location and notes.",
            "Example: SELECT location, notes FROM journeys WHERE step = 3"
        ],
        "verify": {
            "type": "rows",
            "expected": [("Moria", "The mines are dark and dangerous.")],
            "columns": ["location", "notes"],
        },
    },
    {
        "id": 15,
        "title": "Intermediate: Rivendell Fellowship Count",
        "prompt": "Count how many Fellowship members are currently in Rivendell.",
        "hints": [
            "Count rows where location = 'Rivendell' and allegiance = 'Fellowship'.",
            "Example: SELECT COUNT(*) FROM characters WHERE location = 'Rivendell' AND allegiance = 'Fellowship'"
        ],
        "verify": {
            "type": "scalar",
            "expected": 5,
        },
    },
    {
        "id": 16,
        "title": "Intermediate: Ring Locations",
        "prompt": "Where are the rings currently located? Show ring name and location.",
        "hints": [
            "Join rings to locations on location_id.",
            "Select ring name and location name.",
            "Example: SELECT rings.name, locations.name AS location FROM rings JOIN locations ON rings.location_id = locations.id ORDER BY rings.id"
        ],
        "verify": {
            "type": "rows",
            "expected": [("One Ring", "Mordor"), ("Narya", "Rivendell")],
            "columns": ["name", "location"],
        },
    },
    {
        "id": 17,
        "title": "Advanced: Sword Keepers",
        "prompt": "List each sword and its current owner.",
        "hints": [
            "Filter items by type = 'Sword'.",
            "Join characters to resolve owner_id.",
            "Example: SELECT items.name, characters.name AS owner FROM items JOIN characters ON items.owner_id = characters.id WHERE items.type = 'Sword' ORDER BY items.id"
        ],
        "verify": {
            "type": "rows",
            "expected": [("Sting", "Sam"), ("Anduril", "Aragorn")],
            "columns": ["name", "owner"],
        },
    },
    {
        "id": 18,
        "title": "Advanced: Eriador Places",
        "prompt": "Which locations belong to the Eriador region?",
        "hints": [
            "Filter locations by region = 'Eriador'.",
            "Example: SELECT name FROM locations WHERE region = 'Eriador' ORDER BY name"
        ],
        "verify": {
            "type": "set",
            "expected": {"Rivendell", "Shire"},
            "column": "name",
        },
    },
    {
        "id": 19,
        "title": "Advanced: Item Origin Count",
        "prompt": "Count how many items originated from each place.",
        "hints": [
            "Group items by origin.",
            "Select origin and COUNT(*).",
            "Example: SELECT origin, COUNT(*) FROM items GROUP BY origin ORDER BY COUNT(*) DESC, origin"
        ],
        "verify": {
            "type": "rows",
            "expected": [("Lothlorien", 1), ("Mount Doom", 1), ("Narsil", 1), ("Rivendell", 1)],
            "columns": ["origin", "count"],
        },
    },
    {
        "id": 20,
        "title": "Advanced: Frodo's Notes",
        "prompt": "Return Frodo's journey notes in travel order.",
        "hints": [
            "Select notes from journeys ordered by step.",
            "Make sure you preserve the travel order.",
            "Example: SELECT notes FROM journeys ORDER BY step"
        ],
        "verify": {
            "type": "sequence",
            "expected": [
                "The journey begins in the quiet hills.",
                "Council of Elrond sets the path.",
                "The mines are dark and dangerous.",
                "Rest beneath the golden mallorn trees.",
                "The land of shadow awaits.",
                "Only fire can end the ring."
            ],
            "column": "notes",
        },
    },
]

POINTS_FOR_CORRECT = 30
PENALTY_WRONG = 5
PENALTY_ERROR = 3
CORRUPTION_INCREMENT = 1
SKIP_COST = 10
HINT_COST = 5

SQL_SAFE_PATTERN = re.compile(r"^\s*select\b[\s\S]*?;?\s*$", re.IGNORECASE)
FORBIDDEN_TOKENS = [
    "insert", "update", "delete", "drop", "alter", "create", "attach",
    "detach", "pragma", "vacuum", "replace", "transaction", "commit",
    "rollback", "savepoint", "begin", "end", "exec",
]

SCHEMA_INFO = [
    {
        "table": "characters",
        "fields": ["id", "name", "race", "role", "location", "allegiance"],
        "description": "The people and creatures of Middle-earth.",
    },
    {
        "table": "locations",
        "fields": ["id", "name", "region", "description"],
        "description": "Places Frodo travels and the lands he must pass through.",
    },
    {
        "table": "items",
        "fields": ["id", "name", "type", "owner_id", "origin"],
        "description": "Artifacts carried by the Fellowship and dark relics.",
    },
    {
        "table": "rings",
        "fields": ["id", "name", "power", "owner_id", "location_id"],
        "description": "The One Ring and its hidden influence.",
    },
    {
        "table": "journeys",
        "fields": ["id", "character_id", "location", "step", "notes"],
        "description": "Frodo's route from the Shire to Mount Doom.",
    },
]

STORY_TEXT = [
    "A dark rain falls over the Shire, but the ring burnishes the road ahead.",
    "The Fellowship is gathering. Every ally you fetch with SELECT saves a step.",
    "Mordor's shadow grows. Count its actors before the black gates open.",
    "The One Ring whispers your answer. Only the right bearer will break the silence.",
    "The final route is written in stone and SQL. Lead Frodo through the order of locations.",
]

MAP_STOPS = [
    "Shire",
    "Rivendell",
    "Moria",
    "Lothlorien",
    "Mordor",
    "Mount Doom",
]

# External images (can be swapped for specific Google image URLs)
GALLERY_IMAGES = [
    "/static/img/logo.png",  # Hero/banner
    "/static/img/mordor.png", # Victory
    "/static/img/ring.png",   # Artifact 1
    "/static/img/sauron.png", # Artifact 2
    "/static/img/gollum.png", # Gallery
    "/static/img/eye.png",    # Gallery
]

ARTIFACT_IMAGES = [
    "/static/img/ring.png",
    "/static/img/mordor.png",
    "/static/img/sauron.png",
    "/static/img/gollum.png",
]

MAP_IMAGES = [
    "/static/img/shiremap.jpg",
    "/static/img/rivendellmap.jpg",
    "/static/img/moriamap.jpg",
    "/static/img/lothlorianmap.jpg",
    "/static/img/mordormap.jpg",
    "/static/img/mountdoommap.jpg",
]

TRIVIA = [
    "Tolkien once worked as a philologist — languages are central to his world.",
    "The landscapes of New Zealand were used for many LOTR film locations.",
    "The One Ring inscription is written in Tengwar script and Black Speech.",
]

EASTER_EGGS = [
    "Try searching for 'Bilbo' — curious results may appear.",
    "Type a SQL that selects 'legend' — rumor says it unlocks a secret line.",
]


def get_story_text(quest_idx):
    if 0 <= quest_idx < len(STORY_TEXT):
        return STORY_TEXT[quest_idx]
    return "Walk the road with Frodo. The ring will reveal the next clue."


def get_db():
    db = getattr(g, "db", None)
    if db is None:
        db = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
        g.db = db
    return db


@app.teardown_appcontext
def close_db(error=None):
    db = getattr(g, "db", None)
    if db is not None:
        db.close()


def safe_query(sql: str) -> bool:
    if not SQL_SAFE_PATTERN.match(sql):
        return False
    lowered = sql.lower()
    if ";" in lowered.strip()[:-1]:
        return False
    for token in FORBIDDEN_TOKENS:
        if re.search(rf"\b{token}\b", lowered):
            return False
    return True


def initialize_game_state():
    if "quest_idx" not in session:
        session["quest_idx"] = 0
    if "points" not in session:
        session["points"] = 0
    if "corruption" not in session:
        session["corruption"] = 0
    if "history" not in session:
        session["history"] = []


def verify_query(quest, rows):
    v = quest["verify"]
    if v["type"] == "rows":
        normalized = [tuple(str(item) for item in row) for row in rows]
        if normalized == v["expected"]:
            return True
        return False
    if v["type"] == "set":
        extracted = {str(row[v["column"]]) for row in rows}
        return extracted == v["expected"]
    if v["type"] == "scalar":
        if len(rows) != 1 or len(rows[0]) != 1:
            return False
        return int(rows[0][0]) == v["expected"]
    if v["type"] == "sequence":
        ordered = [str(row[v["column"]]) for row in rows]
        return ordered == v["expected"]
    return False


def build_feedback(quest, rows):
    v = quest["verify"]
    if v["type"] == "rows":
        actual = [tuple(str(item) for item in row) for row in rows]
        expected = [tuple(item) for item in v["expected"]]
        missing = [list(item) for item in expected if item not in actual]
        extra = [list(item) for item in actual if item not in expected]
        return {
            "type": "rows",
            "expected": [list(item) for item in expected],
            "actual": [list(item) for item in actual],
            "missing": missing,
            "extra": extra,
            "columns": v.get("columns", []),
        }
    if v["type"] == "set":
        actual = {str(row[v["column"]]) for row in rows}
        expected = set(v["expected"])
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        return {
            "type": "set",
            "expected": sorted(expected),
            "actual": sorted(actual),
            "missing": missing,
            "extra": extra,
        }
    if v["type"] == "scalar":
        actual = None
        if len(rows) == 1 and len(rows[0]) == 1:
            try:
                actual = int(rows[0][0])
            except (TypeError, ValueError):
                actual = rows[0][0]
        return {
            "type": "scalar",
            "expected": v["expected"],
            "actual": actual,
        }
    if v["type"] == "sequence":
        actual = [str(row[v["column"]]) for row in rows]
        return {
            "type": "sequence",
            "expected": v["expected"],
            "actual": actual,
            "matching": actual == v["expected"],
        }
    return {"type": "unknown"}


@app.route("/", methods=["GET"])
def index():
    initialize_game_state()
    return render_template("index.html", gallery_images=GALLERY_IMAGES, trivia=TRIVIA, easter_eggs=EASTER_EGGS)


@app.route("/game", methods=["GET"])
def game():
    initialize_game_state()
    quest_idx = session["quest_idx"]
    if quest_idx >= len(QUESTS):
        return render_template("victory.html", points=session["points"], corruption=session["corruption"], history=session["history"], gallery_images=GALLERY_IMAGES, trivia=TRIVIA, easter_eggs=EASTER_EGGS)
    last_query = session.pop("last_query", None)
    last_result = session.pop("last_result", None)
    last_feedback = session.pop("last_feedback", None)
    quest = QUESTS[quest_idx]
    progress = int((quest_idx / len(QUESTS)) * 100)
    # gather sample rows for each schema table so players can refer to data examples
    sample_data = {}
    try:
        db = get_db()
        for t in SCHEMA_INFO:
            name = t["table"]
            try:
                cur = db.execute(f"SELECT * FROM {name} LIMIT 8")
                rows = [dict(r) for r in cur.fetchall()]
            except sqlite3.Error:
                rows = []
            sample_data[name] = rows
    except Exception:
        sample_data = {t["table"]: [] for t in SCHEMA_INFO}
    return render_template(
        "game.html",
        quest=quest,
        points=session["points"],
        corruption=session["corruption"],
        progress=progress,
        history=session["history"],
        schema=SCHEMA_INFO,
        sample_data=sample_data,
        HINT_COST=HINT_COST,
        story=get_story_text(quest_idx),
        map_stops=MAP_STOPS,
        map_images=MAP_IMAGES,
        chapter_options=[{"id": q["id"], "title": q["title"]} for q in QUESTS],
        selected_chapter=quest_idx + 1,
        last_query=last_query,
        last_result=last_result,
        last_feedback=last_feedback,
        quest_idx=quest_idx,
        gallery_images=GALLERY_IMAGES,
        trivia=TRIVIA,
        easter_eggs=EASTER_EGGS,
        artifact_images=ARTIFACT_IMAGES,
        skip_cost=SKIP_COST,
    )


@app.route("/select_chapter", methods=["POST"])
def select_chapter():
    initialize_game_state()
    selected = request.form.get("chapter")
    if selected and selected.isdigit():
        idx = int(selected) - 1
        if 0 <= idx < len(QUESTS):
            session["quest_idx"] = idx
    return redirect(url_for("game"))


@app.route("/submit", methods=["POST"])
def submit():
    initialize_game_state()
    sql = request.form.get("sql_query", "").strip()
    quest_idx = session["quest_idx"]
    if quest_idx >= len(QUESTS):
        return redirect(url_for("game"))
    quest = QUESTS[quest_idx]

    if not sql:
        flash("Write a SQL SELECT query to proceed.", "warning")
        return redirect(url_for("game"))
    if not safe_query(sql):
        session["points"] = max(0, session["points"] - PENALTY_ERROR)
        session["corruption"] += CORRUPTION_INCREMENT
        flash("Unsafe or invalid SQL detected. The shadows punish you.", "danger")
        return redirect(url_for("game"))

    db = get_db()
    try:
        cursor = db.execute(sql)
        rows = cursor.fetchall()
    except sqlite3.Error as error:
        session["points"] = max(0, session["points"] - PENALTY_ERROR)
        session["corruption"] += CORRUPTION_INCREMENT
        flash(f"SQL error: {error}. The ring corrodes your focus.", "danger")
        session["last_query"] = sql
        session["last_result"] = []
        return redirect(url_for("game"))

    result_rows = [dict(row) for row in rows]
    session["last_query"] = sql
    session["last_result"] = result_rows
    feedback = build_feedback(quest, rows)
    if verify_query(quest, rows):
        session["points"] += POINTS_FOR_CORRECT
        session["history"].append({"quest": quest["title"], "status": "Solved"})
        session["quest_idx"] += 1
        session["last_feedback"] = {"success": True, "message": "Correct answer. The path is true."}
        flash("Quest complete. The journey continues.", "success")
    else:
        session["points"] = max(0, session["points"] - PENALTY_WRONG)
        session["corruption"] += CORRUPTION_INCREMENT
        session["history"].append({"quest": quest["title"], "status": "Failed attempt"})
        session["last_feedback"] = feedback
        flash("That answer is not the one the game expects. Try again.", "danger")

    return redirect(url_for("game"))


@app.route('/api/run', methods=['POST'])
def api_run():
    initialize_game_state()
    data = request.get_json() or {}
    sql = data.get('sql', '').strip()
    if not sql:
        return jsonify({'error': 'No SQL provided'}), 400
    if not safe_query(sql):
        return jsonify({'error': 'Unsafe or invalid SQL'}), 400
    db = get_db()
    try:
        cur = db.execute(sql)
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description] if cur.description else []
        result = [tuple(row) for row in rows]
        return jsonify({'columns': cols, 'rows': result, 'count': len(result)})
    except sqlite3.Error as e:
        return jsonify({'error': str(e)}), 400


@app.route('/hint', methods=['POST'])
def hint():
    initialize_game_state()
    quest_idx = session.get('quest_idx', 0)
    if quest_idx >= len(QUESTS):
        return jsonify({'error': 'No active quest'}), 400
    quest = QUESTS[quest_idx]
    hints = quest.get('hints', [])
    used = session.setdefault('hints_used', {})
    used_count = used.get(str(quest_idx), 0)
    if used_count >= len(hints):
        return jsonify({'error': 'No more hints available'}), 400
    if session.get('points', 0) < HINT_COST:
        return jsonify({'error': f'Not enough Valor to buy a hint (cost {HINT_COST}).', 'points': session.get('points',0)}), 400
    # charge and return next hint
    session['points'] = max(0, session.get('points', 0) - HINT_COST)
    hint_text = hints[used_count]
    used[str(quest_idx)] = used_count + 1
    session['hints_used'] = used
    return jsonify({'hint': hint_text, 'points': session['points'], 'hints_left': len(hints) - used[str(quest_idx)]})


@app.route("/reset", methods=["POST"])
def reset():
    session.clear()
    flash("Your quest has been reset. The night is still young.", "info")
    return redirect(url_for("index"))


@app.route("/skip", methods=["POST"])
def skip():
    initialize_game_state()
    quest_idx = session.get("quest_idx", 0)
    if quest_idx >= len(QUESTS):
        return redirect(url_for("game"))
    cost = SKIP_COST
    if session.get("points", 0) < cost:
        flash(f"Not enough Valor to skip. You need {cost} points.", "warning")
        return redirect(url_for("game"))
    # Deduct valor and advance
    session["points"] = max(0, session.get("points", 0) - cost)
    quest = QUESTS[quest_idx]
    session.setdefault("history", []).append({"quest": quest["title"], "status": "Skipped (paid)"})
    session["quest_idx"] = quest_idx + 1
    flash(f"You paid {cost} Valor and moved on. Use your judgment wisely.", "info")
    return redirect(url_for("game"))


def create_database():
    if os.path.exists(DB_PATH):
        return
    from sqlite3 import connect
    path = os.path.join(BASE_DIR, "db", "schema.sql")
    seed = os.path.join(BASE_DIR, "db", "seeds.sql")
    with connect(DB_PATH) as conn:
        with open(path, "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        with open(seed, "r", encoding="utf-8") as f:
            conn.executescript(f.read())


if __name__ == "__main__":
    os.makedirs(os.path.join(BASE_DIR, "db"), exist_ok=True)
    create_database()
    app.run(debug=True)
