"""Unit tests for Pydantic models."""

import pytest
from datetime import time, date
from planning_engine.models import (
    Site, Workday, TeamConfig, TeamDay, PlanRequest, PlanResult,
    CalendarPlanResult, Team, SiteProgress, ProgressBulkUpdate
)


class TestSite:
    """Tests for Site model."""
    
    def test_site_creation_minimal(self):
        """Test creating a site with minimal required fields."""
        site = Site(
            id="SITE001",
            name="Test Site",
            lat=38.6270,
            lon=-90.1994
        )
        assert site.id == "SITE001"
        assert site.name == "Test Site"
        assert site.lat == 38.6270
        assert site.lon == -90.1994
        assert site.service_minutes == 60  # default
        assert site.address is None
        assert site.blackout_dates is None
        assert site.index is None
    
    def test_site_creation_full(self):
        """Test creating a site with all fields."""
        site = Site(
            id="SITE002",
            name="Full Site",
            lat=38.6270,
            lon=-90.1994,
            service_minutes=90,
            address="123 Main St, St Louis, MO 63101",
            blackout_dates=[date(2025, 1, 15)],
            index=5
        )
        assert site.service_minutes == 90
        assert site.address == "123 Main St, St Louis, MO 63101"
        assert site.blackout_dates == [date(2025, 1, 15)]
        assert site.index == 5
    
    def test_site_invalid_coordinates(self):
        """Test that invalid coordinates raise validation errors."""
        with pytest.raises(Exception):  # Pydantic validation error
            Site(id="BAD", name="Bad", lat="invalid", lon=-90.0)


class TestWorkday:
    """Tests for Workday model."""
    
    def test_workday_creation(self):
        """Test creating a workday."""
        workday = Workday(
            start=time(8, 0),
            end=time(17, 0)
        )
        assert workday.start == time(8, 0)
        assert workday.end == time(17, 0)
    
    def test_workday_with_minutes(self):
        """Test workday with minutes."""
        workday = Workday(
            start=time(8, 30),
            end=time(16, 45)
        )
        assert workday.start == time(8, 30)
        assert workday.end == time(16, 45)


class TestTeamConfig:
    """Tests for TeamConfig model."""
    
    def test_team_config_creation(self):
        """Test creating a team config."""
        config = TeamConfig(
            teams=3,
            workday=Workday(start=time(8, 0), end=time(17, 0))
        )
        assert config.teams == 3
        assert config.workday.start == time(8, 0)
        assert config.workday.end == time(17, 0)


class TestTeamDay:
    """Tests for TeamDay model."""
    
    def test_team_day_minimal(self):
        """Test creating a team day with minimal fields."""
        team_day = TeamDay(
            team_id=1,
            site_ids=["SITE001", "SITE002"],
            service_minutes=120,
            travel_minutes=30,
            route_minutes=150
        )
        assert team_day.team_id == 1
        assert team_day.site_ids == ["SITE001", "SITE002"]
        assert team_day.service_minutes == 120
        assert team_day.travel_minutes == 30
        assert team_day.route_minutes == 150
        assert team_day.break_minutes == 0
        assert team_day.date is None
        assert team_day.cluster_id is None
        assert team_day.team_label is None
    
    def test_team_day_full(self):
        """Test creating a team day with all fields."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.0, lon=-90.0),
            Site(id="S2", name="Site 2", lat=38.1, lon=-90.1)
        ]
        team_day = TeamDay(
            team_id=2,
            site_ids=["S1", "S2"],
            sites=sites,
            service_minutes=120,
            travel_minutes=30,
            route_minutes=180,
            break_minutes=30,
            date=date(2025, 1, 15),
            cluster_id=0,
            team_label="C1-T1"
        )
        assert team_day.break_minutes == 30
        assert team_day.date == date(2025, 1, 15)
        assert team_day.cluster_id == 0
        assert team_day.team_label == "C1-T1"
        assert len(team_day.sites) == 2
    
    def test_team_day_date_serialization(self):
        """Test that dates are serialized to ISO format."""
        team_day = TeamDay(
            team_id=1,
            site_ids=["S1"],
            service_minutes=60,
            travel_minutes=15,
            route_minutes=75,
            date=date(2025, 1, 15)
        )
        # Test model_dump with serialization
        data = team_day.model_dump(mode='json')
        assert data['date'] == '2025-01-15'


class TestPlanRequest:
    """Tests for PlanRequest model."""
    
    def test_plan_request_minimal(self):
        """Test creating a plan request with minimal fields."""
        request = PlanRequest(
            workspace="test_workspace",
            team_config=TeamConfig(
                teams=2,
                workday=Workday(start=time(8, 0), end=time(17, 0))
            )
        )
        assert request.workspace == "test_workspace"
        assert request.sites is None
        assert request.state_abbr is None
        assert request.use_clusters is False
        assert request.max_route_minutes == 480
        assert request.break_minutes == 30
        assert request.service_minutes_per_site == 60
        assert request.fast_mode is False
    
    def test_plan_request_with_sites(self):
        """Test creating a plan request with explicit sites."""
        sites = [
            Site(id="S1", name="Site 1", lat=38.0, lon=-90.0),
            Site(id="S2", name="Site 2", lat=38.1, lon=-90.1)
        ]
        request = PlanRequest(
            workspace="test",
            sites=sites,
            team_config=TeamConfig(teams=1, workday=Workday(start=time(8, 0), end=time(17, 0)))
        )
        assert len(request.sites) == 2
        assert request.sites[0].id == "S1"
    
    def test_plan_request_with_dates(self):
        """Test plan request with date range."""
        request = PlanRequest(
            workspace="test",
            team_config=TeamConfig(teams=1, workday=Workday(start=time(8, 0), end=time(17, 0))),
            start_date=date(2025, 1, 1),
            end_date=date(2025, 1, 31)
        )
        assert request.start_date == date(2025, 1, 1)
        assert request.end_date == date(2025, 1, 31)
    
    def test_plan_request_with_clusters(self):
        """Test plan request with clustering enabled."""
        request = PlanRequest(
            workspace="test",
            state_abbr="LA",
            use_clusters=True,
            team_config=TeamConfig(teams=3, workday=Workday(start=time(8, 0), end=time(17, 0)))
        )
        assert request.use_clusters is True
        assert request.state_abbr == "LA"
    
    def test_plan_request_get_num_crews(self):
        """Test get_num_crews method."""
        request = PlanRequest(
            workspace="test",
            team_config=TeamConfig(teams=5, workday=Workday(start=time(8, 0), end=time(17, 0)))
        )
        assert request.get_num_crews() == 5


class TestPlanResult:
    """Tests for PlanResult model."""
    
    def test_plan_result_minimal(self):
        """Test creating a plan result with minimal fields."""
        result = PlanResult(team_days=[])
        assert result.team_days == []
        assert result.unassigned == 0
        assert result.start_date is None
        assert result.end_date is None
    
    def test_plan_result_with_team_days(self):
        """Test plan result with team days."""
        team_days = [
            TeamDay(
                team_id=1,
                site_ids=["S1", "S2"],
                service_minutes=120,
                travel_minutes=30,
                route_minutes=150
            )
        ]
        result = PlanResult(
            team_days=team_days,
            unassigned=5,
            start_date=date(2025, 1, 1),
            end_date=date(2025, 1, 15)
        )
        assert len(result.team_days) == 1
        assert result.unassigned == 5
        assert result.start_date == date(2025, 1, 1)


class TestCalendarPlanResult:
    """Tests for CalendarPlanResult model."""
    
    def test_calendar_plan_result(self):
        """Test creating a calendar plan result."""
        team_days = [
            TeamDay(
                team_id=1,
                site_ids=["S1"],
                service_minutes=60,
                travel_minutes=15,
                route_minutes=75
            )
        ]
        result = CalendarPlanResult(
            start_date=date(2025, 1, 1),
            end_date=date(2025, 1, 15),
            team_days=team_days,
            unassigned=0,
            crews_used=3,
            planning_days_used=10
        )
        assert result.start_date == date(2025, 1, 1)
        assert result.end_date == date(2025, 1, 15)
        assert result.crews_used == 3
        assert result.planning_days_used == 10
    
    def test_calendar_plan_result_to_plan_result(self):
        """Test converting calendar result to plan result."""
        team_days = [
            TeamDay(
                team_id=1,
                site_ids=["S1"],
                service_minutes=60,
                travel_minutes=15,
                route_minutes=75
            )
        ]
        calendar_result = CalendarPlanResult(
            start_date=date(2025, 1, 1),
            end_date=date(2025, 1, 15),
            team_days=team_days,
            unassigned=2,
            crews_used=3,
            planning_days_used=10
        )
        plan_result = calendar_result.to_plan_result()
        
        assert isinstance(plan_result, PlanResult)
        assert len(plan_result.team_days) == 1
        assert plan_result.unassigned == 2
        assert plan_result.start_date == date(2025, 1, 1)
        assert plan_result.end_date == date(2025, 1, 15)


class TestTeam:
    """Tests for Team model."""
    
    def test_team_minimal(self):
        """Test creating a team with minimal fields."""
        team = Team(
            team_id="1",
            team_name="Team Alpha",
            city="New Orleans"
        )
        assert team.team_id == "1"
        assert team.team_name == "Team Alpha"
        assert team.city == "New Orleans"
        assert team.assigned_clusters is None
        assert team.notes == ""
    
    def test_team_full(self):
        """Test creating a team with all fields."""
        team = Team(
            team_id="2",
            team_name="Team Beta",
            city="Baton Rouge",
            assigned_clusters="C1-T1,C1-T2",
            contact_name="John Doe",
            contact_phone="555-0101",
            contact_email="john@example.com",
            availability_start=date(2025, 1, 1),
            availability_end=date(2025, 3, 31),
            notes="Experienced crew",
            created_date=date(2025, 1, 1)
        )
        assert team.assigned_clusters == "C1-T1,C1-T2"
        assert team.contact_name == "John Doe"
        assert team.availability_start == date(2025, 1, 1)


class TestSiteProgress:
    """Tests for SiteProgress model."""
    
    def test_site_progress_minimal(self):
        """Test creating site progress with minimal fields."""
        progress = SiteProgress(
            site_id="SITE001",
            status="pending",
            state="LA"
        )
        assert progress.site_id == "SITE001"
        assert progress.status == "pending"
        assert progress.state == "LA"
        assert progress.scheduled_date is None
        assert progress.notes == ""
    
    def test_site_progress_full(self):
        """Test creating site progress with all fields."""
        progress = SiteProgress(
            site_id="SITE002",
            status="in_progress",
            scheduled_date=date(2025, 1, 15),
            crew_assigned="Team-A",
            notes="Installation scheduled",
            state="LA",
            city="New Orleans",
            street1="123 Main St",
            cluster_id=0,
            last_updated="2025-01-05T14:30:00"
        )
        assert progress.status == "in_progress"
        assert progress.scheduled_date == date(2025, 1, 15)
        assert progress.crew_assigned == "Team-A"
        assert progress.cluster_id == 0


class TestProgressBulkUpdate:
    """Tests for ProgressBulkUpdate model."""
    
    def test_progress_bulk_update(self):
        """Test creating a bulk update request."""
        update = ProgressBulkUpdate(
            site_ids=["S1", "S2", "S3"],
            status="completed",
            crew_assigned="Team-A",
            notes="Installation complete",
            scheduled_date=date(2025, 1, 15)
        )
        assert len(update.site_ids) == 3
        assert update.status == "completed"
        assert update.crew_assigned == "Team-A"
        assert update.scheduled_date == date(2025, 1, 15)
