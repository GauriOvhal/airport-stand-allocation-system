from datetime import datetime, timezone
from app.config import VALID_AIRCRAFT_SIZES, VALID_STAND_TYPES

def parse_utc_datetime(value):
    """
    Convert a timestamp string into a timezone-aware datetime.
    Example: 2027-01-15T06:05:00Z
    """
    parsed_time = datetime.fromisoformat(value.replace("Z", "+00:00"))

    if parsed_time.tzinfo is None:
        raise ValueError("Timestamp must include a timezone.")

    if parsed_time.utcoffset().total_seconds() != 0:
        raise ValueError("Timestamp must be in UTC.")

    return parsed_time.astimezone(timezone.utc)


def validate_flights(flights):
    valid_flights = []
    data_issues = []
    seen_flight_ids = set()

    for row_number, flight in enumerate(flights, start=2):
        reasons = []

        flight_id = flight["flight_id"].strip()
        aircraft_size = flight["aircraft_size"].strip().upper()
        arrival_value = flight["arrival_time"].strip()
        departure_value = flight["departure_time"].strip()

        #Check flight ID
        if not flight_id:
            reasons.append("Flight ID is missing.")

        #Check aircraft size
        if aircraft_size not in VALID_AIRCRAFT_SIZES:
            reasons.append(f"Invalid aircraft size: {aircraft_size}.")

        #Check arrival timestamp
        arrival_time = None
        try:
            arrival_time = parse_utc_datetime(arrival_value)
        except (ValueError, AttributeError):
            reasons.append("Invalid arrival timestamp.")

        #Check departure timestamp
        departure_time = None
        try:
            departure_time = parse_utc_datetime(departure_value)
        except (ValueError, AttributeError):
            reasons.append("Invalid departure timestamp.")

        #Departure must be later than arrival
        if arrival_time and departure_time:
            if departure_time <= arrival_time:
                reasons.append("Departure time must be later than arrival time.")

        #Reject duplicate IDs
        if flight_id and flight_id in seen_flight_ids:
            reasons.append(f"Duplicate flight ID: {flight_id}.")

        #Reject the row if any validation failed
        if reasons:
            data_issues.append({
                "row_number": row_number,
                "flight_id": flight_id or None,
                "reason": reasons,
                "action": "Rejected"
            })
            continue

        #Remember ID only after the row passes validation
        seen_flight_ids.add(flight_id)

        #Store the validated flight with actual datetime objects
        valid_flights.append({
            "flight_id": flight_id,
            "aircraft_size": aircraft_size,
            "arrival_time": arrival_time,
            "departure_time": departure_time
        })

    return valid_flights, data_issues


def validate_stands(stands):
    valid_stands = []
    data_issues = []
    seen_stand_ids = set()

    for row_number, stand in enumerate(stands, start=2):
        reasons = []

        stand_id = stand["stand_id"].strip()
        stand_type = stand["stand_type"].strip().upper()
        max_size = stand["max_size"].strip().upper()

        if not stand_id:
            reasons.append("Stand ID is missing.")

        if stand_type not in VALID_STAND_TYPES:
            reasons.append(f"Invalid stand type: {stand_type}.")

        if max_size not in VALID_AIRCRAFT_SIZES:
            reasons.append(f"Invalid maximum aircraft size: {max_size}.")

        if stand_id and stand_id in seen_stand_ids:
            reasons.append(f"Duplicate stand ID: {stand_id}.")

        if reasons:
            data_issues.append({
                "row_number": row_number,
                "stand_id": stand_id or None,
                "reason": reasons,
                "action": "Rejected"
            })
            continue

        seen_stand_ids.add(stand_id)

        valid_stands.append({
            "stand_id": stand_id,
            "stand_type": stand_type,
            "max_size": max_size
        })

    return valid_stands, data_issues
