import csv
from app.config import DATA_DIR


#Stand data
stands = [
    {
        "stand_id": "C01",
        "stand_type": "PLB",
        "max_size": "L"
    },
    {
        "stand_id": "C02",
        "stand_type": "PLB",
        "max_size": "M"
    },
    {
        "stand_id": "C03",
        "stand_type": "PLB",
        "max_size": "S"
    },
    {
        "stand_id": "R01",
        "stand_type": "REMOTE",
        "max_size": "L"
    },
    {
        "stand_id": "R02",
        "stand_type": "REMOTE",
        "max_size": "M"
    },
    {
        "stand_id": "R03",
        "stand_type": "REMOTE",
        "max_size": "S"
    }
]


#Flight Data
flights = [

    # Valid flight records
    {"flight_id": "AX101", "aircraft_size": "M",
     "arrival_time": "2027-01-15T06:05:00Z",
     "departure_time": "2027-01-15T07:30:00Z"},

    {"flight_id": "BQ202", "aircraft_size": "L",
     "arrival_time": "2027-01-15T06:15:00Z",
     "departure_time": "2027-01-15T08:00:00Z"},

    {"flight_id": "AX103", "aircraft_size": "S",
     "arrival_time": "2027-01-15T06:25:00Z",
     "departure_time": "2027-01-15T07:10:00Z"},

    {"flight_id": "CZ104", "aircraft_size": "M",
     "arrival_time": "2027-01-15T07:00:00Z",
     "departure_time": "2027-01-15T08:30:00Z"},

    {"flight_id": "DL105", "aircraft_size": "L",
     "arrival_time": "2027-01-15T07:20:00Z",
     "departure_time": "2027-01-15T09:00:00Z"},

    {"flight_id": "EV106", "aircraft_size": "S",
     "arrival_time": "2027-01-15T07:30:00Z",
     "departure_time": "2027-01-15T08:15:00Z"},

    {"flight_id": "FG107", "aircraft_size": "M",
     "arrival_time": "2027-01-15T08:00:00Z",
     "departure_time": "2027-01-15T09:20:00Z"},

    {"flight_id": "GH108", "aircraft_size": "S",
     "arrival_time": "2027-01-15T08:30:00Z",
     "departure_time": "2027-01-15T09:15:00Z"},

    {"flight_id": "JK109", "aircraft_size": "L",
     "arrival_time": "2027-01-15T09:00:00Z",
     "departure_time": "2027-01-15T10:30:00Z"},

    {"flight_id": "LM110", "aircraft_size": "M",
     "arrival_time": "2027-01-15T09:15:00Z",
     "departure_time": "2027-01-15T10:45:00Z"},

    {"flight_id": "NP111", "aircraft_size": "S",
     "arrival_time": "2027-01-15T09:30:00Z",
     "departure_time": "2027-01-15T10:10:00Z"},

    {"flight_id": "QR112", "aircraft_size": "M",
     "arrival_time": "2027-01-15T10:00:00Z",
     "departure_time": "2027-01-15T11:20:00Z"},

    {"flight_id": "ST113", "aircraft_size": "L",
     "arrival_time": "2027-01-15T10:15:00Z",
     "departure_time": "2027-01-15T11:45:00Z"},

    {"flight_id": "UV114", "aircraft_size": "S",
     "arrival_time": "2027-01-15T10:30:00Z",
     "departure_time": "2027-01-15T11:15:00Z"},

    {"flight_id": "WX115", "aircraft_size": "M",
     "arrival_time": "2027-01-15T11:00:00Z",
     "departure_time": "2027-01-15T12:00:00Z"},

    {"flight_id": "YZ116", "aircraft_size": "S",
     "arrival_time": "2027-01-15T11:15:00Z",
     "departure_time": "2027-01-15T11:55:00Z"},


    #Invalid flight records
    #1-Departure before arrival
    {"flight_id": "BAD001", "aircraft_size": "M",
     "arrival_time": "2027-01-15T09:20:00Z",
     "departure_time": "2027-01-15T08:50:00Z"},

    #2-Unsupported aircraft size
    {"flight_id": "BAD002", "aircraft_size": "XL",
     "arrival_time": "2027-01-15T07:40:00Z",
     "departure_time": "2027-01-15T09:10:00Z"},

    #3-Missing arrival time
    {"flight_id": "BAD003", "aircraft_size": "S",
     "arrival_time": "",
     "departure_time": "2027-01-15T10:05:00Z"},

    #4-Missing departure time
    {"flight_id": "BAD004", "aircraft_size": "M",
     "arrival_time": "2027-01-15T09:00:00Z",
     "departure_time": ""},

    #5-Invalid timestamp format
    {"flight_id": "BAD005", "aircraft_size": "L",
     "arrival_time": "15-01-2027 08:00",
     "departure_time": "2027-01-15T10:00:00Z"},

    #6-Duplicate flight ID (AX101 already exists)
    {"flight_id": "AX101", "aircraft_size": "S",
     "arrival_time": "2027-01-15T11:00:00Z",
     "departure_time": "2027-01-15T11:45:00Z"},

    #7-Missing flight ID
    {"flight_id": "", "aircraft_size": "S",
     "arrival_time": "2027-01-15T08:00:00Z",
     "departure_time": "2027-01-15T09:00:00Z"}
]


#CSV GENERATION FUNCTION
def generate_csv_files():

    #Create data directory if it does not exist
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    #Generate stands.csv
    with open(DATA_DIR / "stands.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["stand_id", "stand_type", "max_size"])
        writer.writeheader()
        writer.writerows(stands)

    #Generate flights.csv
    with open(DATA_DIR / "flights.csv", "w", newline="") as file:
        writer = csv.DictWriter(file,
                                    fieldnames=[
                                        "flight_id",
                                        "aircraft_size",
                                        "arrival_time",
                                        "departure_time"
                                    ])
        writer.writeheader()
        writer.writerows(flights)

    print("CSV files generated successfully!")

    print(f"Total stands: {len(stands)}")
    print(f"Total flight records: {len(flights)}")


#MAIN
if __name__ == "__main__":
    generate_csv_files()
