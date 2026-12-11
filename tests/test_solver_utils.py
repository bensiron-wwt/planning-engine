"""Unit tests for solver utilities."""

import pytest
from planning_engine.solver.solver_utils import (
    calculate_distance_matrix,
    prepare_sites_with_indices
)
from planning_engine.models import Site


class TestCalculateDistanceMatrix:
    """Tests for calculate_distance_matrix function."""
    
    def test_distance_matrix_single_site(self):
        """Test distance matrix with a single site."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.6270, lon=-90.1994)
        ]
        matrix = calculate_distance_matrix(sites)
        
        assert len(matrix) == 1
        assert len(matrix[0]) == 1
        assert matrix[0][0] == 0  # Distance to self is 0
    
    def test_distance_matrix_two_sites(self):
        """Test distance matrix with two sites."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.6270, lon=-90.1994),
            Site(id="S2", name="Site 2", lat=38.6400, lon=-90.2500)
        ]
        matrix = calculate_distance_matrix(sites)
        
        assert len(matrix) == 2
        assert len(matrix[0]) == 2
        assert len(matrix[1]) == 2
        
        # Distance to self is 0
        assert matrix[0][0] == 0
        assert matrix[1][1] == 0
        
        # Distance should be symmetric
        assert matrix[0][1] == matrix[1][0]
        
        # Distance should be positive
        assert matrix[0][1] > 0
    
    def test_distance_matrix_multiple_sites(self):
        """Test distance matrix with multiple sites."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.0, lon=-90.0),
            Site(id="S2", name="Site 2", lat=39.0, lon=-91.0),
            Site(id="S3", name="Site 3", lat=40.0, lon=-92.0)
        ]
        matrix = calculate_distance_matrix(sites)
        
        assert len(matrix) == 3
        for row in matrix:
            assert len(row) == 3
        
        # Diagonal should be zero
        for i in range(3):
            assert matrix[i][i] == 0
        
        # Matrix should be symmetric
        for i in range(3):
            for j in range(3):
                assert matrix[i][j] == matrix[j][i]
    
    def test_distance_matrix_with_custom_speed(self):
        """Test distance matrix with custom average speed."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.0, lon=-90.0),
            Site(id="S2", name="Site 2", lat=39.0, lon=-91.0)
        ]
        
        # Calculate with different speeds
        matrix_60 = calculate_distance_matrix(sites, avg_speed_kmh=60.0)
        matrix_30 = calculate_distance_matrix(sites, avg_speed_kmh=30.0)
        
        # Slower speed should result in longer travel times
        assert matrix_30[0][1] > matrix_60[0][1]
        assert matrix_30[0][1] == pytest.approx(matrix_60[0][1] * 2, rel=0.01)
    
    def test_distance_matrix_returns_integers(self):
        """Test that distance matrix returns integer minutes."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.0, lon=-90.0),
            Site(id="S2", name="Site 2", lat=39.0, lon=-91.0)
        ]
        matrix = calculate_distance_matrix(sites)
        
        # All values should be integers
        for row in matrix:
            for value in row:
                assert isinstance(value, int)


class TestPrepareSitesWithIndices:
    """Tests for prepare_sites_with_indices function."""
    
    def test_prepare_sites_empty_list(self):
        """Test preparing an empty site list."""
        sites = []
        depot = Site(id="DEPOT", name="Depot", lat=38.0, lon=-90.0, service_minutes=0)
        
        result = prepare_sites_with_indices(sites, depot)
        
        assert len(result) == 1
        assert result[0].id == "DEPOT"
        assert result[0].index == 0
    
    def test_prepare_sites_single_site(self):
        """Test preparing a single site."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.1, lon=-90.1)
        ]
        depot = Site(id="DEPOT", name="Depot", lat=38.0, lon=-90.0, service_minutes=0)
        
        result = prepare_sites_with_indices(sites, depot)
        
        assert len(result) == 2
        assert result[0].id == "DEPOT"
        assert result[0].index == 0
        assert result[1].id == "S1"
        assert result[1].index == 1
    
    def test_prepare_sites_multiple_sites(self):
        """Test preparing multiple sites."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.1, lon=-90.1),
            Site(id="S2", name="Site 2", lat=38.2, lon=-90.2),
            Site(id="S3", name="Site 3", lat=38.3, lon=-90.3)
        ]
        depot = Site(id="DEPOT", name="Depot", lat=38.0, lon=-90.0, service_minutes=0)
        
        result = prepare_sites_with_indices(sites, depot)
        
        assert len(result) == 4
        
        # Check depot is first
        assert result[0].id == "DEPOT"
        assert result[0].index == 0
        
        # Check sites are in order with correct indices
        for i, site in enumerate(sites, start=1):
            assert result[i].id == site.id
            assert result[i].index == i
    
    def test_prepare_sites_preserves_site_properties(self):
        """Test that site properties are preserved."""
        sites = [
            Site(
                id="S1",
                name="Site 1",
                lat=38.1,
                lon=-90.1,
                service_minutes=90,
                address="123 Main St"
            )
        ]
        depot = Site(id="DEPOT", name="Depot", lat=38.0, lon=-90.0, service_minutes=0)
        
        result = prepare_sites_with_indices(sites, depot)
        
        # Check that site properties are preserved
        site = result[1]
        assert site.id == "S1"
        assert site.name == "Site 1"
        assert site.lat == 38.1
        assert site.lon == -90.1
        assert site.service_minutes == 90
        assert site.address == "123 Main St"
        assert site.index == 1
    
    def test_prepare_sites_depot_always_first(self):
        """Test that depot is always at index 0."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.1, lon=-90.1, index=99),
            Site(id="S2", name="Site 2", lat=38.2, lon=-90.2, index=88)
        ]
        depot = Site(id="DEPOT", name="Depot", lat=38.0, lon=-90.0, service_minutes=0, index=77)
        
        result = prepare_sites_with_indices(sites, depot)
        
        # Depot should be first with index 0, regardless of original index
        assert result[0].id == "DEPOT"
        assert result[0].index == 0
        
        # Sites should follow with sequential indices
        assert result[1].index == 1
        assert result[2].index == 2
