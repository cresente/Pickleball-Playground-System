
from database import connect_db, save_history


# ADD NEW PLAYER
def add_player(name):

    if not name.strip():
        return False

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO players (name, status) VALUES (?, ?)",
        (name.strip(), "OUT")
    )

    conn.commit()
    conn.close()

    return True


# GET ALL PLAYERS
def get_players():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM players")
    players = cursor.fetchall()

    conn.close()

    return players


# COUNT PLAYERS INSIDE
def count_inside():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM players WHERE status = 'IN'"
    )

    count = cursor.fetchone()[0]

    conn.close()

    return count


# PLAYER CHECK IN
def check_in(player_id, capacity):

    if count_inside() >= capacity:
        return False

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT name FROM players WHERE id = ? AND status = 'OUT'",
        (player_id,)
    )

    player = cursor.fetchone()

    if player is None:
        conn.close()
        return False

    name = player[0]

    cursor.execute(
        "UPDATE players SET status = 'IN' WHERE id = ?",
        (player_id,)
    )

    conn.commit()
    conn.close()

    save_history(player_id, name, "CHECK IN")

    return True


# PLAYER CHECK OUT
def check_out(player_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT name FROM players WHERE id = ? AND status = 'IN'",
        (player_id,)
    )

    player = cursor.fetchone()

    if player is None:
        conn.close()
        return False

    name = player[0]

    cursor.execute(
        "UPDATE players SET status = 'OUT' WHERE id = ?",
        (player_id,)
    )

    conn.commit()
    conn.close()

    save_history(player_id, name, "CHECK OUT")

    return True
def delete_player(player_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE matches
        SET status = 'CANCELLED'
        WHERE status = 'ACTIVE'
        AND (player1_id = ? OR player2_id = ?)
    """, (player_id, player_id))

    cursor.execute(
        "DELETE FROM players WHERE id = ?",
        (player_id,)
    )

    conn.commit()
    conn.close()