"""Unit tests for virtual depot creation."""

import pytest
from planning_engine.core.depot import create_virtual_depot
from planning_engine.models import Site


class TestCreateVirtualDepot:
    """Tests for create_virtual_depot function."""
    
    def test_depot_from_single_site(self):
        """Test depot creation from a single site."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.6270, lon=-90.1994)
        ]
        depot = create_virtual_depot(sites)
        
        assert depot.id == "DEPOT"
        assert depot.name == "Virtual Depot (Centroid)"
        assert depot.lat == 38.6270
        assert depot.lon == -90.1994
        assert depot.service_minutes == 0
        assert depot.index == 0
    
    def test_depot_from_multiple_sites(self):
        """Test depot creation from multiple sites (centroid calculation)."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.0, lon=-90.0),
            Site(id="S2", name="Site 2", lat=39.0, lon=-91.0),
            Site(id="S3", name="Site 3", lat=40.0, lon=-92.0)
        ]
        depot = create_virtual_depot(sites)
        
        # Centroid should be average of coordinates
        expected_lat = (38.0 + 39.0 + 40.0) / 3
        expected_lon = (-90.0 + -91.0 + -92.0) / 3
        
        assert depot.id == "DEPOT"
        assert depot.lat == pytest.approx(expected_lat)
        assert depot.lon == pytest.approx(expected_lon)
        assert depot.service_minutes == 0
    
    def test_depot_from_empty_list(self):
        """Test depot creation from empty site list (edge case)."""
        sites = []
        depot = create_virtual_depot(sites)
        
        # Should default to 0,0
        assert depot.id == "DEPOT"
        assert depot.lat == 0.0
        assert depot.lon == 0.0
        assert depot.service_minutes == 0
        assert depot.index == 0
    
    def test_depot_with_varied_coordinates(self):
        """Test depot with sites at different coordinates."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.6270, lon=-90.1994),
            Site(id="S2", name="Site 2", lat=38.6400, lon=-90.2500),
            Site(id="S3", name="Site 3", lat=38.6100, lon=-90.1800)
        ]
        depot = create_virtual_depot(sites)
        
        expected_lat = (38.6270 + 38.6400 + 38.6100) / 3
        expected_lon = (-90.1994 + -90.2500 + -90.1800) / 3
        
        assert depot.lat == pytest.approx(expected_lat, rel=1e-6)
        assert depot.lon == pytest.approx(expected_lon, rel=1e-6)
    
    def test_depot_service_minutes_always_zero(self):
        """Test that depot always has zero service minutes."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.0, lon=-90.0, service_minutes=60),
            Site(id="S2", name="Site 2", lat=39.0, lon=-91.0, service_minutes=90)
        ]
        depot = create_virtual_depot(sites)
        
        assert depot.service_minutes == 0
    
    def test_depot_index_always_zero(self):
        """Test that depot index is always 0."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.0, lon=-90.0, index=5),
            Site(id="S2", name="Site 2", lat=39.0, lon=-91.0, index=10)
        ]
        depot = create_virtual_depot(sites)
        
        assert depot.index == 0
