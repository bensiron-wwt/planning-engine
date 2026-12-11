"""Unit tests for load_sites functionality."""

import pytest
import pandas as pd
from pathlib import Path
from planning_engine.load_sites import load_sites_from_workspace
from planning_engine.models import Site


class TestLoadSitesFromWorkspace:
    """Tests for load_sites_from_workspace function."""
    
    def test_load_sites_workspace_not_exists(self, tmp_path):
        """Test that loading from non-existent workspace raises FileNotFoundError."""
        # Mock get_workspace_path to return non-existent path
        import planning_engine.load_sites as ls
        original_get_path = ls.get_workspace_path
        ls.get_workspace_path = lambda name: tmp_path / "nonexistent"
        
        try:
            with pytest.raises(FileNotFoundError, match="Workspace .* does not exist"):
                load_sites_from_workspace("nonexistent")
        finally:
            ls.get_workspace_path = original_get_path
    
    def test_load_sites_geocoded_not_exists(self, tmp_path):
        """Test that loading when geocoded.csv doesn't exist raises FileNotFoundError."""
        workspace_path = tmp_path / "test_workspace"
        workspace_path.mkdir()
        cache_path = workspace_path / "cache"
        cache_path.mkdir()
        
        import planning_engine.load_sites as ls
        original_get_path = ls.get_workspace_path
        ls.get_workspace_path = lambda name: workspace_path
        
        try:
            with pytest.raises(FileNotFoundError, match="geocoded.csv not found"):
                load_sites_from_workspace("test_workspace", use_clustered=False)
        finally:
            ls.get_workspace_path = original_get_path
    
    def test_load_sites_clustered_not_exists(self, tmp_path):
        """Test that loading when clustered.csv doesn't exist raises FileNotFoundError."""
        workspace_path = tmp_path / "test_workspace"
        workspace_path.mkdir()
        cache_path = workspace_path / "cache"
        cache_path.mkdir()
        
        import planning_engine.load_sites as ls
        original_get_path = ls.get_workspace_path
        ls.get_workspace_path = lambda name: workspace_path
        
        try:
            with pytest.raises(FileNotFoundError, match="clustered.csv not found"):
                load_sites_from_workspace("test_workspace", use_clustered=True)
        finally:
            ls.get_workspace_path = original_get_path
    
    def test_load_sites_from_geocoded(self, tmp_path, capsys):
        """Test loading sites from geocoded.csv."""
        workspace_path = tmp_path / "test_workspace"
        cache_path = workspace_path / "cache"
        cache_path.mkdir(parents=True)
        
        # Create geocoded.csv
        df = pd.DataFrame({
            'site_id': ['S1', 'S2', 'S3'],
            'street1': ['123 Main St', '456 Oak Ave', '789 Pine Rd'],
            'lat': [38.0, 38.1, 38.2],
            'lon': [-90.0, -90.1, -90.2],
            'service_minutes': [60, 90, 45]
        })
        df.to_csv(cache_path / "geocoded.csv", index=False)
        
        import planning_engine.load_sites as ls
        original_get_path = ls.get_workspace_path
        ls.get_workspace_path = lambda name: workspace_path
        
        try:
            sites = load_sites_from_workspace("test_workspace", use_clustered=False)
            
            assert len(sites) == 3
            assert sites[0].id == "S1"
            assert sites[0].name == "123 Main St"
            assert sites[0].lat == 38.0
            assert sites[0].lon == -90.0
            assert sites[0].service_minutes == 60
            
            assert sites[1].service_minutes == 90
            assert sites[2].service_minutes == 45
            
            # Check output message
            captured = capsys.readouterr()
            assert "Loaded 3 sites" in captured.out
        finally:
            ls.get_workspace_path = original_get_path
    
    def test_load_sites_from_clustered(self, tmp_path, capsys):
        """Test loading sites from clustered.csv."""
        workspace_path = tmp_path / "test_workspace"
        cache_path = workspace_path / "cache"
        cache_path.mkdir(parents=True)
        
        # Create clustered.csv
        df = pd.DataFrame({
            'site_id': ['S1', 'S2', 'S3', 'S4'],
            'street1': ['123 Main', '456 Oak', '789 Pine', '321 Elm'],
            'lat': [38.0, 38.1, 39.0, 39.1],
            'lon': [-90.0, -90.1, -91.0, -91.1],
            'cluster_id': [0, 0, 1, 1]
        })
        df.to_csv(cache_path / "clustered.csv", index=False)
        
        import planning_engine.load_sites as ls
        original_get_path = ls.get_workspace_path
        ls.get_workspace_path = lambda name: workspace_path
        
        try:
            sites = load_sites_from_workspace("test_workspace", use_clustered=True)
            
            assert len(sites) == 4
            assert sites[0].id == "S1"
            assert sites[0].name == "123 Main"
        finally:
            ls.get_workspace_path = original_get_path
    
    def test_load_sites_filter_by_cluster(self, tmp_path, capsys):
        """Test loading sites filtered by cluster_id."""
        workspace_path = tmp_path / "test_workspace"
        cache_path = workspace_path / "cache"
        cache_path.mkdir(parents=True)
        
        # Create clustered.csv
        df = pd.DataFrame({
            'site_id': ['S1', 'S2', 'S3', 'S4'],
            'street1': ['123 Main', '456 Oak', '789 Pine', '321 Elm'],
            'lat': [38.0, 38.1, 39.0, 39.1],
            'lon': [-90.0, -90.1, -91.0, -91.1],
            'cluster_id': [0, 0, 1, 1]
        })
        df.to_csv(cache_path / "clustered.csv", index=False)
        
        import planning_engine.load_sites as ls
        original_get_path = ls.get_workspace_path
        ls.get_workspace_path = lambda name: workspace_path
        
        try:
            sites = load_sites_from_workspace("test_workspace", use_clustered=True, cluster_id=0)
            
            # Should only load sites from cluster 0
            assert len(sites) == 2
            assert sites[0].id == "S1"
            assert sites[1].id == "S2"
            
            captured = capsys.readouterr()
            assert "Filtering to cluster 0: 2 sites" in captured.out
        finally:
            ls.get_workspace_path = original_get_path
    
    def test_load_sites_missing_required_columns(self, tmp_path):
        """Test that missing required columns raises ValueError."""
        workspace_path = tmp_path / "test_workspace"
        cache_path = workspace_path / "cache"
        cache_path.mkdir(parents=True)
        
        # Create geocoded.csv without lat column
        df = pd.DataFrame({
            'site_id': ['S1', 'S2'],
            'lon': [-90.0, -90.1]
        })
        df.to_csv(cache_path / "geocoded.csv", index=False)
        
        import planning_engine.load_sites as ls
        original_get_path = ls.get_workspace_path
        ls.get_workspace_path = lambda name: workspace_path
        
        try:
            with pytest.raises(ValueError, match="missing required columns"):
                load_sites_from_workspace("test_workspace", use_clustered=False)
        finally:
            ls.get_workspace_path = original_get_path
    
    def test_load_sites_skip_missing_coordinates(self, tmp_path, capsys):
        """Test that sites with missing coordinates are skipped."""
        workspace_path = tmp_path / "test_workspace"
        cache_path = workspace_path / "cache"
        cache_path.mkdir(parents=True)
        
        # Create geocoded.csv with some missing coordinates
        df = pd.DataFrame({
            'site_id': ['S1', 'S2', 'S3'],
            'lat': [38.0, None, 38.2],
            'lon': [-90.0, -90.1, None]
        })
        df.to_csv(cache_path / "geocoded.csv", index=False)
        
        import planning_engine.load_sites as ls
        original_get_path = ls.get_workspace_path
        ls.get_workspace_path = lambda name: workspace_path
        
        try:
            sites = load_sites_from_workspace("test_workspace", use_clustered=False)
            
            # Should only load S1 (S2 and S3 have missing coords)
            assert len(sites) == 1
            assert sites[0].id == "S1"
            
            captured = capsys.readouterr()
            assert "Skipping site S2" in captured.out
            assert "Skipping site S3" in captured.out
        finally:
            ls.get_workspace_path = original_get_path
    
    def test_load_sites_default_service_minutes(self, tmp_path):
        """Test that default service_minutes is 60 when not specified."""
        workspace_path = tmp_path / "test_workspace"
        cache_path = workspace_path / "cache"
        cache_path.mkdir(parents=True)
        
        # Create geocoded.csv without service_minutes column
        df = pd.DataFrame({
            'site_id': ['S1'],
            'lat': [38.0],
            'lon': [-90.0]
        })
        df.to_csv(cache_path / "geocoded.csv", index=False)
        
        import planning_engine.load_sites as ls
        original_get_path = ls.get_workspace_path
        ls.get_workspace_path = lambda name: workspace_path
        
        try:
            sites = load_sites_from_workspace("test_workspace", use_clustered=False)
            
            assert len(sites) == 1
            assert sites[0].service_minutes == 60  # Default value
        finally:
            ls.get_workspace_path = original_get_path
    
    def test_load_sites_use_site_id_as_name_fallback(self, tmp_path):
        """Test that site_id is used as name when street1 is missing."""
        workspace_path = tmp_path / "test_workspace"
        cache_path = workspace_path / "cache"
        cache_path.mkdir(parents=True)
        
        # Create geocoded.csv without street1 column
        df = pd.DataFrame({
            'site_id': ['S1', 'S2'],
            'lat': [38.0, 38.1],
            'lon': [-90.0, -90.1]
        })
        df.to_csv(cache_path / "geocoded.csv", index=False)
        
        import planning_engine.load_sites as ls
        original_get_path = ls.get_workspace_path
        ls.get_workspace_path = lambda name: workspace_path
        
        try:
            sites = load_sites_from_workspace("test_workspace", use_clustered=False)
            
            assert len(sites) == 2
            assert sites[0].name == "S1"  # Falls back to site_id
            assert sites[1].name == "S2"
        finally:
            ls.get_workspace_path = original_get_path
