import csv
from app.config import STANDS_FILE, FLIGHTS_FILE

#Load Stands from stands.csv
def load_stands():
    """
    Read stands.csv and return all stand records.
    """

    stands = []

    with open(STANDS_FILE, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        required_columns = ["stand_id", "stand_type", "max_size"]

        if reader.fieldnames != required_columns:
            raise ValueError(
                "Invalid stands.csv columns. "
                f"Expected: {required_columns}"
            )

        for row in reader:
            stands.append(row)

    return stands


#Load flights from flights.csv
def load_flights():
    """
    Read flights.csv and return all flight records.
    """

    flights = []

    with open(FLIGHTS_FILE, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        required_columns = [
            "flight_id",
            "aircraft_size",
            "arrival_time",
            "departure_time"
        ]

        if reader.fieldnames != required_columns:
            raise ValueError(
                "Invalid flights.csv columns. "
                f"Expected: {required_columns}"
            )

        for row in reader:
            flights.append(row)

    return flights


#Load all data
def load_all_data():
    """
    Load both stands and flights.
    """

    stands = load_stands()
    flights = load_flights()

    return stands, flights
