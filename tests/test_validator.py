from app.validator import validate_flights, validate_stands

def test_valid_flight():
    flights = [
        {
            "flight_id": "F001",
            "aircraft_size": "M",
            "arrival_time": "2027-01-15T06:00:00Z",
            "departure_time": "2027-01-15T07:00:00Z"
        }
    ]

    valid, issues = validate_flights(flights)

    assert len(valid) == 1
    assert len(issues) == 0


def test_invalid_aircraft_size():
    flights = [
        {
            "flight_id": "F001",
            "aircraft_size": "XL",
            "arrival_time": "2027-01-15T06:00:00Z",
            "departure_time": "2027-01-15T07:00:00Z"
        }
    ]

    valid, issues = validate_flights(flights)

    assert len(valid) == 0
    assert len(issues) == 1


def test_duplicate_flight_id():
    flights = [
        {
            "flight_id": "F001",
            "aircraft_size": "M",
            "arrival_time": "2027-01-15T06:00:00Z",
            "departure_time": "2027-01-15T07:00:00Z"
        },
        {
            "flight_id": "F001",
            "aircraft_size": "S",
            "arrival_time": "2027-01-15T08:00:00Z",
            "departure_time": "2027-01-15T09:00:00Z"
        }
    ]

    valid, issues = validate_flights(flights)

    assert len(valid) == 1
    assert len(issues) == 1
    assert "Duplicate flight ID" in issues[0]["reason"][0]


def test_invalid_stand():
    stands = [
        {
            "stand_id": "C01",
            "stand_type": "INVALID",
            "max_size": "L"
        }
    ]

    valid, issues = validate_stands(stands)
    assert len(valid) == 0
    assert len(issues) == 1
