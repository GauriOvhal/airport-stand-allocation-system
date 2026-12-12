from datetime import datetime, timezone
from app.allocator import allocate_flights


def make_time(hour, minute):
    return datetime( 2027, 1, 15, hour, minute, tzinfo=timezone.utc)


def make_flight(flight_id, size, arrival, departure):
    return {
        "flight_id": flight_id,
        "aircraft_size": size,
        "arrival_time": arrival,
        "departure_time": departure
    }


def make_stand(stand_id, stand_type, max_size):
    return {
        "stand_id": stand_id,
        "stand_type": stand_type,
        "max_size": max_size
    }


def test_aircraft_fits_stand():
    stands = [make_stand("C01", "PLB", "L")]

    flights = [
        make_flight(
            "F001", "M",
            make_time(6, 0),
            make_time(7, 0)
        )
    ]

    result = allocate_flights(flights, stands)
    assert len(result["allocations"]) == 1
    assert result["allocations"][0]["stand_id"] == "C01"


def test_aircraft_does_not_fit_stand():
    stands = [make_stand("C01", "PLB", "S")]

    flights = [
        make_flight(
            "F001", "L",
            make_time(6, 0),
            make_time(7, 0)
        )
    ]

    result = allocate_flights(flights, stands)
    assert len(result["allocations"]) == 0
    assert len(result["unassigned_flights"]) == 1


def test_overlapping_flights_are_not_assigned_same_stand():
    stands = [make_stand("C01", "PLB", "L")]

    flights = [
        make_flight(
            "F001", "M",
            make_time(6, 0),
            make_time(8, 0)
        ),
        make_flight(
            "F002", "M",
            make_time(7, 0),
            make_time(9, 0)
        )
    ]

    result = allocate_flights(flights, stands)
    assert len(result["allocations"]) == 1
    assert len(result["unassigned_flights"]) == 1


def test_exactly_15_minute_buffer_is_allowed():
    stands = [make_stand("C01", "PLB", "L")]

    flights = [
        make_flight(
            "F001", "M",
            make_time(6, 0),
            make_time(7, 0)
        ),
        make_flight(
            "F002", "M",
            make_time(7, 15),
            make_time(8, 0)
        )
    ]

    result = allocate_flights(flights, stands)

    assert len(result["allocations"]) == 2
    assert len(result["unassigned_flights"]) == 0


def test_less_than_15_minute_buffer_is_not_allowed():
    stands = [make_stand("C01", "PLB", "L")]

    flights = [
        make_flight(
            "F001", "M",
            make_time(6, 0),
            make_time(7, 0)
        ),
        make_flight(
            "F002", "M",
            make_time(7, 14),
            make_time(8, 0)
        )
    ]

    result = allocate_flights(flights, stands)

    assert len(result["allocations"]) == 1
    assert len(result["unassigned_flights"]) == 1


def test_plb_is_preferred_over_remote():
    stands = [
        make_stand("R01", "REMOTE", "L"),
        make_stand("C01", "PLB", "L")
    ]

    flights = [
        make_flight(
            "F001", "M",
            make_time(6, 0),
            make_time(7, 0)
        )
    ]

    result = allocate_flights(flights, stands)
    assert result["allocations"][0]["stand_type"] == "PLB"


def test_second_plb_stand_is_tried_when_first_is_occupied():
    stands = [
        make_stand("C01", "PLB", "L"),
        make_stand("C02", "PLB", "L")
    ]

    flights = [
        make_flight(
            "F001", "M",
            make_time(6, 0),
            make_time(8, 0)
        ),
        make_flight(
            "F002", "M",
            make_time(6, 30),
            make_time(7, 30)
        )
    ]

    result = allocate_flights(flights, stands)

    assert len(result["allocations"]) == 2

    assigned_stands = {
        item["flight_id"]: item["stand_id"]
        for item in result["allocations"]
    }

    assert assigned_stands["F001"] == "C01"
    assert assigned_stands["F002"] == "C02"


def test_remote_stand_is_tried_when_plb_is_occupied():
    stands = [
        make_stand("C01", "PLB", "L"),
        make_stand("R01", "REMOTE", "L")
    ]

    flights = [
        make_flight(
            "F001", "L",
            make_time(6, 0),
            make_time(8, 0)
        ),
        make_flight(
            "F002", "L",
            make_time(6, 30),
            make_time(7, 30)
        )
    ]

    result = allocate_flights(flights, stands)
    assert len(result["allocations"]) == 2

    assigned_stands = {
        item["flight_id"]: item["stand_id"]
        for item in result["allocations"]
    }

    assert assigned_stands["F001"] == "C01"
    assert assigned_stands["F002"] == "R01"


def test_unassigned_flight_has_a_reason():
    stands = [
        make_stand("C01", "PLB", "S")
    ]

    flights = [
        make_flight(
            "F001", "L",
            make_time(6, 0),
            make_time(7, 0)
        )
    ]

    result = allocate_flights(flights, stands)
    assert len(result["unassigned_flights"]) == 1
    unassigned = result["unassigned_flights"][0]
    assert unassigned["flight_id"] == "F001"
    assert unassigned["reason"]
