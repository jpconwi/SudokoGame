import sqlite3
import json
from datetime import datetime


class DatabaseModel:
    """Database model for Sudoku game following MVC pattern"""

    def __init__(self, db_path="sudoku_data.db"):
        self.db_path = db_path
        self.current_player_id = None
        self.current_player_name = None
        self.init_database()

    def _get_connection(self):
        """Get database connection with timeout to avoid locks"""
        return sqlite3.connect(self.db_path, timeout=10)

    def init_database(self):
        """Create tables if they don't exist"""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Create players table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS players (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    total_score INTEGER DEFAULT 0,
                    games_played INTEGER DEFAULT 0,
                    games_completed INTEGER DEFAULT 0,
                    total_moves INTEGER DEFAULT 0,
                    hints_used INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_played TIMESTAMP
                )
            ''')

            # Create game_sessions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS game_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_id INTEGER,
                    grid_size INTEGER NOT NULL,
                    difficulty REAL DEFAULT 0.5,
                    initial_board TEXT NOT NULL,
                    current_board TEXT NOT NULL,
                    solution_board TEXT NOT NULL,
                    score INTEGER DEFAULT 0,
                    moves INTEGER DEFAULT 0,
                    hints_used INTEGER DEFAULT 0,
                    completed BOOLEAN DEFAULT 0,
                    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    end_time TIMESTAMP,
                    FOREIGN KEY (player_id) REFERENCES players (id)
                )
            ''')

            # Create high_scores table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS high_scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_id INTEGER,
                    username TEXT,
                    grid_size INTEGER NOT NULL,
                    score INTEGER NOT NULL,
                    moves INTEGER NOT NULL,
                    hints_used INTEGER DEFAULT 0,
                    achieved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (player_id) REFERENCES players (id)
                )
            ''')

            # Create achievements table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS achievements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    description TEXT NOT NULL,
                    icon TEXT,
                    requirement_type TEXT NOT NULL,
                    requirement_value INTEGER NOT NULL
                )
            ''')

            # Create player_achievements table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS player_achievements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_id INTEGER,
                    achievement_id INTEGER,
                    unlocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (player_id) REFERENCES players (id),
                    FOREIGN KEY (achievement_id) REFERENCES achievements (id),
                    UNIQUE(player_id, achievement_id)
                )
            ''')

            # Insert default achievements
            self._insert_default_achievements(cursor)

            conn.commit()
        finally:
            if conn:
                conn.close()

    def _insert_default_achievements(self, cursor):
        """Insert default achievements"""
        achievements = [
            ("First Steps", "Complete your first puzzle", "⭐", "games_completed", 1),
            ("Sudoku Novice", "Complete 10 puzzles", "🌟", "games_completed", 10),
            ("Sudoku Master", "Complete 50 puzzles", "🏆", "games_completed", 50),
            ("Speed Demon", "Complete a puzzle in under 50 moves", "⚡", "max_moves", 50),
            ("Hint Resistor", "Complete a puzzle without using hints", "🚫", "hints_used", 0),
            ("Point Collector", "Earn 500 total points", "💰", "total_score", 500),
            ("Perfect Game", "Complete a puzzle with zero mistakes", "✨", "mistakes", 0),
            ("Marathon Player", "Play 100 games", "🎯", "games_played", 100),
        ]

        for name, desc, icon, req_type, req_value in achievements:
            try:
                cursor.execute('''
                    INSERT OR IGNORE INTO achievements 
                    (name, description, icon, requirement_type, requirement_value) 
                    VALUES (?, ?, ?, ?, ?)
                ''', (name, desc, icon, req_type, req_value))
            except:
                pass

    # Player methods
    def create_player(self, username):
        """Create a new player"""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Check if player exists
            cursor.execute('SELECT id FROM players WHERE username = ?', (username,))
            result = cursor.fetchone()

            if result:
                # Player already exists
                self.current_player_id = result[0]
                self.current_player_name = username
                self.update_player_last_played()
                return self.current_player_id
            else:
                # Create new player
                cursor.execute('''
                    INSERT INTO players (username, created_at, last_played)
                    VALUES (?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                ''', (username,))
                conn.commit()
                self.current_player_id = cursor.lastrowid
                self.current_player_name = username
                return self.current_player_id
        except Exception as e:
            print(f"Error in create_player: {e}")
            return None
        finally:
            if conn:
                conn.close()

    def get_player(self, player_id=None):
        """Get player info"""
        if player_id is None:
            player_id = self.current_player_id

        if not player_id:
            return None

        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, username, total_score, games_played, games_completed, 
                       total_moves, hints_used, created_at, last_played
                FROM players WHERE id = ?
            ''', (player_id,))
            result = cursor.fetchone()

            if result:
                return {
                    'id': result[0],
                    'username': result[1],
                    'total_score': result[2],
                    'games_played': result[3],
                    'games_completed': result[4],
                    'total_moves': result[5],
                    'hints_used': result[6],
                    'created_at': result[7],
                    'last_played': result[8]
                }
            return None
        finally:
            if conn:
                conn.close()

    def update_player_stats(self, score, moves, hints, completed=False):
        """Update player statistics"""
        if not self.current_player_id:
            return

        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Get current stats
            cursor.execute('''
                SELECT total_score, games_played, games_completed, total_moves, hints_used
                FROM players WHERE id = ?
            ''', (self.current_player_id,))
            current = cursor.fetchone()

            if current:
                total_score = current[0] + score
                games_played = current[1] + 1
                games_completed = current[2] + (1 if completed else 0)
                total_moves = current[3] + moves
                hints_used = current[4] + hints

                cursor.execute('''
                    UPDATE players SET 
                        total_score = ?, 
                        games_played = ?, 
                        games_completed = ?, 
                        total_moves = ?, 
                        hints_used = ?,
                        last_played = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (total_score, games_played, games_completed, total_moves, hints_used, self.current_player_id))

                conn.commit()
        finally:
            if conn:
                conn.close()

    def update_player_last_played(self):
        """Update last played timestamp"""
        if not self.current_player_id:
            return

        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE players SET last_played = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (self.current_player_id,))
            conn.commit()
        finally:
            if conn:
                conn.close()

    # Game session methods
    def save_game_session(self, grid_size, initial_board, current_board, solution_board,
                         score=0, moves=0, hints_used=0, completed=False):
        """Save a game session"""
        if not self.current_player_id:
            return None

        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Convert boards to JSON strings
            initial_json = json.dumps(initial_board)
            current_json = json.dumps(current_board)
            solution_json = json.dumps(solution_board)

            cursor.execute('''
                INSERT INTO game_sessions 
                (player_id, grid_size, initial_board, current_board, solution_board, 
                 score, moves, hints_used, completed, end_time)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 
                        CASE WHEN ? = 1 THEN CURRENT_TIMESTAMP ELSE NULL END)
            ''', (self.current_player_id, grid_size, initial_json, current_json, solution_json,
                  score, moves, hints_used, 1 if completed else 0, 1 if completed else 0))

            session_id = cursor.lastrowid
            conn.commit()
            return session_id
        finally:
            if conn:
                conn.close()

    def get_active_session(self):
        """Get the most recent active game session"""
        if not self.current_player_id:
            return None

        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, grid_size, initial_board, current_board, solution_board,
                       score, moves, hints_used, start_time
                FROM game_sessions 
                WHERE player_id = ? AND completed = 0
                ORDER BY start_time DESC LIMIT 1
            ''', (self.current_player_id,))

            result = cursor.fetchone()

            if result:
                return {
                    'id': result[0],
                    'grid_size': result[1],
                    'initial_board': json.loads(result[2]),
                    'current_board': json.loads(result[3]),
                    'solution_board': json.loads(result[4]),
                    'score': result[5],
                    'moves': result[6],
                    'hints_used': result[7],
                    'start_time': result[8]
                }
            return None
        finally:
            if conn:
                conn.close()

    def update_game_session(self, session_id, current_board, score, moves, hints_used, completed=False):
        """Update an existing game session"""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            current_json = json.dumps(current_board)

            cursor.execute('''
                UPDATE game_sessions SET
                    current_board = ?,
                    score = ?,
                    moves = ?,
                    hints_used = ?,
                    completed = ?,
                    end_time = CASE WHEN ? = 1 THEN CURRENT_TIMESTAMP ELSE end_time END
                WHERE id = ?
            ''', (current_json, score, moves, hints_used, 1 if completed else 0,
                  1 if completed else 0, session_id))

            conn.commit()
        finally:
            if conn:
                conn.close()

    # High scores methods
    def save_high_score(self, grid_size, score, moves, hints_used=0):
        """Save a high score"""
        if not self.current_player_id or not self.current_player_name:
            return

        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO high_scores 
                (player_id, username, grid_size, score, moves, hints_used)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (self.current_player_id, self.current_player_name, grid_size, score, moves, hints_used))

            conn.commit()
        finally:
            if conn:
                conn.close()

    def get_high_scores(self, grid_size=None, limit=10):
        """Get high scores"""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            if grid_size:
                cursor.execute('''
                    SELECT username, grid_size, score, moves, hints_used, achieved_at
                    FROM high_scores 
                    WHERE grid_size = ?
                    ORDER BY score DESC, moves ASC
                    LIMIT ?
                ''', (grid_size, limit))
            else:
                cursor.execute('''
                    SELECT username, grid_size, score, moves, hints_used, achieved_at
                    FROM high_scores 
                    ORDER BY score DESC, moves ASC
                    LIMIT ?
                ''', (limit,))

            results = cursor.fetchall()

            return [{
                'username': r[0],
                'grid_size': r[1],
                'score': r[2],
                'moves': r[3],
                'hints_used': r[4],
                'achieved_at': r[5]
            } for r in results]
        finally:
            if conn:
                conn.close()

    # Achievements methods
    def check_achievements(self):
        """Check and unlock achievements based on player stats"""
        if not self.current_player_id:
            return []

        player = self.get_player()
        if not player:
            return []

        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Get all achievements
            cursor.execute('SELECT id, name, description, icon, requirement_type, requirement_value FROM achievements')
            all_achievements = cursor.fetchall()

            # Get already unlocked achievements
            cursor.execute('SELECT achievement_id FROM player_achievements WHERE player_id = ?', (self.current_player_id,))
            unlocked = {r[0] for r in cursor.fetchall()}

            new_achievements = []

            for ach in all_achievements:
                ach_id, name, desc, icon, req_type, req_value = ach

                if ach_id in unlocked:
                    continue

                # Check if requirement is met
                met = False
                if req_type == 'games_completed' and player['games_completed'] >= req_value:
                    met = True
                elif req_type == 'games_played' and player['games_played'] >= req_value:
                    met = True
                elif req_type == 'total_score' and player['total_score'] >= req_value:
                    met = True
                elif req_type == 'hints_used' and player['hints_used'] <= req_value:
                    met = True
                elif req_type == 'max_moves' and player['total_moves'] <= req_value:
                    met = True

                if met:
                    # Unlock achievement
                    cursor.execute('''
                        INSERT INTO player_achievements (player_id, achievement_id)
                        VALUES (?, ?)
                    ''', (self.current_player_id, ach_id))

                    new_achievements.append({
                        'name': name,
                        'description': desc,
                        'icon': icon
                    })

            conn.commit()
            return new_achievements
        finally:
            if conn:
                conn.close()

    def get_player_achievements(self):
        """Get all achievements for current player"""
        if not self.current_player_id:
            return []

        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute('''
                SELECT a.name, a.description, a.icon, pa.unlocked_at
                FROM player_achievements pa
                JOIN achievements a ON pa.achievement_id = a.id
                WHERE pa.player_id = ?
                ORDER BY pa.unlocked_at DESC
            ''', (self.current_player_id,))

            results = cursor.fetchall()

            return [{
                'name': r[0],
                'description': r[1],
                'icon': r[2],
                'unlocked_at': r[3]
            } for r in results]
        finally:
            if conn:
                conn.close()

    def get_player_stats(self):
        """Get comprehensive player stats"""
        player = self.get_player()
        if not player:
            return None

        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Get best score
            cursor.execute('''
                SELECT MAX(score) FROM high_scores WHERE player_id = ?
            ''', (self.current_player_id,))
            best_score = cursor.fetchone()[0] or 0

            # Get favorite grid size
            cursor.execute('''
                SELECT grid_size, COUNT(*) as count
                FROM game_sessions
                WHERE player_id = ?
                GROUP BY grid_size
                ORDER BY count DESC
                LIMIT 1
            ''', (self.current_player_id,))
            fav = cursor.fetchone()
            favorite_size = fav[0] if fav else None

            # Get achievements count
            cursor.execute('''
                SELECT COUNT(*) FROM player_achievements WHERE player_id = ?
            ''', (self.current_player_id,))
            achievements_count = cursor.fetchone()[0]

            return {
                **player,
                'best_score': best_score,
                'favorite_size': favorite_size,
                'achievements_count': achievements_count
            }
        finally:
            if conn:
                conn.close()