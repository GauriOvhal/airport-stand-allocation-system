from fastapi import FastAPI, HTTPException
from app.load_data import load_all_data
from app.validator import validate_flights, validate_stands
from app.allocator import allocate_flights
from app.metrics import calculate_metrics

#FASTAPI initialize
app = FastAPI(
    title="Airport Stand Allocation System",
    description="API for airport aircraft stand allocation",
    version="1.0.0"
)


#load, validate, allocate data
raw_stands, raw_flights = load_all_data()
valid_stands, stand_issues = validate_stands(raw_stands)
valid_flights, flight_issues = validate_flights(raw_flights)
allocation_result = allocate_flights(valid_flights, valid_stands)

allocations = allocation_result["allocations"]
unassigned_flights = allocation_result["unassigned_flights"]
data_issues = flight_issues + stand_issues

metrics = calculate_metrics(allocations, unassigned_flights, valid_stands)


#root endpoint
@app.get("/")
def home():
    return {
        "message": "Airport Stand Allocation API is running",
        "documentation": "/docs"
    }


#1-get all the allocations
@app.get("/allocations")
def get_allocations():
    results = []

    #Add assigned flights
    for allocation in allocations:
        results.append({ **allocation, "status": "assigned", "reason": None })

    #Add unassigned flights
    for flight in unassigned_flights:
        results.append({
        **flight,
        "stand_id": None,
        "stand_type": None,
        "status": "unassigned",
        "reason": None
        })
    #Return all flights in arrival time order
    results.sort(key=lambda flight: flight["arrival_time"])

    return {
        "total_flights": len(results),
        "assigned": len(allocations),
        "unassigned": len(unassigned_flights),
        "allocations": results
    }


#2- get flights on a particular stand
@app.get("/stands/{stand_id}")
def get_stand_details(stand_id: str):

    #Find the requested stand
    stand = next(
        (
            item for item in valid_stands
            if item["stand_id"] == stand_id
        ),
        None
    )

    if stand is None:
        raise HTTPException(
            status_code=404,
            detail=f"Stand {stand_id} not found."
        )

    #Find flights assigned to this stand
    stand_flights = [
        allocation
        for allocation in allocations
        if allocation["stand_id"] == stand_id
    ]

    #Sort flights by arrival time
    stand_flights.sort( key=lambda flight: flight["arrival_time"])

    return {
        "stand": stand,
        "total_flights": len(stand_flights),
        "flights": stand_flights
    }


#3- get metrics
@app.get("/metrics")
def get_metrics():
    return metrics


#4- data issues
@app.get("/data-issues")
def get_data_issues():
    return {
        "total_issues": len(data_issues),
        "issues": data_issues
    }
