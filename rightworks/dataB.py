import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional

class Database:
    """Handles SQLite database operations for essay grading sessions."""
    
    def __init__(self, db_path: str = "essay_grader.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize database with required tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Sessions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                essay_text TEXT NOT NULL,
                rubric_text TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Messages table for conversation history
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES sessions (id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def create_session(self, essay_text: str, rubric_text: Optional[str] = None) -> int:
        """
        Create a new grading session.
        
        Args:
            essay_text: The student's essay
            rubric_text: Optional rubric for grading
            
        Returns:
            session_id of the newly created session
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO sessions (essay_text, rubric_text)
            VALUES (?, ?)
        """, (essay_text, rubric_text))
        
        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return session_id
    
    def get_session(self, session_id: int) -> Optional[Dict]:
        """
        Retrieve a session by ID.
        
        Args:
            session_id: The session ID
            
        Returns:
            Dictionary with session data or None if not found
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, essay_text, rubric_text, created_at
            FROM sessions
            WHERE id = ?
        """, (session_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'essay_text': row[1],
                'rubric_text': row[2],
                'created_at': row[3]
            }
        return None
    
    def get_current_session(self) -> Optional[Dict]:
        """
        Get the most recent session.
        
        Returns:
            Dictionary with session data or None if no sessions exist
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, essay_text, rubric_text, created_at
            FROM sessions
            ORDER BY created_at DESC
            LIMIT 1
        """)
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'essay_text': row[1],
                'rubric_text': row[2],
                'created_at': row[3]
            }
        return None
    
    def add_message(self, session_id: int, role: str, content: str):
        """
        Add a message to the conversation history.
        
        Args:
            session_id: The session ID
            role: Either 'user' or 'assistant'
            content: The message content
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO messages (session_id, role, content)
            VALUES (?, ?, ?)
        """, (session_id, role, content))
        
        conn.commit()
        conn.close()
    
    def get_conversation_history(self, session_id: int) -> List[Dict]:
        """
        Retrieve all messages for a session.
        
        Args:
            session_id: The session ID
            
        Returns:
            List of message dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT role, content, created_at
            FROM messages
            WHERE session_id = ?
            ORDER BY created_at ASC
        """, (session_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [
            {
                'role': row[0],
                'content': row[1],
                'created_at': row[2]
            }
            for row in rows
        ]
    
    def clear_all_data(self):
        """Clear all sessions and messages (useful for testing)."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM messages")
        cursor.execute("DELETE FROM sessions")
        
        conn.commit()
        conn.close()
