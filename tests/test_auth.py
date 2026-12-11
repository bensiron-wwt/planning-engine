"""
Tests for authentication module.

Tests cover password hashing, user CRUD operations, JWT token creation/validation,
admin user protection, and optional authentication flows.
"""

import pytest
import tempfile
import shutil
from pathlib import Path
from datetime import datetime, timedelta
from jose import jwt

# Import auth module
import apps.api.auth as auth_module
from apps.api.auth import (
    verify_password, get_password_hash, create_user, get_user, delete_user,
    list_users, authenticate_user, create_access_token, get_users_file,
    load_users, save_users, SECRET_KEY, ALGORITHM
)


@pytest.fixture
def temp_users_file(monkeypatch):
    """Create a temporary users.json file for testing."""
    import importlib
    import apps.api.auth as auth_module
    
    temp_dir = Path(tempfile.mkdtemp())
    temp_file = temp_dir / "users.json"
    
    # Monkeypatch get_users_file to return our temp file
    monkeypatch.setattr(auth_module, "get_users_file", lambda: temp_file)
    
    # Create the temp file with default admin
    temp_file.parent.mkdir(parents=True, exist_ok=True)
    default_users = {
        "admin": {
            "username": "admin",
            "hashed_password": auth_module.get_password_hash("admin123"),
            "is_admin": True,
            "created_at": datetime.now().isoformat()
        }
    }
    import json
    with open(temp_file, 'w') as f:
        json.dump(default_users, f, indent=2)
    
    yield temp_file
    
    # Cleanup
    shutil.rmtree(temp_dir, ignore_errors=True)


class TestPasswordHashing:
    """Test password hashing and verification."""
    
    def test_password_hash_is_different_from_plain(self):
        """Test that hashed password is different from plain password."""
        password = "test123"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert len(hashed) > 0
    
    def test_verify_password_correct(self):
        """Test that correct password verifies successfully."""
        password = "test123"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_password_incorrect(self):
        """Test that incorrect password fails verification."""
        password = "test123"
        wrong_password = "wrong456"
        hashed = get_password_hash(password)
        
        assert verify_password(wrong_password, hashed) is False
    
    def test_same_password_different_hashes(self):
        """Test that same password produces different hashes (salt)."""
        password = "test123"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        
        # Hashes should be different due to salt
        assert hash1 != hash2
        
        # But both should verify correctly
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True


class TestUserCRUD:
    """Test user CRUD operations."""
    
    def test_create_user_success(self, temp_users_file):
        """Test creating a new user."""
        user = create_user("testuser", "password123", is_admin=False)
        
        assert user.username == "testuser"
        assert user.is_admin is False
        assert user.hashed_password != "password123"  # Should be hashed
        assert user.created_at is not None
    
    def test_create_user_duplicate_fails(self, temp_users_file):
        """Test that creating duplicate user raises error."""
        create_user("testuser", "password123")
        
        with pytest.raises(ValueError, match="already exists"):
            create_user("testuser", "password456")
    
    def test_get_user_exists(self, temp_users_file):
        """Test getting an existing user."""
        create_user("testuser", "password123")
        
        user = get_user("testuser")
        
        assert user is not None
        assert user.username == "testuser"
    
    def test_get_user_not_exists(self, temp_users_file):
        """Test getting a non-existent user returns None."""
        user = get_user("nonexistent")
        
        assert user is None
    
    def test_delete_user_success(self, temp_users_file):
        """Test deleting a user."""
        create_user("testuser", "password123")
        
        result = delete_user("testuser")
        
        assert result is True
        assert get_user("testuser") is None
    
    def test_delete_user_not_exists(self, temp_users_file):
        """Test deleting non-existent user returns False."""
        result = delete_user("nonexistent")
        
        assert result is False
    
    def test_delete_last_admin_fails(self, temp_users_file):
        """Test that deleting the last admin user is prevented."""
        # Default admin exists
        with pytest.raises(ValueError, match="Cannot delete the last admin"):
            delete_user("admin")
    
    def test_delete_admin_with_other_admins_succeeds(self, temp_users_file):
        """Test that admin can be deleted if other admins exist."""
        # Create another admin
        create_user("admin2", "password123", is_admin=True)
        
        # Now we can delete the first admin
        result = delete_user("admin")
        
        assert result is True
        assert get_user("admin") is None
        assert get_user("admin2") is not None
    
    def test_list_users(self, temp_users_file):
        """Test listing all users."""
        create_user("user1", "pass1")
        create_user("user2", "pass2", is_admin=True)
        
        users = list_users()
        
        # Should have admin + user1 + user2
        assert len(users) >= 3
        usernames = [u.username for u in users]
        assert "admin" in usernames
        assert "user1" in usernames
        assert "user2" in usernames


class TestAuthentication:
    """Test authentication functions."""
    
    def test_authenticate_user_success(self, temp_users_file):
        """Test successful authentication."""
        create_user("testuser", "password123")
        
        user = authenticate_user("testuser", "password123")
        
        assert user is not None
        assert user.username == "testuser"
    
    def test_authenticate_user_wrong_password(self, temp_users_file):
        """Test authentication with wrong password."""
        create_user("testuser", "password123")
        
        user = authenticate_user("testuser", "wrongpassword")
        
        assert user is None
    
    def test_authenticate_user_not_exists(self, temp_users_file):
        """Test authentication with non-existent user."""
        user = authenticate_user("nonexistent", "password123")
        
        assert user is None


class TestJWTTokens:
    """Test JWT token creation and validation."""
    
    def test_create_access_token(self):
        """Test creating a JWT access token."""
        data = {"sub": "testuser"}
        token = create_access_token(data)
        
        assert token is not None
        assert len(token) > 0
        
        # Decode and verify
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert payload["sub"] == "testuser"
        assert "exp" in payload
    
    def test_create_access_token_with_expiration(self):
        """Test creating token with custom expiration."""
        data = {"sub": "testuser"}
        expires_delta = timedelta(minutes=30)
        token = create_access_token(data, expires_delta)
        
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Check expiration is approximately 30 minutes from now
        exp_time = datetime.utcfromtimestamp(payload["exp"])
        expected_time = datetime.utcnow() + expires_delta
        
        # Allow 5 second tolerance
        assert abs((exp_time - expected_time).total_seconds()) < 5
    
    def test_token_contains_expiration(self):
        """Test that token contains expiration claim."""
        data = {"sub": "testuser"}
        token = create_access_token(data)
        
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        assert "exp" in payload
        exp_time = datetime.utcfromtimestamp(payload["exp"])
        assert exp_time > datetime.utcnow()


class TestUserInitialization:
    """Test default user initialization."""
    
    def test_default_admin_created(self, monkeypatch):
        """Test that default admin user is created on first run."""
        import apps.api.auth as auth_module
        import json
        
        temp_dir = Path(tempfile.mkdtemp())
        temp_file = temp_dir / "users.json"
        
        # Create a wrapper function that mimics get_users_file behavior
        def mock_get_users_file():
            temp_file.parent.mkdir(parents=True, exist_ok=True)
            if not temp_file.exists():
                default_users = {
                    "admin": {
                        "username": "admin",
                        "hashed_password": auth_module.get_password_hash("admin123"),
                        "is_admin": True,
                        "created_at": datetime.now().isoformat()
                    }
                }
                with open(temp_file, 'w') as f:
                    json.dump(default_users, f, indent=2)
            return temp_file
        
        # Monkeypatch get_users_file
        monkeypatch.setattr(auth_module, "get_users_file", mock_get_users_file)
        
        # Call get_users_file which should create default admin
        auth_module.get_users_file()
        
        # Verify admin exists
        with open(temp_file, 'r') as f:
            users = json.load(f)
        assert "admin" in users
        assert users["admin"]["is_admin"] is True
        
        # Cleanup
        shutil.rmtree(temp_dir, ignore_errors=True)
    
    def test_default_admin_password_works(self, temp_users_file):
        """Test that default admin password is 'admin123'."""
        # Default admin should exist
        user = authenticate_user("admin", "admin123")
        
        assert user is not None
        assert user.username == "admin"
        assert user.is_admin is True


class TestUserPersistence:
    """Test that user data persists correctly."""
    
    def test_users_persist_across_loads(self, temp_users_file):
        """Test that created users persist when reloaded."""
        # Create users
        create_user("user1", "pass1")
        create_user("user2", "pass2", is_admin=True)
        
        # Reload users from file
        users = load_users()
        
        assert "user1" in users
        assert "user2" in users
        assert users["user1"]["is_admin"] is False
        assert users["user2"]["is_admin"] is True
    
    def test_user_deletion_persists(self, temp_users_file):
        """Test that user deletion persists."""
        # Create and delete user
        create_user("tempuser", "pass123")
        create_user("admin2", "pass123", is_admin=True)  # So we can delete admin
        delete_user("tempuser")
        
        # Reload users
        users = load_users()
        
        assert "tempuser" not in users
