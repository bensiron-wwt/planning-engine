"""
Tests for progress tracking module.

Tests cover progress initialization, loading, saving, updating, and syncing
with planning results.
"""

import pytest
import tempfile
import shutil
from pathlib import Path
from datetime import date, datetime
import pandas as pd
import sys
from unittest.mock import MagicMock

# Mock ortools before importing planning_engine
sys.modules['ortools'] = MagicMock()
sys.modules['ortools.constraint_solver'] = MagicMock()
sys.modules['ortools.constraint_solver.routing_enums_pb2'] = MagicMock()
sys.modules['ortools.constraint_solver.pywrapcp'] = MagicMock()

# Add src to path to import directly
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Import modules directly to avoid circular imports
from planning_engine.progress_tracking import (
    get_progress_csv_path,
    initialize_progress_from_geocoded,
    load_progress,
    save_progress,
    update_site_progress,
    bulk_update_progress,
    sync_progress_with_plan_result
)
from planning_engine.models import SiteProgress


@pytest.fixture
def temp_workspace(monkeypatch, tmp_path):
    """Create a temporary workspace for testing."""
    workspace_dir = tmp_path / "test_workspace"
    workspace_dir.mkdir()
    
    # Mock validate_workspace to return our temp directory
    import planning_engine.progress_tracking as pt_module
    monkeypatch.setattr(pt_module, "validate_workspace", lambda name: workspace_dir)
    
    return workspace_dir


class TestProgressInitialization:
    """Test progress initialization from geocoded sites."""
    
    def test_initialize_progress_no_geocoded_files(self, temp_workspace):
        """Test initialization when no geocoded files exist."""
        count = initialize_progress_from_geocoded("test_workspace")
        
        assert count == 0
    
    def test_initialize_progress_from_single_state(self, temp_workspace):
        """Test initialization from geocoded.csv in a single state."""
        # Create cache structure
        cache_dir = temp_workspace / "cache" / "CA"
        cache_dir.mkdir(parents=True)
        
        # Create geocoded.csv
        geocoded_data = {
            "site_id": ["1", "2", "3"],
            "city": ["San Francisco", "Los Angeles", "San Diego"],
            "street1": ["123 Main St", "456 Oak Ave", "789 Pine Rd"],
            "latitude": [37.7749, 34.0522, 32.7157],
            "longitude": [-122.4194, -118.2437, -117.1611]
        }
        df = pd.DataFrame(geocoded_data)
        df.to_csv(cache_dir / "geocoded.csv", index=False)
        
        # Initialize progress
        count = initialize_progress_from_geocoded("test_workspace")
        
        assert count == 3
        
        # Verify progress file was created
        progress_csv = get_progress_csv_path("test_workspace")
        assert progress_csv.exists()
        
        # Verify content
        response = load_progress("test_workspace")
        assert len(response.progress) == 3
        assert response.total_sites == 3


class TestProgressLoading:
    """Test progress loading and filtering."""
    
    def test_load_progress_no_file(self, temp_workspace):
        """Test loading when progress file doesn't exist."""
        response = load_progress("test_workspace")
        
        assert response.progress == []
        assert response.total_sites == 0
        assert response.by_status == {}
    
    def test_load_progress_with_state_filter(self, temp_workspace):
        """Test loading progress with state filter."""
        # Create progress file with multiple states
        progress_data = [
            SiteProgress(site_id="1", status="pending", state="CA", city="SF", street1="Main"),
            SiteProgress(site_id="2", status="pending", state="CA", city="LA", street1="Oak"),
            SiteProgress(site_id="3", status="pending", state="TX", city="Dallas", street1="Main"),
        ]
        save_progress("test_workspace", progress_data)
        
        # Load with filter
        response = load_progress("test_workspace", state_filter="CA")
        
        assert len(response.progress) == 2
        assert all(p.state == "CA" for p in response.progress)


class TestProgressUpdating:
    """Test progress updating."""
    
    def test_update_site_progress_status(self, temp_workspace):
        """Test updating site status."""
        # Create initial progress
        progress_data = [
            SiteProgress(site_id="1", status="pending", state="CA", city="SF", street1="Main"),
        ]
        save_progress("test_workspace", progress_data)
        
        # Update status
        updated = update_site_progress("test_workspace", "1", status="in_progress")
        
        assert updated.status == "in_progress"
        
        # Verify persistence
        response = load_progress("test_workspace")
        assert response.progress[0].status == "in_progress"
    
    def test_bulk_update_progress(self, temp_workspace):
        """Test bulk updating multiple sites."""
        progress_data = [
            SiteProgress(site_id="1", status="pending", state="CA", city="SF", street1="Main"),
            SiteProgress(site_id="2", status="pending", state="CA", city="LA", street1="Oak"),
            SiteProgress(site_id="3", status="pending", state="CA", city="SD", street1="Pine"),
        ]
        save_progress("test_workspace", progress_data)
        
        # Bulk update
        count = bulk_update_progress(
            "test_workspace",
            ["1", "2"],
            status="in_progress",
            crew_assigned="Team A"
        )
        
        assert count == 2
        
        # Verify updates
        response = load_progress("test_workspace")
        assert response.progress[0].status == "in_progress"
        assert response.progress[0].crew_assigned == "Team A"
        assert response.progress[1].status == "in_progress"
        assert response.progress[2].status == "pending"  # Unchanged
