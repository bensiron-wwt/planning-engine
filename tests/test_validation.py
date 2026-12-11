"""Unit tests for request validation."""

import pytest
from datetime import time, date
from planning_engine.core.validation import validate_plan_request
from planning_engine.models import PlanRequest, TeamConfig, Workday, Site


class TestValidatePlanRequest:
    """Tests for validate_plan_request function."""
    
    def test_valid_request_with_sites(self):
        """Test that a valid request with sites passes validation."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.0, lon=-90.0),
            Site(id="S2", name="Site 2", lat=38.1, lon=-90.1)
        ]
        request = PlanRequest(
            workspace="test",
            sites=sites,
            team_config=TeamConfig(
                teams=2,
                workday=Workday(start=time(8, 0), end=time(17, 0))
            )
        )
        # Should not raise any exception
        validate_plan_request(request)
    
    def test_valid_request_with_state_abbr(self):
        """Test that a valid request with state_abbr passes validation."""
        request = PlanRequest(
            workspace="test",
            state_abbr="LA",
            team_config=TeamConfig(
                teams=2,
                workday=Workday(start=time(8, 0), end=time(17, 0))
            )
        )
        # Should not raise any exception
        validate_plan_request(request)
    
    def test_clusters_without_state_abbr_raises_error(self):
        """Test that using clusters without state_abbr raises ValueError."""
        request = PlanRequest(
            workspace="test",
            use_clusters=True,
            team_config=TeamConfig(
                teams=2,
                workday=Workday(start=time(8, 0), end=time(17, 0))
            )
        )
        with pytest.raises(ValueError, match="state_abbr is required when use_clusters is True"):
            validate_plan_request(request)
    
    def test_no_sites_without_workspace_raises_error(self):
        """Test that missing workspace when sites not provided raises ValueError."""
        request = PlanRequest(
            workspace="",
            team_config=TeamConfig(
                teams=2,
                workday=Workday(start=time(8, 0), end=time(17, 0))
            )
        )
        with pytest.raises(ValueError, match="workspace is required"):
            validate_plan_request(request)
    
    def test_no_sites_without_state_abbr_raises_error(self):
        """Test that missing state_abbr when sites not provided raises ValueError."""
        request = PlanRequest(
            workspace="test",
            team_config=TeamConfig(
                teams=2,
                workday=Workday(start=time(8, 0), end=time(17, 0))
            )
        )
        with pytest.raises(ValueError, match="state_abbr is required when sites are not provided"):
            validate_plan_request(request)
    
    def test_zero_sites_without_clusters_raises_error(self):
        """Test that zero sites without clustering raises ValueError."""
        request = PlanRequest(
            workspace="test",
            sites=[],
            team_config=TeamConfig(
                teams=2,
                workday=Workday(start=time(8, 0), end=time(17, 0))
            )
        )
        with pytest.raises(ValueError, match="Cannot plan with zero sites"):
            validate_plan_request(request)
    
    def test_end_date_without_start_date_raises_error(self):
        """Test that end_date without start_date raises ValueError."""
        sites = [Site(id="S1", name="Site 1", lat=38.0, lon=-90.0)]
        request = PlanRequest(
            workspace="test",
            sites=sites,
            end_date=date(2025, 1, 31),
            team_config=TeamConfig(
                teams=2,
                workday=Workday(start=time(8, 0), end=time(17, 0))
            )
        )
        with pytest.raises(ValueError, match="start_date is required when end_date is provided"):
            validate_plan_request(request)
    
    def test_valid_request_with_both_dates(self):
        """Test that request with both start and end dates is valid."""
        sites = [Site(id="S1", name="Site 1", lat=38.0, lon=-90.0)]
        request = PlanRequest(
            workspace="test",
            sites=sites,
            start_date=date(2025, 1, 1),
            end_date=date(2025, 1, 31),
            team_config=TeamConfig(
                teams=2,
                workday=Workday(start=time(8, 0), end=time(17, 0))
            )
        )
        # Should not raise any exception
        validate_plan_request(request)
    
    def test_valid_request_with_clusters_and_state(self):
        """Test that request with clusters and state_abbr is valid."""
        request = PlanRequest(
            workspace="test",
            state_abbr="LA",
            use_clusters=True,
            team_config=TeamConfig(
                teams=3,
                workday=Workday(start=time(8, 0), end=time(17, 0))
            )
        )
        # Should not raise any exception
        validate_plan_request(request)
