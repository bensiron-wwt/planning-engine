"""Unit tests for clustering functionality."""

import pytest
import numpy as np
import pandas as pd
from planning_engine.data_prep.cluster import (
    haversine_distance,
    calculate_cluster_diameter,
    evaluate_clustering_quality,
    determine_optimal_k,
    split_oversized_clusters,
    cluster_sites
)


class TestHaversineDistance:
    """Tests for haversine_distance function."""
    
    def test_distance_same_point(self):
        """Test distance between same point is zero."""
        distance = haversine_distance(38.6270, -90.1994, 38.6270, -90.1994)
        assert distance == pytest.approx(0.0, abs=0.01)
    
    def test_distance_known_points(self):
        """Test distance between known points."""
        # St Louis to Chicago (approximately 300 miles)
        stl_lat, stl_lon = 38.6270, -90.1994
        chi_lat, chi_lon = 41.8781, -87.6298
        
        distance = haversine_distance(stl_lat, stl_lon, chi_lat, chi_lon)
        
        # Should be approximately 300 miles
        assert 250 < distance < 350
    
    def test_distance_symmetry(self):
        """Test that distance is symmetric."""
        lat1, lon1 = 38.0, -90.0
        lat2, lon2 = 39.0, -91.0
        
        dist1 = haversine_distance(lat1, lon1, lat2, lon2)
        dist2 = haversine_distance(lat2, lon2, lat1, lon1)
        
        assert dist1 == pytest.approx(dist2)
    
    def test_distance_positive(self):
        """Test that distance is always positive."""
        lat1, lon1 = 38.0, -90.0
        lat2, lon2 = 39.0, -91.0
        
        distance = haversine_distance(lat1, lon1, lat2, lon2)
        
        assert distance > 0


class TestCalculateClusterDiameter:
    """Tests for calculate_cluster_diameter function."""
    
    def test_diameter_single_point(self):
        """Test diameter of single point is zero."""
        coords = np.array([[38.0, -90.0]])
        diameter = calculate_cluster_diameter(coords)
        assert diameter == 0.0
    
    def test_diameter_empty_array(self):
        """Test diameter of empty array is zero."""
        coords = np.array([]).reshape(0, 2)
        diameter = calculate_cluster_diameter(coords)
        assert diameter == 0.0
    
    def test_diameter_two_points(self):
        """Test diameter of two points."""
        coords = np.array([
            [38.0, -90.0],
            [39.0, -91.0]
        ])
        diameter = calculate_cluster_diameter(coords)
        
        # Should be the distance between the two points
        expected = haversine_distance(38.0, -90.0, 39.0, -91.0)
        assert diameter == pytest.approx(expected)
    
    def test_diameter_multiple_points(self):
        """Test diameter of multiple points."""
        coords = np.array([
            [38.0, -90.0],
            [38.5, -90.5],
            [39.0, -91.0]
        ])
        diameter = calculate_cluster_diameter(coords)
        
        # Diameter should be the maximum distance between any two points
        # In this case, between first and last point
        expected = haversine_distance(38.0, -90.0, 39.0, -91.0)
        assert diameter == pytest.approx(expected, rel=0.01)


class TestEvaluateClusteringQuality:
    """Tests for evaluate_clustering_quality function."""
    
    def test_quality_single_cluster(self):
        """Test quality evaluation with single cluster."""
        coords = np.array([
            [38.0, -90.0],
            [38.1, -90.1],
            [38.2, -90.2]
        ])
        labels = np.array([0, 0, 0])
        
        score, max_diameter, oversized = evaluate_clustering_quality(
            coords, labels, max_diameter_miles=100
        )
        
        # Single cluster should have silhouette score of 0
        assert score == pytest.approx(0.0, abs=0.1)
        assert max_diameter >= 0
        assert oversized == 0
    
    def test_quality_multiple_clusters(self):
        """Test quality evaluation with multiple clusters."""
        coords = np.array([
            [38.0, -90.0],
            [38.1, -90.1],
            [40.0, -92.0],
            [40.1, -92.1]
        ])
        labels = np.array([0, 0, 1, 1])
        
        score, max_diameter, oversized = evaluate_clustering_quality(
            coords, labels, max_diameter_miles=100
        )
        
        # Should have positive silhouette score for well-separated clusters
        assert score > 0
        assert oversized == 0
    
    def test_quality_oversized_cluster(self):
        """Test quality evaluation with oversized cluster."""
        # Create a cluster with diameter > 100 miles
        coords = np.array([
            [38.0, -90.0],
            [40.0, -92.0]  # ~200 miles apart
        ])
        labels = np.array([0, 0])
        
        score, max_diameter, oversized = evaluate_clustering_quality(
            coords, labels, max_diameter_miles=100
        )
        
        assert max_diameter > 100
        assert oversized == 1


class TestDetermineOptimalK:
    """Tests for determine_optimal_k function."""
    
    def test_optimal_k_small_dataset(self):
        """Test optimal k with small dataset."""
        coords = np.array([
            [38.0, -90.0],
            [38.1, -90.1],
            [38.2, -90.2]
        ])
        
        k = determine_optimal_k(coords, max_k=10)
        
        # With only 3 points, k should be 1 (not enough for meaningful clusters)
        assert k == 1
    
    def test_optimal_k_larger_dataset(self):
        """Test optimal k with larger dataset."""
        # Create two well-separated clusters
        cluster1 = np.random.randn(20, 2) * 0.1 + [38.0, -90.0]
        cluster2 = np.random.randn(20, 2) * 0.1 + [40.0, -92.0]
        coords = np.vstack([cluster1, cluster2])
        
        k = determine_optimal_k(coords, max_k=10)
        
        # Should detect 2 clusters
        assert k >= 2
    
    def test_optimal_k_respects_max_k(self):
        """Test that optimal k respects max_k parameter."""
        coords = np.random.randn(100, 2)
        
        k = determine_optimal_k(coords, max_k=5)
        
        assert k <= 5


class TestSplitOversizedClusters:
    """Tests for split_oversized_clusters function."""
    
    def test_split_no_oversized_clusters(self):
        """Test splitting when no clusters are oversized."""
        df = pd.DataFrame({
            'site_id': ['S1', 'S2', 'S3', 'S4'],
            'lat': [38.0, 38.1, 39.0, 39.1],
            'lon': [-90.0, -90.1, -91.0, -91.1],
            'cluster_id': [0, 0, 1, 1]
        })
        
        result = split_oversized_clusters(df, max_diameter_miles=1000)
        
        # Should have same number of clusters
        assert len(result['cluster_id'].unique()) == 2
    
    def test_split_oversized_cluster(self):
        """Test splitting an oversized cluster."""
        # Create a cluster with points far apart
        df = pd.DataFrame({
            'site_id': ['S1', 'S2', 'S3', 'S4'],
            'lat': [38.0, 38.1, 42.0, 42.1],  # S3, S4 are far from S1, S2
            'lon': [-90.0, -90.1, -90.0, -90.1],
            'cluster_id': [0, 0, 0, 0]  # All in same cluster
        })
        
        result = split_oversized_clusters(df, max_diameter_miles=100)
        
        # Should split into more clusters
        assert len(result['cluster_id'].unique()) > 1


class TestClusterSites:
    """Tests for cluster_sites function."""
    
    def test_cluster_sites_basic(self):
        """Test basic clustering functionality."""
        df = pd.DataFrame({
            'site_id': ['S1', 'S2', 'S3', 'S4', 'S5', 'S6'],
            'lat': [38.0, 38.1, 38.2, 40.0, 40.1, 40.2],
            'lon': [-90.0, -90.1, -90.2, -92.0, -92.1, -92.2]
        })
        
        result = cluster_sites(df, max_diameter_miles=100)
        
        # Should have cluster_id column
        assert 'cluster_id' in result.columns
        
        # All sites should be assigned to a cluster
        assert (result['cluster_id'] >= 0).all()
        
        # Should have at least 1 cluster
        assert len(result['cluster_id'].unique()) >= 1
    
    def test_cluster_sites_missing_coordinates(self):
        """Test clustering with missing coordinates."""
        df = pd.DataFrame({
            'site_id': ['S1', 'S2', 'S3'],
            'lat': [38.0, None, 38.2],
            'lon': [-90.0, -90.1, None]
        })
        
        result = cluster_sites(df, max_diameter_miles=100)
        
        # Sites with missing coords should have cluster_id = -1
        assert result.loc[result['site_id'] == 'S2', 'cluster_id'].values[0] == -1
        assert result.loc[result['site_id'] == 'S3', 'cluster_id'].values[0] == -1
        
        # Valid site should have cluster_id >= 0
        assert result.loc[result['site_id'] == 'S1', 'cluster_id'].values[0] >= 0
    
    def test_cluster_sites_missing_columns_raises_error(self):
        """Test that missing lat/lon columns raises ValueError."""
        df = pd.DataFrame({
            'site_id': ['S1', 'S2'],
            'lat': [38.0, 38.1]
            # Missing 'lon' column
        })
        
        with pytest.raises(ValueError, match="must contain 'lat' and 'lon' columns"):
            cluster_sites(df)
    
    def test_cluster_sites_no_valid_coordinates_raises_error(self):
        """Test that no valid coordinates raises ValueError."""
        df = pd.DataFrame({
            'site_id': ['S1', 'S2'],
            'lat': [None, None],
            'lon': [None, None]
        })
        
        with pytest.raises(ValueError, match="No valid coordinates found"):
            cluster_sites(df)
    
    def test_cluster_sites_sequential_ids(self):
        """Test that cluster IDs are sequential starting from 0."""
        df = pd.DataFrame({
            'site_id': [f'S{i}' for i in range(20)],
            'lat': [38.0 + i * 0.1 for i in range(20)],
            'lon': [-90.0 - i * 0.1 for i in range(20)]
        })
        
        result = cluster_sites(df, max_diameter_miles=50)
        
        cluster_ids = sorted(result[result['cluster_id'] >= 0]['cluster_id'].unique())
        
        # Should be sequential: 0, 1, 2, ...
        assert cluster_ids == list(range(len(cluster_ids)))
