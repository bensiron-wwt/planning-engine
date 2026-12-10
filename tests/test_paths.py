"""Unit tests for planning_engine.paths module.

Tests cover:
- Project root discovery from various starting points
- Username context handling (set/get/clear)
- Workspace path generation with and without user context
- Path sanitization and security (path traversal prevention)
- Error handling for invalid inputs
"""

import pytest
import sys
from pathlib import Path
import importlib.util

# Import paths module directly without triggering package __init__.py
paths_file = Path(__file__).parent.parent / "src" / "planning_engine" / "paths.py"
spec = importlib.util.spec_from_file_location("paths", paths_file)
paths = importlib.util.module_from_spec(spec)
spec.loader.exec_module(paths)

# Extract the functions we need
get_project_root = paths.get_project_root
get_workspace_path = paths.get_workspace_path
set_current_username = paths.set_current_username
get_current_username = paths.get_current_username
clear_current_username = paths.clear_current_username


class TestProjectRoot:
    """Tests for get_project_root() function."""
    
    def test_get_project_root_returns_path(self):
        """Test that get_project_root returns a valid Path object."""
        root = get_project_root()
        assert isinstance(root, Path)
        assert root.exists()
    
    def test_project_root_contains_expected_markers(self):
        """Test that project root contains expected files/directories."""
        root = get_project_root()
        
        # Should be able to find src directory from root
        # When no username context, root is the actual project root
        if get_current_username() is None:
            assert (root / "src").exists() or (root / "pyproject.toml").exists()
    
    def test_project_root_is_absolute(self):
        """Test that returned path is absolute."""
        root = get_project_root()
        assert root.is_absolute()
    
    def test_project_root_consistent_across_calls(self):
        """Test that multiple calls return the same root."""
        root1 = get_project_root()
        root2 = get_project_root()
        assert root1 == root2


class TestUsernameContext:
    """Tests for username context management."""
    
    def setup_method(self):
        """Clear username context before each test."""
        clear_current_username()
    
    def teardown_method(self):
        """Clear username context after each test."""
        clear_current_username()
    
    def test_get_current_username_default_none(self):
        """Test that username context defaults to None."""
        username = get_current_username()
        assert username is None
    
    def test_set_and_get_current_username(self):
        """Test setting and retrieving username context."""
        set_current_username("testuser")
        assert get_current_username() == "testuser"
    
    def test_clear_current_username(self):
        """Test clearing username context."""
        set_current_username("testuser")
        assert get_current_username() == "testuser"
        
        clear_current_username()
        assert get_current_username() is None
    
    def test_username_context_affects_project_root(self):
        """Test that username context changes project root path."""
        # Get root without username
        root_no_user = get_project_root()
        
        # Set username and get root again
        set_current_username("alice")
        root_with_user = get_project_root()
        
        # With username, root should include data/username
        assert "alice" in str(root_with_user)
        assert root_with_user != root_no_user
        
        # Clear and verify it returns to original
        clear_current_username()
        root_cleared = get_project_root()
        assert root_cleared == root_no_user


class TestWorkspacePath:
    """Tests for get_workspace_path() function."""
    
    def setup_method(self):
        """Clear username context before each test."""
        clear_current_username()
    
    def teardown_method(self):
        """Clear username context after each test."""
        clear_current_username()
    
    def test_get_workspace_path_basic(self):
        """Test basic workspace path generation."""
        workspace_path = get_workspace_path("my_workspace")
        
        assert isinstance(workspace_path, Path)
        assert "workspace" in str(workspace_path)
        assert "my_workspace" in str(workspace_path)
    
    def test_workspace_path_without_username_context(self):
        """Test workspace path structure without username context."""
        workspace_path = get_workspace_path("test_workspace")
        
        # Should be: {project_root}/data/workspace/{workspace_name}
        assert workspace_path.name == "test_workspace"
        assert workspace_path.parent.name == "workspace"
        assert workspace_path.parent.parent.name == "data"
    
    def test_workspace_path_with_username_context(self):
        """Test workspace path structure with username context."""
        set_current_username("bob")
        workspace_path = get_workspace_path("test_workspace")
        
        # Should be: {project_root}/data/{username}/workspace/{workspace_name}
        assert workspace_path.name == "test_workspace"
        assert workspace_path.parent.name == "workspace"
        assert "bob" in str(workspace_path)
    
    def test_workspace_path_sanitizes_name(self):
        """Test that workspace names are sanitized."""
        # Test various dangerous inputs
        test_cases = [
            ("test/../../../etc/passwd", "testetcpasswd"),
            ("test/../../etc", "testetc"),
            ("../../../root", "root"),
            ("test...workspace", "testworkspace"),
            ("test/workspace", "testworkspace"),
            ("test\\workspace", "testworkspace"),
            ("test@workspace", "testworkspace"),
            ("test workspace", "testworkspace"),
            ("test!@#$%workspace", "testworkspace"),
        ]
        
        for dangerous_name, expected_sanitized in test_cases:
            workspace_path = get_workspace_path(dangerous_name)
            assert workspace_path.name == expected_sanitized
            assert ".." not in str(workspace_path)
            assert "/" not in workspace_path.name
            assert "\\" not in workspace_path.name
    
    def test_workspace_path_removes_leading_trailing_special_chars(self):
        """Test that leading/trailing underscores and hyphens are removed."""
        test_cases = [
            ("___test___", "test"),
            ("---test---", "test"),
            ("_-_test_-_", "test"),
        ]
        
        for input_name, expected_name in test_cases:
            workspace_path = get_workspace_path(input_name)
            assert workspace_path.name == expected_name
    
    def test_workspace_path_allows_valid_characters(self):
        """Test that valid characters are preserved."""
        valid_names = [
            "test_workspace",
            "test-workspace",
            "TestWorkspace123",
            "workspace_123",
            "my-test-workspace-2024",
        ]
        
        for name in valid_names:
            workspace_path = get_workspace_path(name)
            # Should preserve alphanumeric, underscore, and hyphen
            assert all(c.isalnum() or c in "_-" for c in workspace_path.name)
    
    def test_workspace_path_empty_name_raises_error(self):
        """Test that empty workspace names raise ValueError."""
        with pytest.raises(ValueError, match="Workspace name cannot be empty"):
            get_workspace_path("")
        
        with pytest.raises(ValueError, match="Workspace name cannot be empty"):
            get_workspace_path("   ")
    
    def test_workspace_path_only_invalid_chars_raises_error(self):
        """Test that names with only invalid characters raise ValueError."""
        # These will raise "Workspace name cannot be empty" because they're whitespace
        empty_after_strip = [
            "   ",
        ]
        
        for invalid_name in empty_after_strip:
            with pytest.raises(ValueError, match="Workspace name cannot be empty"):
                get_workspace_path(invalid_name)
        
        # These will raise "Invalid workspace name" because they become empty after sanitization
        invalid_after_sanitization = [
            "///",
            "...",
            "@@@",
            "!!!",
            "___",  # Only underscores that get stripped
            "---",  # Only hyphens that get stripped
        ]
        
        for invalid_name in invalid_after_sanitization:
            with pytest.raises(ValueError, match="Invalid workspace name"):
                get_workspace_path(invalid_name)
    
    def test_workspace_path_prevents_path_traversal(self):
        """Test that path traversal attacks are prevented."""
        dangerous_inputs = [
            "../../../etc/passwd",
            "..\\..\\..\\windows\\system32",
            "test/../../sensitive",
            "./../data",
        ]
        
        for dangerous_input in dangerous_inputs:
            workspace_path = get_workspace_path(dangerous_input)
            
            # Verify no ".." in the final path
            assert ".." not in str(workspace_path)
            
            # Verify path is still under workspace directory
            assert "workspace" in str(workspace_path)
            
            # Verify the workspace name doesn't contain path separators
            assert "/" not in workspace_path.name
            assert "\\" not in workspace_path.name
    
    def test_workspace_path_consistent_for_same_input(self):
        """Test that same input produces same output."""
        path1 = get_workspace_path("consistent_test")
        path2 = get_workspace_path("consistent_test")
        assert path1 == path2
    
    def test_workspace_path_different_for_different_users(self):
        """Test that workspace paths differ based on username context."""
        # Get path without username
        clear_current_username()
        path_no_user = get_workspace_path("shared_workspace")
        
        # Get path with username alice
        set_current_username("alice")
        path_alice = get_workspace_path("shared_workspace")
        
        # Get path with username bob
        set_current_username("bob")
        path_bob = get_workspace_path("shared_workspace")
        
        # All three should be different
        assert path_no_user != path_alice
        assert path_alice != path_bob
        assert path_no_user != path_bob
        
        # But all should end with the same workspace name
        assert path_no_user.name == "shared_workspace"
        assert path_alice.name == "shared_workspace"
        assert path_bob.name == "shared_workspace"


class TestSecurityEdgeCases:
    """Tests for security-critical edge cases."""
    
    def setup_method(self):
        """Clear username context before each test."""
        clear_current_username()
    
    def teardown_method(self):
        """Clear username context after each test."""
        clear_current_username()
    
    def test_null_bytes_removed(self):
        """Test that null bytes are removed from workspace names."""
        # Null bytes can be used in some path traversal attacks
        workspace_path = get_workspace_path("test\x00workspace")
        assert "\x00" not in str(workspace_path)
        assert workspace_path.name == "testworkspace"
    
    def test_unicode_path_separators_removed(self):
        """Test that unicode path separators are removed."""
        # Unicode has various path separator characters
        workspace_path = get_workspace_path("test\u2044workspace")  # Fraction slash
        assert "\u2044" not in workspace_path.name
    
    def test_very_long_workspace_name(self):
        """Test handling of very long workspace names."""
        # Create a very long name (1000 characters)
        long_name = "a" * 1000
        workspace_path = get_workspace_path(long_name)
        
        # Should still work and be sanitized
        assert isinstance(workspace_path, Path)
        assert workspace_path.name == long_name  # All valid chars preserved
    
    def test_workspace_name_with_dots_only_in_middle(self):
        """Test that dots in the middle are removed but name is valid."""
        workspace_path = get_workspace_path("test.workspace.name")
        assert workspace_path.name == "testworkspacename"
        assert "." not in workspace_path.name
    
    def test_mixed_case_preserved(self):
        """Test that mixed case is preserved in workspace names."""
        workspace_path = get_workspace_path("MyTestWorkspace")
        assert workspace_path.name == "MyTestWorkspace"
    
    def test_numeric_only_workspace_name(self):
        """Test that numeric-only workspace names are valid."""
        workspace_path = get_workspace_path("12345")
        assert workspace_path.name == "12345"
    
    def test_workspace_name_with_special_chars_becomes_valid(self):
        """Test that names with special chars are sanitized to valid names."""
        # Input has special chars but also valid chars
        workspace_path = get_workspace_path("my@special#workspace!")
        assert workspace_path.name == "myspecialworkspace"
        
        # Verify no special characters remain
        assert all(c.isalnum() or c in "_-" for c in workspace_path.name)


class TestIntegration:
    """Integration tests combining multiple functions."""
    
    def setup_method(self):
        """Clear username context before each test."""
        clear_current_username()
    
    def teardown_method(self):
        """Clear username context after each test."""
        clear_current_username()
    
    def test_full_workflow_without_username(self):
        """Test complete workflow without username context."""
        # Get project root
        root = get_project_root()
        assert root.exists()
        
        # Get workspace path
        workspace = get_workspace_path("integration_test")
        
        # Verify workspace is under project root
        assert str(workspace).startswith(str(root))
        
        # Verify structure: {root}/data/workspace/{name}
        assert workspace.name == "integration_test"
        assert "workspace" in str(workspace)
    
    def test_full_workflow_with_username(self):
        """Test complete workflow with username context."""
        # Set username
        set_current_username("charlie")
        
        # Get project root (should include username)
        root = get_project_root()
        assert "charlie" in str(root)
        
        # Get workspace path
        workspace = get_workspace_path("integration_test")
        
        # Verify workspace includes username in path
        assert "charlie" in str(workspace)
        assert workspace.name == "integration_test"
        
        # Clear username
        clear_current_username()
        
        # Get workspace again - should be different
        workspace_no_user = get_workspace_path("integration_test")
        assert workspace != workspace_no_user
    
    def test_switching_users(self):
        """Test switching between different users."""
        workspaces = {}
        
        # Create workspace paths for different users
        for username in ["alice", "bob", "charlie"]:
            set_current_username(username)
            workspaces[username] = get_workspace_path("shared_project")
        
        # All should be different
        assert len(set(workspaces.values())) == 3
        
        # All should contain their respective usernames
        for username, workspace in workspaces.items():
            assert username in str(workspace)
            assert workspace.name == "shared_project"
