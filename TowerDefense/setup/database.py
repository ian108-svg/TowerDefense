import sqlite3

DB_PATH = "setup/tower_defense.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS games (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER,
            wave_reached INTEGER,
            enemies_killed INTEGER,
            final_money INTEGER,
            outcome TEXT,
            played_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (player_id) REFERENCES players(id)
        );
    """)
    conn.commit()
    conn.close()

def save_game(player_name, wave_reached, enemies_killed, final_money, outcome):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Get or create player
    cursor.execute("SELECT id FROM players WHERE name = ?", (player_name,))
    player = cursor.fetchone()
    if player is None:
        cursor.execute("INSERT INTO players (name) VALUES (?)", (player_name,))
        player_id = cursor.lastrowid
    else:
        player_id = player[0]

    # Save game result
    cursor.execute("""
        INSERT INTO games (player_id, wave_reached, enemies_killed, final_money, outcome)
        VALUES (?, ?, ?, ?, ?)
    """, (player_id, wave_reached, enemies_killed, final_money, outcome))

    conn.commit()
    conn.close()

def get_leaderboard():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.name, g.wave_reached, g.enemies_killed, g.outcome, g.played_at
        FROM games g
        JOIN players p ON g.player_id = p.id
        ORDER BY g.wave_reached DESC, g.enemies_killed DESC
        LIMIT 10
    """)
    results = cursor.fetchall()
    conn.close()
    return results

def get_top_scores():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.name, g.wave_reached, g.enemies_killed
        FROM games g
        JOIN players p ON g.player_id = p.id
        ORDER BY g.wave_reached DESC, g.enemies_killed DESC
        LIMIT 3
    """)
    results = cursor.fetchall()
    conn.close()
    return results

