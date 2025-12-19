import os
import psycopg2
from psycopg2 import Error # Library/ python driver for postgres 
from config import db_password
from password_utils import hash_password, verify_password

class AuthManager:
    def __init__(self):
        self.conn = None
        self.user_id = None
        self.username = None
        self.role = None
        self.current_user_role = None
    

    def connect_db(self):
        """Connect to database"""
        try:
            pw = os.environ.get("DB_PASSWORD", db_password)
            self.conn = psycopg2.connect(
                dbname="studentdb",
                user="postgres",
                password=pw,
                host="localhost",
                port="5432"
            )
            return True
        except Error as e:
            print(f"❌ Connection error: {e}")
            return False
    
    def login(self, username, password):
        """Authenticate user"""
        if not self.connect_db():
            return False, "Database connection failed"
        
        try:
            cur = self.conn.cursor()
            cur.execute(
                "SELECT user_id, password, role FROM users WHERE username = %s",
                (username,)
            )
            result = cur.fetchone()
            cur.close()
            
            if not result:
                return False, "User not found"
            
            user_id, hashed_pwd, role = result
            # Normalize role to lowercase to make role checks consistent
            if isinstance(role, str):
                role = role.strip().lower()
            
            if not verify_password(password, hashed_pwd):
                return False, "Invalid password"
            
            self.user_id = user_id
            self.username = username
            self.role = role

            return True, f"Welcome {username}!"
        
        except Error as e:
            return False, f"Login error: {e}"
        
        finally:
            if self.conn:
                self.conn.close()
    
    def register_user(self, username, password, role):
        """Register new user"""
        if not self.connect_db():
            return False, "Database connection failed"
        
        try:
            cur = self.conn.cursor()
            hashed_pwd = hash_password(password)
            
            cur.execute(
                "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                (username, hashed_pwd, role)
            )
            self.conn.commit()
            cur.close()
            
            return True, "User registered successfully"
        
        except Error as e:
            return False, f"Registration error: {e}"
        
        finally:
            if self.conn:
                self.conn.close()
    
    def is_authenticated(self):
        """Check if user is logged in"""
        return self.user_id is not None