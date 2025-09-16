import psycopg2
from psycopg2.extras import RealDictCursor
from config import Config

def get_connection():
    """Get database connection"""
    try:
        return psycopg2.connect(
            host=Config.DB_HOST,
            database=Config.DB_NAME,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            port=Config.DB_PORT
        )
    except psycopg2.Error as e:
        print(f"DB Error: {e}")
        return None

class Task:
    @staticmethod
    def init_db():
        """Initialize database"""
        conn = get_connection()
        if conn:
            try:
                cur = conn.cursor()
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS tasks (
                        id SERIAL PRIMARY KEY,
                        title VARCHAR(255) NOT NULL,
                        description TEXT,
                        completed BOOLEAN DEFAULT FALSE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.commit()
                cur.close()
                print("Database initialized!")
            except psycopg2.Error as e:
                print(f"Init error: {e}")
                conn.rollback()
            finally:
                conn.close()
    
    @staticmethod
    def get_all():
        """Get all tasks"""
        conn = get_connection()
        if conn:
            try:
                cur = conn.cursor(cursor_factory=RealDictCursor)
                cur.execute("SELECT * FROM tasks ORDER BY created_at DESC")
                tasks = cur.fetchall()
                cur.close()
                return tasks
            except psycopg2.Error:
                pass
            finally:
                conn.close()
        return []
    
    @staticmethod
    def create(title, description=''):
        """Create new task"""
        conn = get_connection()
        if conn:
            try:
                cur = conn.cursor(cursor_factory=RealDictCursor)
                cur.execute("""
                    INSERT INTO tasks (title, description) 
                    VALUES (%s, %s) 
                    RETURNING *
                """, (title, description))
                task = cur.fetchone()
                conn.commit()
                cur.close()
                return task
            except psycopg2.Error:
                conn.rollback()
            finally:
                conn.close()
        return None
    
    @staticmethod
    def update(task_id, **kwargs):
        """Update task"""
        conn = get_connection()
        if conn:
            try:
                cur = conn.cursor(cursor_factory=RealDictCursor)
                
                fields = []
                values = []
                for key, value in kwargs.items():
                    if key in ['title', 'description', 'completed']:
                        fields.append(f"{key} = %s")
                        values.append(value)
                
                if fields:
                    values.append(task_id)
                    query = f"UPDATE tasks SET {', '.join(fields)} WHERE id = %s RETURNING *"
                    cur.execute(query, values)
                    task = cur.fetchone()
                    conn.commit()
                    cur.close()
                    return task
            except psycopg2.Error:
                conn.rollback()
            finally:
                conn.close()
        return None
    
    @staticmethod
    def delete(task_id):
        """Delete task"""
        conn = get_connection()
        if conn:
            try:
                cur = conn.cursor()
                cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
                success = cur.rowcount > 0
                conn.commit()
                cur.close()
                return success
            except psycopg2.Error:
                conn.rollback()
            finally:
                conn.close()
        return False
