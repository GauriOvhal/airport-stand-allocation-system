from fastapi.testclient import TestClient
from app.main import app

#Create a test client for the FastAPI application
client = TestClient(app)


#1. Test the root endpoint
def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Airport Stand Allocation API is running",
        "documentation": "/docs"
    }


#2. Test the allocations endpoint
def test_get_all_allocations():
    response = client.get("/allocations")
    assert response.status_code == 200
    data = response.json()
    assert data["total_flights"] == 16
    assert data["assigned"] == 16
    assert data["unassigned"] == 0
    assert len(data["allocations"]) == 16

    #Check that flights are returned in arrival-time order
    arrival_times = [
        flight["arrival_time"]
        for flight in data["allocations"]
    ]

    assert arrival_times == sorted(arrival_times)


#3. Test a valid stand endpoint
def test_get_stand_details():
    response = client.get("/stands/C01")
    assert response.status_code == 200
    data = response.json()
    assert data["stand"]["stand_id"] == "C01"
    assert data["stand"]["stand_type"] == "PLB"
    assert data["total_flights"] == 3

    #Check that flights are sorted by arrival time
    arrival_times = [
        flight["arrival_time"]
        for flight in data["flights"]
    ]

    assert arrival_times == sorted(arrival_times)


#4. Test an unknown stand
def test_unknown_stand_returns_404():
    response = client.get("/stands/INVALID")
    assert response.status_code == 404
    assert response.json()["detail"] == "Stand INVALID not found."


#5. Test the metrics endpoint
def test_get_metrics():
    response = client.get("/metrics")
    assert response.status_code == 200
    data = response.json()
    assert data["total_valid_flights"] == 16
    assert data["assigned_flights"] == 16
    assert data["unassigned_flights"] == 0
    assert data["assignment_rate_percentage"] == 100.0
    assert data["plb_allocations"] == 11
    assert data["plb_allocation_percentage"] == 68.75
    assert data["plb_occupancy_percentage"] == 66.67


#6. Test the data issues endpoint
def test_get_data_issues():
    response = client.get("/data-issues")
    assert response.status_code == 200
    data = response.json()
    assert data["total_issues"] == 7
    assert len(data["issues"]) == 7

    #Every rejected record should have a reason
    for issue in data["issues"]:
        assert issue["action"] == "Rejected"
        assert len(issue["reason"]) > 0
