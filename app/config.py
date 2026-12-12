from datetime import date, datetime, time, timezone, timedelta
from pathlib import Path

#Project paths
#Get the main project directory
BASE_DIR = Path(__file__).resolve().parent.parent

#Directory containing CSV files
DATA_DIR = BASE_DIR / "data"

#CSV file paths
STANDS_FILE = DATA_DIR / "stands.csv"
FLIGHTS_FILE = DATA_DIR / "flights.csv"


# PLANNING CONFIGURATION
#Date for which we are planning aircraft allocation
PLANNING_DATE = date(2027, 1, 15)

#Planning window starts at 06:00 UTC
PLANNING_START = datetime.combine(
    PLANNING_DATE,
    time(6, 0),
    tzinfo=timezone.utc
)

#Planning window ends at 12:00 UTC
PLANNING_END = datetime.combine(
    PLANNING_DATE,
    time(12, 0),
    tzinfo=timezone.utc
)


#ALLOCATION CONFIGURATION
#Minimum time required between two flights using the same stand
TURNAROUND_BUFFER = timedelta(minutes=15)


#VALID VALUES
#Supported aircraft sizes
VALID_AIRCRAFT_SIZES = ("S", "M", "L")

#Supported stand types
VALID_STAND_TYPES = ("PLB", "REMOTE")

#Aircraft and stand size hierarchy
SIZE_RANK = {
    "S": 1,
    "M": 2,
    "L": 3
}
