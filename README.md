# Airport Stand Allocation System
A Python-based airport stand allocation system that assigns incoming aircraft to compatible airport stands while respecting aircraft size, stand availability, and turnaround time constraints.

Built as part of the **Aleph Full Stack Intern (Backend Focus) Take-Home Assignment**.

## 1. Overview
The Airport Stand Allocation System helps airport planners determine where incoming aircraft should park during their ground time.

The application:
- Reads airport stand and flight information from CSV files.
- Validates input data and identifies invalid records.
- Assigns valid flights to compatible PLB or remote stands.
- Ensures that aircraft size, stand availability, and turnaround constraints are respected.
- Calculates operational metrics, including PLB occupancy.
- Exposes allocation results through a REST API using FastAPI.

The application uses an in-memory approach without requiring a database.

## 2. Technology Stack
- **Language:** Python 3.14.2
- **API Framework:** FastAPI
- **ASGI Server:** Uvicorn
- **Data Handling:** Python CSV module
- **Testing:** Pytest
- **API Testing:** FastAPI TestClient

## 3. Project Structure
```text
aleph-airport-allocation/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── generate_data.py
│   ├── load_data.py
│   ├── validator.py
│   ├── allocator.py
│   └── metrics.py
│
├── data/
│   ├── stands.csv
│   └── flights.csv
│
├── tests/
│   ├── __init__.py
│   ├── test_allocator.py
│   ├── test_api.py
│   ├── test_metrics.py
│   └── test_validator.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

### Module Responsibilities

| Module | Responsibility |
|---|---|
| `config.py` | Centralized configuration, planning window, turnaround buffer, and size hierarchy |
| `generate_data.py` | Generates reproducible sample CSV datasets |
| `load_data.py` | Reads stand and flight CSV files |
| `validator.py` | Validates records and reports data issues |
| `allocator.py` | Assigns flights to compatible and available stands |
| `metrics.py` | Calculates allocation statistics and PLB occupancy |
| `main.py` | Initializes the application and exposes API endpoints |

## 4. Setup and Installation

### Prerequisites
- Python 3.10 or newer
- pip
The application was developed and tested using Python 3.14.2.

### Step 1: Clone the repository

```bash
git clone "https://github.com/GauriOvhal/airport-stand-allocation-system.git"
cd airport-stand-allocation-system
```

### Step 2: Create a virtual environment

**Windows:**
```powershell
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Generate sample data
```bash
python -m app.generate_data
```

This generates:
- `data/stands.csv`
- `data/flights.csv`

The sample data is generated using predefined records to ensure repeatable results.

### Step 5: Start the API
```bash
uvicorn app.main:app --reload
```

The API runs at:
`http://127.0.0.1:8000`

Interactive API documentation:
`http://127.0.0.1:8000/docs`

### Step 6: Run automated tests
```bash
pytest -v
```
The current test suite contains **22 automated tests** covering allocation, API endpoints, validation, and metrics.

## 5. Input Data
The application uses two CSV files as input.

### 5.1 stands.csv
Contains information about available airport stands.

| Stand ID | Stand Type | Maximum Aircraft Size |
|---|---|---|
| C01 | PLB | L |
| C02 | PLB | M |
| C03 | PLB | S |
| R01 | REMOTE | L |
| R02 | REMOTE | M |
| R03 | REMOTE | S |

A total of six stands are used:
- 3 PLB stands.
- 3 remote stands.

The stand sizes are mirrored across both types. This ensures that every aircraft size has both a PLB and a remote option.

PLB capacity is intentionally limited. Only one PLB stand (C01) can accommodate a large aircraft, making the preference for PLB facilities a meaningful allocation decision.

### 5.2 flights.csv
Contains one record per aircraft visit.

Each record includes:
- `flight_id`: Unique flight identifier.
- `aircraft_size`: Aircraft size (S, M, or L).
- `arrival_time`: Aircraft arrival time.
- `departure_time`: Aircraft departure time.

All timestamps use UTC in ISO 8601 format.

The dataset contains:
- 16 valid flight records.
- 7 intentionally invalid flight records.
- 23 total flight records.

The planning window is **06:00–12:00 UTC on 15 January 2027**.

### Why these numbers?

**Stands (6).**
Three PLB stands and three remote stands provide a small but meaningful allocation environment. Mirroring their size capacities ensures that the algorithm must make a genuine PLB-versus-remote choice.

The limited PLB capacity, particularly for large aircraft, demonstrates the competition for preferred facilities.

**Flights (16 valid).**
The dataset contains:
- 6 small aircraft.
- 6 medium aircraft.
- 4 large aircraft.

This provides a manageable dataset for manually checking allocation decisions while creating sufficient demand to exercise stand availability and turnaround constraints.

Four large aircraft compete for the single large-capacity PLB stand. Consequently, some large aircraft must use remote stands.

**Arrival spread.**
Arrival times range from 06:05 to 11:15 UTC, with intervals of approximately 10–35 minutes between consecutive arrivals.

Arrivals are deliberately clustered across different periods to create situations where multiple aircraft compete for available stands, alongside quieter periods.

**Ground times.**
The sample uses different ground durations according to aircraft size:
- Small aircraft: approximately 40–45 minutes.
- Medium aircraft: approximately 60–90 minutes.
- Large aircraft: approximately 90–105 minutes.

These durations create both overlapping and non-overlapping stand requirements. All departures occur within the planning window.

**Why predefined data?**
The sample records are written directly into the generator script rather than randomized. This makes the results reproducible and allows specific scenarios, such as overlapping flights, size incompatibility, and exact turnaround intervals, to be tested consistently.

## 6. Data Validation and Error Handling
The application validates both flight and stand records before allocation.

### Flight validation
| Validation | Action |
|---|---|
| Missing flight ID | Reject record |
| Duplicate flight ID | Reject duplicate occurrence |
| Invalid aircraft size | Reject record |
| Missing arrival time | Reject record |
| Missing departure time | Reject record |
| Invalid timestamp format | Reject record |
| Departure before or equal to arrival | Reject record |

The first valid occurrence of a flight ID is retained. Subsequent duplicate occurrences are rejected.

### Stand validation
The application checks:
- Missing stand IDs.
- Duplicate stand IDs.
- Valid stand types (PLB or REMOTE).
- Valid maximum aircraft sizes (S, M, or L).

### Handling invalid records
Invalid records are not silently discarded.
Each rejected record is stored with:
- Original CSV row number.
- Flight or stand identifier, where available.
- One or more rejection reasons.
- Rejection action.

Valid records continue to the allocation stage, while rejected records are available through the `/data-issues` endpoint.

### Sample data issues
The generated dataset includes seven intentionally invalid flight records:

| Issue | Example | Handling |
|---|---|---|
| Departure not later than arrival | BAD001 | Rejected |
| Invalid aircraft size | BAD002 (XL) | Rejected |
| Invalid arrival timestamp | BAD003 | Rejected |
| Invalid departure timestamp | BAD004 | Rejected |
| Another malformed arrival timestamp | BAD005 | Rejected |
| Duplicate flight ID | AX101 | Rejected |
| Missing flight ID | Empty ID | Rejected |

This ensures that validation and error reporting are exercised using realistic input problems.

## 7. Stand Allocation Algorithm
A greedy allocation algorithm is used to assign flights to stands.

### Allocation constraints
The following rules are treated as hard constraints:
1. A stand can accommodate only one aircraft at a time.
2. Aircraft size must not exceed the stand's maximum permitted size.
3. A minimum turnaround buffer of 15 minutes must be maintained between consecutive aircraft using the same stand.

The turnaround buffer is configurable through the centralized configuration module.

### Allocation preferences
The algorithm attempts to:
1. Prefer PLB stands over remote stands.
2. Use the smallest suitable stand for an aircraft.
3. Minimize the number of unassigned flights.

### Allocation process
1. Flights are sorted by arrival time.
2. For flights with the same arrival time, larger aircraft are considered first.
3. Compatible stands are identified using aircraft size rankings.
4. Suitable stands are ordered by stand preference and capacity.
5. Each candidate stand is checked against every existing flight in its schedule.
6. A stand is assigned only if all turnaround and occupancy constraints are satisfied.
7. If no suitable stand is available, the flight is marked as unassigned with a reason.

### Why a greedy approach?
A greedy approach was selected because it is straightforward to implement, understand, test, and explain.

It makes allocation decisions incrementally without requiring an external optimization solver.

### Limitations
A greedy algorithm does not guarantee a globally optimal allocation.
An early allocation decision may prevent a better overall arrangement later. The algorithm prioritizes immediate stand preferences rather than exploring every possible allocation combination.

**Example of a scenario the algorithm handles poorly:**
Consider one PLB stand capable of accommodating small aircraft and one remote stand, with three small aircraft:

| Flight | Arrival | Departure |
|---|---|---|
| A | 06:00 | 09:00 |
| B | 06:10 | 07:00 |
| C | 07:15 | 08:30 |

The algorithm processes flights by arrival time.

- Flight A arrives first and receives the PLB stand.
- Flight B cannot use the occupied PLB stand, so it receives the remote stand.
- Flight C can use the remote stand after the required 15-minute turnaround buffer.

The result is one PLB allocation and two remote allocations.

However, a better arrangement would be:
- Flight A on the remote stand.
- Flight B on the PLB stand.
- Flight C on the PLB stand after Flight B departs and completes its turnaround buffer.

This arrangement would result in two PLB allocations instead of one.

The greedy algorithm cannot identify this alternative because it commits to the first available preferred stand without reconsidering earlier assignments.

The preferred allocation also depends on the operational objective: maximizing the number of flights using PLB stands is different from maximizing total PLB occupied minutes.

## 8. API Endpoints
The application exposes four main GET endpoints.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/allocations` | Returns all assigned and unassigned flights |
| GET | `/stands/{stand_id}` | Returns flights assigned to a particular stand in arrival-time order |
| GET | `/metrics` | Returns allocation metrics |
| GET | `/data-issues` | Returns rejected records and their reasons |

An additional root endpoint (`/`) confirms that the API is running.

### Example requests
```http
GET /
GET /allocations
GET /stands/C01
GET /metrics
GET /data-issues
```

An unknown stand ID returns HTTP 404.
API documentation is available through FastAPI Swagger UI at `/docs`.

## 9. Outputs and Metrics
The application calculates operational metrics from the allocation results.

### 1. Assignment Rate
Measures the percentage of valid flights successfully assigned to a stand.
Formula:
`(Assigned Flights / Total Valid Flights) × 100`

Why it matters: Indicates how effectively the available stands accommodate scheduled aircraft.

### 2. Unassigned Flights
Measures the number of valid flights that could not receive a compatible and available stand.
Why it matters: Identifies flights requiring alternative arrangements or further planning.

### 3. PLB Allocation Percentage
Measures the proportion of assigned flights allocated to passenger loading bridge stands.
Formula:
`(PLB Allocations / Total Assigned Flights) × 100`

Why it matters: Helps planners understand how frequently preferred passenger loading bridge facilities are being used.

### 4. Stand Usage Percentage
Measures the proportion of available stands that received at least one flight assignment.
Formula:
`(Distinct Stands Used / Total Available Stands) × 100`
Why it matters: Provides a basic overview of stand utilization, although it does not account for the duration of occupancy.

### 5. PLB Occupancy Percentage
Measures the percentage of total available PLB stand-time occupied by assigned aircraft during the planning window.

Formula:
`(Total Occupied PLB Minutes / Total Available PLB Minutes) × 100`
The occupied time of each flight is clipped to the planning window before calculating the metric.

The denominator is calculated using:
`Number of PLB Stands × Planning Window Duration`

For the sample dataset:
- PLB stands: 3.
- Planning window: 360 minutes.
- Total available PLB capacity: 1,080 minutes.
- Occupied PLB time: 720 minutes.

Result:
`(720 / 1080) × 100 = 66.67%`

Why it matters: Shows how heavily the preferred stand resource is being utilized based on actual occupied time rather than simply counting assignments.

### Sample results

| Metric | Result |
|---|---:|
| Total valid flights | 16 |
| Assigned flights | 16 |
| Unassigned flights | 0 |
| Assignment rate | 100% |
| PLB allocations | 11 |
| PLB allocation percentage | 68.75% |
| Used stands | 6 |
| Total stands | 6 |
| Stand usage percentage | 100% |
| PLB occupied minutes | 720 |
| Available PLB minutes | 1,080 |
| PLB occupancy percentage | 66.67% |

These results are based on the generated sample dataset and the current greedy allocation algorithm.

## 10. Automated Testing
Pytest is used to verify the most important parts of the application.

The current test suite contains **22 automated tests**.

### Allocation tests
- Aircraft-to-stand size compatibility.
- Rejection of incompatible stand assignments.
- Prevention of overlapping allocations.
- Acceptance of exactly 15 minutes of turnaround time.
- Rejection of intervals shorter than 15 minutes.
- Preference for PLB stands.
- Trying another PLB stand when the first is occupied.
- Trying a remote stand when suitable PLB stands are occupied.
- Providing a reason for unassigned flights.

### Validation tests
- Acceptance of valid flight records.
- Rejection of invalid aircraft sizes.
- Detection of duplicate flight IDs.
- Rejection of invalid stand records.

### Metrics tests
- Correct calculation of allocation statistics.
- Correct handling of empty allocation data.
- Correct calculation of PLB occupancy when a flight extends beyond the planning window.

### API tests
The API endpoints are tested using FastAPI TestClient.

The tests verify:
- Successful response from the root endpoint.
- Retrieval of all flight allocations.
- Retrieval of stand details in arrival-time order.
- HTTP 404 response for an unknown stand.
- Retrieval of allocation metrics.
- Retrieval of rejected records and their validation reasons.

### Test results
```text
22 passed in 0.60s
```

All 22 tests passed in the latest test run without warnings.

| Test File | Number of Tests |
|---|---:|
| `test_allocator.py` | 9 |
| `test_api.py` | 6 |
| `test_metrics.py` | 3 |
| `test_validator.py` | 4 |
| **Total** | **22** |

The tests focus on allocation constraints because these rules must never be violated, along with validation, API behavior, and metric calculations that affect the reliability of the results.

Run the test suite using:
```bash
pytest -v
```

## 11. Assumptions and Their Implications
The following assumptions are made in the current implementation.

1. **Aircraft sizes are limited to S, M, and L.**  
   If a new size such as XL appears, it is rejected as invalid data instead of being allocated.

2. **Stand sizes follow the same S < M < L hierarchy.**  
   If specialized stands have different compatibility rules, the current size-ranking approach could assign aircraft incorrectly.

3. **PLB and REMOTE are the only supported stand types.**  
   A new type such as CARGO would be rejected, and the preference logic would not know how to rank it.

4. **All timestamps are provided in UTC.**  
   If local timestamps are supplied without conversion, flights could be misordered, overlaps could be calculated incorrectly, and flights could fall outside the intended planning window.

5. **Arrival and departure timestamps include timezone information.**  
   Naive timestamps without timezone information are rejected, which may exclude otherwise valid flights.

6. **A flight occupies its assigned stand from arrival until departure.**  
   If aircraft require stand access earlier or later because of towing or pushback operations, actual conflicts could be missed.

7. **A minimum 15-minute buffer is required between consecutive aircraft on the same stand, regardless of aircraft size.**  
   If larger aircraft require longer turnaround periods, the resulting schedule could be operationally unrealistic.

8. **Flight IDs and stand IDs are unique.**  
   If the same flight ID is reused for a different visit, the subsequent record could be rejected as a duplicate.

9. **All valid flights are expected to fall within the 06:00–12:00 planning window.**  
   The current validator does not enforce this boundary. A flight outside the window could still be allocated and included in assignment metrics.

10. **Input CSV files follow the expected column structure.**  
    Unexpected or missing columns may cause errors during data loading.

11. **Input data is loaded into memory when the application starts.**  
    Changes to CSV files are not reflected until the application is restarted.

12. **Flights are not moved after assignment.**  
    If flight schedules change, the application does not automatically re-plan existing allocations.

These assumptions define the current operating scope. Changes to them may require updates to validation, allocation logic, or configuration.

## 12. Use of AI
**AI tool used: ChatGPT**
ChatGPT was used as an implementation and development assistance tool during the project.

### Areas where ChatGPT assistance was used
- Help with translating planned functionality into Python implementation.
- Debugging implementation issues and resolving syntax errors.
- Reviewing allocation logic and identifying potential edge cases.
- Identifying issues in the stand availability-checking logic.
- Suggesting additional test scenarios for allocation constraints and metrics.
- Assistance with writing API tests using FastAPI TestClient.
- Refining technical documentation and README structure.

### What required correction or review
During allocator development, an earlier implementation had two issues:
- It checked only the last existing flight in a stand's schedule rather than checking every previously assigned flight.
- A `break` statement exited the stand-search loop prematurely instead of exiting only the inner schedule-checking loop.

These issues affected the correctness of stand availability checks.

The allocation logic was revised to check every existing flight assigned to a candidate stand and to continue searching other suitable stands when a candidate was unavailable.

Additional tests were introduced to verify multiple stand-selection scenarios and ensure that allocation constraints were maintained.

AI-generated suggestions were treated as assistance rather than automatically accepted solutions. Implementation decisions and proposed changes were reviewed against the assignment requirements.

### My contribution
The overall problem-solving approach, system design, allocation strategy, business rules, validation requirements, and implementation decisions were developed and directed by me.

I worked on integrating and reviewing the modules, understanding the allocation process, correcting implementation issues, and verifying the final behavior through automated tests.

The final implementation was tested using Pytest, with all 22 automated tests passing.

## 13. What I Would Do Next With One More Day
If given one additional day, I would prioritize the following improvements:

1. **Improve unassigned-flight explanations.**  
   Distinguish between situations where no stand is large enough and situations where all compatible stands are occupied or within the turnaround buffer. This would help planners understand whether additional capacity or schedule adjustments are required.

2. **Improve allocation decisions.**  
   Explore a second allocation pass that can reconsider earlier assignments when moving an aircraft to a remote stand could allow multiple later flights to use PLB stands. I would validate the results against exhaustive search on small datasets to compare allocation quality.

3. **Strengthen validation and API testing.**  
   Add planning-window boundary validation and further tests using FastAPI's TestClient to verify endpoint behavior, including unknown stand handling and flight ordering.

These improvements would make the system more informative, reliable, and suitable for more complex scheduling scenarios.
