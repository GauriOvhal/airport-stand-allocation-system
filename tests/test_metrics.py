from datetime import datetime, timezone
from app.metrics import calculate_metrics, plb_occupancy_percentage


def test_metrics_calculation():
    allocations = [
        {
            "flight_id": "F001",
            "stand_id": "C01",
            "stand_type": "PLB",
            "arrival_time": datetime(2027, 1, 15, 6, 0, tzinfo=timezone.utc),
            "departure_time": datetime(2027, 1, 15, 7, 0, tzinfo=timezone.utc)
        },
        {
            "flight_id": "F002",
            "stand_id": "R01",
            "stand_type": "REMOTE",
            "arrival_time": datetime(2027, 1, 15, 7, 0, tzinfo=timezone.utc),
            "departure_time": datetime(2027, 1, 15, 8, 0, tzinfo=timezone.utc)
        }
    ]

    unassigned = [{"flight_id": "F003"}]

    stands = [
        {"stand_id": "C01", "stand_type": "PLB"},
        {"stand_id": "R01", "stand_type": "REMOTE"},
        {"stand_id": "C02", "stand_type": "PLB"}
    ]

    result = calculate_metrics(allocations, unassigned, stands)
    assert result["total_valid_flights"] == 3
    assert result["assigned_flights"] == 2
    assert result["unassigned_flights"] == 1
    assert result["assignment_rate_percentage"] == 66.67
    assert result["plb_allocations"] == 1
    assert result["plb_allocation_percentage"] == 50.0
    assert result["used_stands"] == 2
    assert result["total_stands"] == 3
    assert result["stand_usage_percentage"] == 66.67
    assert result["plb_occupancy_percentage"] == 8.33


def test_metrics_with_no_flights():
    result = calculate_metrics([], [], [])
    assert result["assignment_rate_percentage"] == 0
    assert result["plb_allocation_percentage"] == 0
    assert result["stand_usage_percentage"] == 0
    assert result["plb_occupancy_percentage"] == 0


def test_plb_occupancy_clips_flight_to_planning_window():
    stands = [
        {"stand_id": "C01", "stand_type": "PLB"},
        {"stand_id": "C02", "stand_type": "PLB"},
        {"stand_id": "C03", "stand_type": "PLB"}
    ]

    allocations = [
        {
            "flight_id": "TEST001",
            "stand_id": "C01",
            "stand_type": "PLB",
            "arrival_time": datetime(
                2027, 1, 15, 5, 30, tzinfo=timezone.utc
            ),
            "departure_time": datetime(
                2027, 1, 15, 7, 0, tzinfo=timezone.utc
            )
        }
    ]

    result = plb_occupancy_percentage(allocations, stands)

    #Only 60 minutes fall within the planning window
    #Total capacity = 3 stands * 360 minutes = 1080 minutes
    assert result == 5.56
