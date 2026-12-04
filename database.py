
import sqlite3


# DATABASE CONNECTION
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "pickleball.db")

def connect_db():
    return sqlite3.connect(DB_PATH)

# CREATE DATABASE TABLES
def create_table():

    conn = connect_db()
    cursor = conn.cursor()

    # PLAYERS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            status TEXT DEFAULT 'OUT'
        )
    """)

    # PLAYER HISTORY TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS player_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER,
            player_name TEXT NOT NULL,
            activity TEXT NOT NULL,
            date_time TEXT DEFAULT (datetime('now', 'localtime'))
        )
    """)

    # MATCHES TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            court_number INTEGER NOT NULL,
            player1_id INTEGER NOT NULL,
            player2_id INTEGER NOT NULL,
            score1 INTEGER DEFAULT 0,
            score2 INTEGER DEFAULT 0,
            winner_id INTEGER,
            status TEXT DEFAULT 'ACTIVE',
            date_time TEXT DEFAULT (datetime('now', 'localtime'))
        )
    """)

    # PREVENT TWO ACTIVE MATCHES ON ONE COURT
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        unique_active_court
        ON matches(court_number)
        WHERE status = 'ACTIVE'
    """)

    conn.commit()
    conn.close()


# SAVE PLAYER HISTORY
def save_history(player_id, player_name, activity):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO player_history
        (player_id, player_name, activity)
        VALUES (?, ?, ?)
    """, (player_id, player_name, activity))

    conn.commit()
    conn.close()


# GET PLAYER HISTORY
def get_history():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT player_name, activity, date_time
        FROM player_history
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    conn.close()

    return records


# DELETE ONE HISTORY
def delete_history(history_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM player_history WHERE id = ?",
        (history_id,)
    )

    conn.commit()
    conn.close()


# DELETE ALL HISTORY
def delete_all_history():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM player_history")

    conn.commit()
    conn.close()



# CREATE NEW MATCH
def create_match(court_number, player1_id, player2_id):

    if court_number not in (1, 2, 3):
        print("ERROR: Invalid court number")
        return None

    if player1_id == player2_id:
        print("ERROR: Same players selected")
        return None

    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute("BEGIN IMMEDIATE")

        # CHECK PLAYERS
        cursor.execute("""
            SELECT id, status
            FROM players
            WHERE id IN (?, ?)
        """, (player1_id, player2_id))

        selected_players = cursor.fetchall()

        if len(selected_players) != 2:
            raise ValueError("One or both players do not exist.")

        if any(p[1] != "IN" for p in selected_players):
            raise ValueError("Both players must be checked in.")

        # CHECK COURT
        cursor.execute("""
            SELECT id FROM matches
            WHERE court_number = ?
            AND status = 'ACTIVE'
        """, (court_number,))

        if cursor.fetchone():
            raise ValueError("Court is already occupied.")

        # CHECK PLAYER ACTIVE MATCH
        cursor.execute("""
            SELECT id FROM matches
            WHERE status = 'ACTIVE'
            AND (
                player1_id IN (?, ?)
                OR player2_id IN (?, ?)
            )
        """, (
            player1_id, player2_id,
            player1_id, player2_id
        ))

        if cursor.fetchone():
            raise ValueError("Player already has an active match.")

        # INSERT MATCH
        cursor.execute("""
            INSERT INTO matches (
                court_number,
                player1_id,
                player2_id
            )
            VALUES (?, ?, ?)
        """, (
            court_number,
            player1_id,
            player2_id
        ))

        match_id = cursor.lastrowid

        conn.commit()

        print("MATCH STARTED:", match_id)

        return match_id

    except (ValueError, sqlite3.Error) as error:

        conn.rollback()
        print("START MATCH ERROR:", error)
        return None

    finally:
        conn.close()



# UPDATE MATCH SCORE
def update_match_score(match_id, score1, score2):

    if score1 < 0 or score2 < 0:
        return False

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT player1_id, player2_id
        FROM matches
        WHERE id = ? AND status = 'ACTIVE'
    """, (match_id,))

    match = cursor.fetchone()

    if match is None:
        conn.close()
        return False

    player1_id = match[0]
    player2_id = match[1]

    winner_id = None

    # CHECK WINNER
    if score1 >= 11 and score1 - score2 >= 2:
        winner_id = player1_id

    elif score2 >= 11 and score2 - score1 >= 2:
        winner_id = player2_id

    # UPDATE MATCH
    if winner_id is not None:

        cursor.execute("""
            UPDATE matches
            SET score1 = ?,
                score2 = ?,
                winner_id = ?,
                status = 'COMPLETED'
            WHERE id = ?
        """, (
            score1,
            score2,
            winner_id,
            match_id
        ))

    else:

        cursor.execute("""
            UPDATE matches
            SET score1 = ?,
                score2 = ?
            WHERE id = ?
        """, (
            score1,
            score2,
            match_id
        ))

    conn.commit()
    conn.close()

    return True


# GET ACTIVE MATCHES
def get_active_matches():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            m.id,
            m.court_number,
            m.player1_id,
            p1.name,
            m.player2_id,
            p2.name,
            m.score1,
            m.score2,
            m.status,
            m.date_time
        FROM matches m
        JOIN players p1 ON m.player1_id = p1.id
        JOIN players p2 ON m.player2_id = p2.id
        WHERE m.status = 'ACTIVE'
        ORDER BY m.court_number
    """)

    records = cursor.fetchall()
    conn.close()

    return records


# GET ALL MATCHES
def get_matches():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            m.id,
            m.court_number,
            p1.name,
            p2.name,
            m.score1,
            m.score2,
            pw.name,
            m.status,
            m.date_time
        FROM matches m
        JOIN players p1 ON m.player1_id = p1.id
        JOIN players p2 ON m.player2_id = p2.id
        LEFT JOIN players pw ON m.winner_id = pw.id
        ORDER BY m.id DESC
    """)

    records = cursor.fetchall()
    conn.close()

    return records


# INITIALIZE DATABASE
create_table()
