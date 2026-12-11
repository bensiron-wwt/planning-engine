"""Unit tests for cluster validation utilities."""

import pytest
from pathlib import Path
import pandas as pd
import tempfile
import shutil
from planning_engine.cluster_validation import (
    get_cluster_info,
    validate_cluster_crew_allocation,
    get_cluster_recommendation_message
)


class TestGetClusterInfo:
    """Tests for get_cluster_info function."""
    
    def test_cluster_info_no_file(self, tmp_path):
        """Test cluster info when clustered.csv doesn't exist."""
        # Create a temporary workspace structure
        workspace_path = tmp_path / "test_workspace"
        workspace_path.mkdir()
        cache_path = workspace_path / "cache" / "LA"
        cache_path.mkdir(parents=True)
        
        # Mock get_workspace_path to return our temp path
        import planning_engine.cluster_validation as cv
        original_get_path = cv.get_workspace_path
        cv.get_workspace_path = lambda name: workspace_path
        
        try:
            info = get_cluster_info("test_workspace", "LA")
            
            assert info is not None
            assert info["clustered_file_exists"] is False
            assert info["cluster_count"] == 0
            assert info["total_sites"] == 0
            assert info["cluster_sizes"] == {}
            assert info["recommended_min_crews"] == 0
        finally:
            cv.get_workspace_path = original_get_path
    
    def test_cluster_info_with_clusters(self, tmp_path):
        """Test cluster info with valid clustered.csv."""
        # Create workspace structure
        workspace_path = tmp_path / "test_workspace"
        cache_path = workspace_path / "cache" / "LA"
        cache_path.mkdir(parents=True)
        
        # Create clustered.csv
        df = pd.DataFrame({
            'site_id': ['S1', 'S2', 'S3', 'S4', 'S5'],
            'cluster_id': [0, 0, 0, 1, 1],
            'lat': [38.0, 38.1, 38.2, 39.0, 39.1],
            'lon': [-90.0, -90.1, -90.2, -91.0, -91.1]
        })
        df.to_csv(cache_path / "clustered.csv", index=False)
        
        # Mock get_workspace_path
        import planning_engine.cluster_validation as cv
        original_get_path = cv.get_workspace_path
        cv.get_workspace_path = lambda name: workspace_path
        
        try:
            info = get_cluster_info("test_workspace", "LA")
            
            assert info is not None
            assert info["clustered_file_exists"] is True
            assert info["cluster_count"] == 2
            assert info["total_sites"] == 5
            assert info["cluster_sizes"] == {0: 3, 1: 2}
            assert info["recommended_min_crews"] == 2
        finally:
            cv.get_workspace_path = original_get_path


class TestValidateClusterCrewAllocation:
    """Tests for validate_cluster_crew_allocation function."""
    
    def test_validation_no_clustered_file(self, tmp_path):
        """Test validation when clustered.csv doesn't exist."""
        workspace_path = tmp_path / "test_workspace"
        workspace_path.mkdir()
        cache_path = workspace_path / "cache" / "LA"
        cache_path.mkdir(parents=True)
        
        import planning_engine.cluster_validation as cv
        original_get_path = cv.get_workspace_path
        cv.get_workspace_path = lambda name: workspace_path
        
        try:
            result = validate_cluster_crew_allocation("test_workspace", "LA", 3)
            
            assert result["is_valid"] is False
            assert result["cluster_count"] == 0
            assert result["requested_crews"] == 3
            assert "Clustered data not found" in result["warning_message"]
        finally:
            cv.get_workspace_path = original_get_path
    
    def test_validation_sufficient_crews(self, tmp_path):
        """Test validation with sufficient crews."""
        workspace_path = tmp_path / "test_workspace"
        cache_path = workspace_path / "cache" / "LA"
        cache_path.mkdir(parents=True)
        
        # Create clustered.csv with 2 clusters
        df = pd.DataFrame({
            'site_id': ['S1', 'S2', 'S3', 'S4'],
            'cluster_id': [0, 0, 1, 1],
            'lat': [38.0, 38.1, 39.0, 39.1],
            'lon': [-90.0, -90.1, -91.0, -91.1]
        })
        df.to_csv(cache_path / "clustered.csv", index=False)
        
        import planning_engine.cluster_validation as cv
        original_get_path = cv.get_workspace_path
        cv.get_workspace_path = lambda name: workspace_path
        
        try:
            result = validate_cluster_crew_allocation("test_workspace", "LA", 3)
            
            assert result["is_valid"] is True
            assert result["cluster_count"] == 2
            assert result["requested_crews"] == 3
            assert result["recommended_crews"] == 2
            assert result["warning_message"] is None
            assert result["unassigned_sites_estimate"] == 0
            assert result["clusters_skipped"] == 0
        finally:
            cv.get_workspace_path = original_get_path
    
    def test_validation_insufficient_crews(self, tmp_path):
        """Test validation with insufficient crews."""
        workspace_path = tmp_path / "test_workspace"
        cache_path = workspace_path / "cache" / "LA"
        cache_path.mkdir(parents=True)
        
        # Create clustered.csv with 3 clusters
        df = pd.DataFrame({
            'site_id': ['S1', 'S2', 'S3', 'S4', 'S5', 'S6'],
            'cluster_id': [0, 0, 1, 1, 2, 2],
            'lat': [38.0, 38.1, 39.0, 39.1, 40.0, 40.1],
            'lon': [-90.0, -90.1, -91.0, -91.1, -92.0, -92.1]
        })
        df.to_csv(cache_path / "clustered.csv", index=False)
        
        import planning_engine.cluster_validation as cv
        original_get_path = cv.get_workspace_path
        cv.get_workspace_path = lambda name: workspace_path
        
        try:
            result = validate_cluster_crew_allocation("test_workspace", "LA", 2)
            
            assert result["is_valid"] is False
            assert result["cluster_count"] == 3
            assert result["requested_crews"] == 2
            assert result["recommended_crews"] == 3
            assert result["clusters_skipped"] == 1
            assert result["unassigned_sites_estimate"] == 2  # Smallest cluster
            assert "Warning" in result["warning_message"]
            assert "insufficient" in result["warning_message"]
        finally:
            cv.get_workspace_path = original_get_path


class TestGetClusterRecommendationMessage:
    """Tests for get_cluster_recommendation_message function."""
    
    def test_recommendation_no_file(self, tmp_path):
        """Test recommendation message when clustered.csv doesn't exist."""
        workspace_path = tmp_path / "test_workspace"
        workspace_path.mkdir()
        cache_path = workspace_path / "cache" / "LA"
        cache_path.mkdir(parents=True)
        
        import planning_engine.cluster_validation as cv
        original_get_path = cv.get_workspace_path
        cv.get_workspace_path = lambda name: workspace_path
        
        try:
            message = get_cluster_recommendation_message("test_workspace", "LA")
            
            assert "⚠️" in message
            assert "Clustered data not found" in message
        finally:
            cv.get_workspace_path = original_get_path
    
    def test_recommendation_with_clusters(self, tmp_path):
        """Test recommendation message with valid clusters."""
        workspace_path = tmp_path / "test_workspace"
        cache_path = workspace_path / "cache" / "LA"
        cache_path.mkdir(parents=True)
        
        # Create clustered.csv
        df = pd.DataFrame({
            'site_id': ['S1', 'S2', 'S3', 'S4', 'S5'],
            'cluster_id': [0, 0, 0, 1, 1],
            'lat': [38.0, 38.1, 38.2, 39.0, 39.1],
            'lon': [-90.0, -90.1, -90.2, -91.0, -91.1]
        })
        df.to_csv(cache_path / "clustered.csv", index=False)
        
        import planning_engine.cluster_validation as cv
        original_get_path = cv.get_workspace_path
        cv.get_workspace_path = lambda name: workspace_path
        
        try:
            message = get_cluster_recommendation_message("test_workspace", "LA")
            
            assert "ℹ️" in message
            assert "2 geographic clusters" in message
            assert "5 total sites" in message
            assert "Cluster 0" in message
            assert "Cluster 1" in message
            assert "Planning Strategy" in message
        finally:
            cv.get_workspace_path = original_get_path
