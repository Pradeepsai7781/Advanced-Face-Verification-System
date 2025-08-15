import json
import os
import hashlib
import secrets
import time
from typing import Dict, Optional, Tuple
from datetime import datetime, timedelta

class UserAuth:
    """User authentication and management system"""
    
    def __init__(self, users_file: str = "users.json", sessions_file: str = "sessions.json"):
        self.users_file = users_file
        self.sessions_file = sessions_file
        self.users = self.load_users()
        self.sessions = self.load_sessions()
        self.login_attempts = {}  # Track failed login attempts
        self.max_attempts = 3
        self.lockout_duration = 300  # 5 minutes
    
    def load_users(self) -> Dict:
        """Load users from file or create default admin user"""
        if os.path.exists(self.users_file):
            try:
                with open(self.users_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                print(f"Error loading users from {self.users_file}")
        
        # Create default admin user
        default_users = {
            "admin": {
                "password": self.hash_password("admin123"),
                "role": "admin",
                "email": "admin@example.com",
                "created_at": datetime.now().isoformat(),
                "last_login": None,
                "is_active": True
            }
        }
        self.save_users(default_users)
        return default_users
    
    def load_sessions(self) -> Dict:
        """Load active sessions from file"""
        if os.path.exists(self.sessions_file):
            try:
                with open(self.sessions_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                pass
        return {}
    
    def save_users(self, users: Dict = None) -> None:
        """Save users to file"""
        if users is None:
            users = self.users
        
        try:
            with open(self.users_file, 'w') as f:
                json.dump(users, f, indent=2)
            self.users = users
        except Exception as e:
            print(f"Error saving users: {e}")
    
    def save_sessions(self) -> None:
        """Save sessions to file"""
        try:
            with open(self.sessions_file, 'w') as f:
                json.dump(self.sessions, f, indent=2)
        except Exception as e:
            print(f"Error saving sessions: {e}")
    
    def hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password: str, hashed: str) -> bool:
        """Verify password against hash"""
        return self.hash_password(password) == hashed
    
    def is_account_locked(self, username: str) -> bool:
        """Check if account is locked due to failed login attempts"""
        if username in self.login_attempts:
            attempts, timestamp = self.login_attempts[username]
            if attempts >= self.max_attempts:
                if time.time() - timestamp < self.lockout_duration:
                    return True
                else:
                    # Reset lockout after duration
                    del self.login_attempts[username]
        return False
    
    def record_failed_login(self, username: str) -> None:
        """Record a failed login attempt"""
        if username in self.login_attempts:
            attempts, _ = self.login_attempts[username]
            self.login_attempts[username] = (attempts + 1, time.time())
        else:
            self.login_attempts[username] = (1, time.time())
    
    def authenticate_user(self, username: str, password: str) -> Tuple[bool, Optional[Dict]]:
        """Authenticate user with username and password"""
        # Check if account is locked
        if self.is_account_locked(username):
            return False, {"error": "Account temporarily locked due to multiple failed attempts"}
        
        # Check if user exists
        if username not in self.users:
            self.record_failed_login(username)
            return False, {"error": "Invalid username or password"}
        
        user = self.users[username]
        
        # Check if account is active
        if not user.get("is_active", True):
            return False, {"error": "Account is deactivated"}
        
        # Verify password
        if not self.verify_password(password, user["password"]):
            self.record_failed_login(username)
            return False, {"error": "Invalid username or password"}
        
        # Successful login - reset failed attempts and update last login
        if username in self.login_attempts:
            del self.login_attempts[username]
        
        user["last_login"] = datetime.now().isoformat()
        self.save_users()
        
        return True, user
    
    def create_session(self, username: str) -> str:
        """Create a new session for authenticated user"""
        session_id = secrets.token_urlsafe(32)
        session_data = {
            "username": username,
            "role": self.users[username]["role"],
            "created_at": datetime.now().isoformat(),
            "expires_at": (datetime.now() + timedelta(hours=24)).isoformat()
        }
        
        self.sessions[session_id] = session_data
        self.save_sessions()
        return session_id
    
    def validate_session(self, session_id: str) -> Tuple[bool, Optional[Dict]]:
        """Validate session and return user info if valid"""
        if session_id not in self.sessions:
            return False, None
        
        session = self.sessions[session_id]
        expires_at = datetime.fromisoformat(session["expires_at"])
        
        if datetime.now() > expires_at:
            # Session expired
            del self.sessions[session_id]
            self.save_sessions()
            return False, None
        
        return True, session
    
    def end_session(self, session_id: str) -> None:
        """End a session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            self.save_sessions()
    
    def create_user(self, username: str, password: str, email: str, role: str = "user") -> Tuple[bool, str]:
        """Create a new user account"""
        if username in self.users:
            return False, "Username already exists"
        
        if len(password) < 8:
            return False, "Password must be at least 8 characters long"
        
        if role not in ["user", "admin", "moderator"]:
            return False, "Invalid role specified"
        
        new_user = {
            "password": self.hash_password(password),
            "role": role,
            "email": email,
            "created_at": datetime.now().isoformat(),
            "last_login": None,
            "is_active": True
        }
        
        self.users[username] = new_user
        self.save_users()
        return True, "User created successfully"
    
    def update_user(self, username: str, **kwargs) -> Tuple[bool, str]:
        """Update user information"""
        if username not in self.users:
            return False, "User not found"
        
        allowed_updates = ["email", "role", "is_active"]
        for key, value in kwargs.items():
            if key in allowed_updates:
                self.users[username][key] = value
        
        self.save_users()
        return True, "User updated successfully"
    
    def delete_user(self, username: str) -> Tuple[bool, str]:
        """Delete a user account"""
        if username not in self.users:
            return False, "User not found"
        
        if username == "admin":
            return False, "Cannot delete admin user"
        
        del self.users[username]
        self.save_users()
        return True, "User deleted successfully"
    
    def change_password(self, username: str, old_password: str, new_password: str) -> Tuple[bool, str]:
        """Change user password"""
        if username not in self.users:
            return False, "User not found"
        
        if not self.verify_password(old_password, self.users[username]["password"]):
            return False, "Current password is incorrect"
        
        if len(new_password) < 8:
            return False, "New password must be at least 8 characters long"
        
        self.users[username]["password"] = self.hash_password(new_password)
        self.save_users()
        return True, "Password changed successfully"
    
    def get_user_info(self, username: str) -> Optional[Dict]:
        """Get user information (without password)"""
        if username in self.users:
            user_info = self.users[username].copy()
            user_info.pop("password", None)
            return user_info
        return None
    
    def list_users(self) -> list:
        """List all users (without passwords)"""
        user_list = []
        for username, user_data in self.users.items():
            user_info = {
                "username": username,
                "role": user_data["role"],
                "email": user_data["email"],
                "created_at": user_data["created_at"],
                "last_login": user_data["last_login"],
                "is_active": user_data.get("is_active", True)
            }
            user_list.append(user_info)
        return user_list
    
    def cleanup_expired_sessions(self) -> None:
        """Remove expired sessions"""
        current_time = datetime.now()
        expired_sessions = []
        
        for session_id, session_data in self.sessions.items():
            expires_at = datetime.fromisoformat(session_data["expires_at"])
            if current_time > expires_at:
                expired_sessions.append(session_id)
        
        for session_id in expired_sessions:
            del self.sessions[session_id]
        
        if expired_sessions:
            self.save_sessions()

# Example usage
if __name__ == "__main__":
    auth = UserAuth()
    
    # Create a new user
    success, message = auth.create_user("testuser", "password123", "test@example.com", "user")
    print(f"Create user: {message}")
    
    # Authenticate user
    is_valid, user_info = auth.authenticate_user("testuser", "password123")
    if is_valid:
        print(f"Login successful for {user_info['role']}")
        
        # Create session
        session_id = auth.create_session("testuser")
        print(f"Session created: {session_id[:10]}...")
        
        # Validate session
        is_valid, session = auth.validate_session(session_id)
        print(f"Session valid: {is_valid}")
        
        # End session
        auth.end_session(session_id)
    
    # List users
    users = auth.list_users()
    print(f"Total users: {len(users)}")
    
    # Cleanup expired sessions
    auth.cleanup_expired_sessions()
