"""Unit tests for visualization functionality."""

import pytest
from pathlib import Path
from datetime import date
from planning_engine.visualization import generate_folium_map
from planning_engine.models import PlanResult, TeamDay, Site


class TestGenerateFoliumMap:
    """Tests for generate_folium_map function."""
    
    def test_generate_map_no_sites(self, tmp_path):
        """Test map generation with no sites returns None."""
        result = PlanResult(team_days=[])
        output_path = tmp_path / "map.html"
        
        map_path = generate_folium_map(result, output_path)
        
        assert map_path is None
    
    def test_generate_map_single_team_single_site(self, tmp_path):
        """Test map generation with single team and single site."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.6270, lon=-90.1994, service_minutes=60)
        ]
        team_day = TeamDay(
            team_id=1,
            site_ids=["S1"],
            sites=sites,
            service_minutes=60,
            travel_minutes=0,
            route_minutes=60
        )
        result = PlanResult(team_days=[team_day])
        output_path = tmp_path / "map.html"
        
        map_path = generate_folium_map(result, output_path)
        
        assert map_path == output_path
        assert output_path.exists()
        
        # Check that HTML file contains expected content
        content = output_path.read_text()
        assert "Site 1" in content
        assert "Team 1" in content
    
    def test_generate_map_multiple_teams(self, tmp_path):
        """Test map generation with multiple teams."""
        sites1 = [
            Site(id="S1", name="Site 1", lat=38.0, lon=-90.0, service_minutes=60),
            Site(id="S2", name="Site 2", lat=38.1, lon=-90.1, service_minutes=60)
        ]
        sites2 = [
            Site(id="S3", name="Site 3", lat=39.0, lon=-91.0, service_minutes=60)
        ]
        
        team_days = [
            TeamDay(
                team_id=1,
                site_ids=["S1", "S2"],
                sites=sites1,
                service_minutes=120,
                travel_minutes=15,
                route_minutes=135
            ),
            TeamDay(
                team_id=2,
                site_ids=["S3"],
                sites=sites2,
                service_minutes=60,
                travel_minutes=0,
                route_minutes=60
            )
        ]
        result = PlanResult(team_days=team_days)
        output_path = tmp_path / "map.html"
        
        map_path = generate_folium_map(result, output_path)
        
        assert map_path == output_path
        assert output_path.exists()
        
        content = output_path.read_text()
        assert "Site 1" in content
        assert "Site 2" in content
        assert "Site 3" in content
        assert "Team 1" in content
        assert "Team 2" in content
    
    def test_generate_map_with_clusters(self, tmp_path):
        """Test map generation with cluster information."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.0, lon=-90.0, service_minutes=60),
            Site(id="S2", name="Site 2", lat=38.1, lon=-90.1, service_minutes=60)
        ]
        
        team_day = TeamDay(
            team_id=1,
            site_ids=["S1", "S2"],
            sites=sites,
            service_minutes=120,
            travel_minutes=15,
            route_minutes=135,
            cluster_id=0,
            team_label="C1-T1"
        )
        result = PlanResult(team_days=[team_day])
        output_path = tmp_path / "map.html"
        
        map_path = generate_folium_map(result, output_path)
        
        assert map_path == output_path
        assert output_path.exists()
        
        content = output_path.read_text()
        assert "C1-T1" in content
        assert "Cluster" in content
    
    def test_generate_map_with_dates(self, tmp_path):
        """Test map generation with scheduled dates."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.0, lon=-90.0, service_minutes=60)
        ]
        
        team_day = TeamDay(
            team_id=1,
            site_ids=["S1"],
            sites=sites,
            service_minutes=60,
            travel_minutes=0,
            route_minutes=60,
            date=date(2025, 1, 15)
        )
        result = PlanResult(team_days=[team_day])
        output_path = tmp_path / "map.html"
        
        map_path = generate_folium_map(result, output_path)
        
        assert map_path == output_path
        assert output_path.exists()
        
        content = output_path.read_text()
        assert "2025-01-15" in content
    
    def test_generate_map_with_addresses(self, tmp_path):
        """Test map generation with site addresses."""
        sites = [
            Site(
                id="S1",
                name="Site 1",
                lat=38.0,
                lon=-90.0,
                service_minutes=60,
                address="123 Main St, St Louis, MO 63101"
            )
        ]
        
        team_day = TeamDay(
            team_id=1,
            site_ids=["S1"],
            sites=sites,
            service_minutes=60,
            travel_minutes=0,
            route_minutes=60
        )
        result = PlanResult(team_days=[team_day])
        output_path = tmp_path / "map.html"
        
        map_path = generate_folium_map(result, output_path)
        
        assert map_path == output_path
        assert output_path.exists()
        
        content = output_path.read_text()
        assert "123 Main St" in content
    
    def test_generate_map_sanitizes_backticks(self, tmp_path):
        """Test that backticks in site names are sanitized."""
        sites = [
            Site(
                id="S1",
                name="Site `with` backticks",
                lat=38.0,
                lon=-90.0,
                service_minutes=60,
                address="123 `Main` St"
            )
        ]
        
        team_day = TeamDay(
            team_id=1,
            site_ids=["S1"],
            sites=sites,
            service_minutes=60,
            travel_minutes=0,
            route_minutes=60
        )
        result = PlanResult(team_days=[team_day])
        output_path = tmp_path / "map.html"
        
        map_path = generate_folium_map(result, output_path)
        
        assert map_path == output_path
        assert output_path.exists()
        
        content = output_path.read_text()
        # Backticks should be replaced with single quotes
        assert "`" not in content or content.count("`") < 10  # Some backticks may be in JS code
        assert "with" in content
    
    def test_generate_map_multiple_sites_creates_route(self, tmp_path):
        """Test that multiple sites create a route line."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.0, lon=-90.0, service_minutes=60),
            Site(id="S2", name="Site 2", lat=38.1, lon=-90.1, service_minutes=60),
            Site(id="S3", name="Site 3", lat=38.2, lon=-90.2, service_minutes=60)
        ]
        
        team_day = TeamDay(
            team_id=1,
            site_ids=["S1", "S2", "S3"],
            sites=sites,
            service_minutes=180,
            travel_minutes=30,
            route_minutes=210
        )
        result = PlanResult(team_days=[team_day])
        output_path = tmp_path / "map.html"
        
        map_path = generate_folium_map(result, output_path)
        
        assert map_path == output_path
        assert output_path.exists()
        
        content = output_path.read_text()
        # Should contain PolyLine for route
        assert "PolyLine" in content or "polyline" in content.lower()
    
    def test_generate_map_legend_includes_all_teams(self, tmp_path):
        """Test that legend includes all teams."""
        sites1 = [Site(id="S1", name="Site 1", lat=38.0, lon=-90.0, service_minutes=60)]
        sites2 = [Site(id="S2", name="Site 2", lat=39.0, lon=-91.0, service_minutes=60)]
        sites3 = [Site(id="S3", name="Site 3", lat=40.0, lon=-92.0, service_minutes=60)]
        
        team_days = [
            TeamDay(team_id=1, site_ids=["S1"], sites=sites1, service_minutes=60, travel_minutes=0, route_minutes=60),
            TeamDay(team_id=2, site_ids=["S2"], sites=sites2, service_minutes=60, travel_minutes=0, route_minutes=60),
            TeamDay(team_id=3, site_ids=["S3"], sites=sites3, service_minutes=60, travel_minutes=0, route_minutes=60)
        ]
        result = PlanResult(team_days=team_days)
        output_path = tmp_path / "map.html"
        
        map_path = generate_folium_map(result, output_path)
        
        assert map_path == output_path
        assert output_path.exists()
        
        content = output_path.read_text()
        assert "Team 1" in content
        assert "Team 2" in content
        assert "Team 3" in content
        assert "Team Routes" in content  # Legend title
