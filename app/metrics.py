from app.config import PLANNING_START, PLANNING_END

def plb_occupancy_percentage(allocations, stands):
    #Count the available PLB stands
    plb_stand_count = sum( 1 for stand in stands if stand["stand_type"] == "PLB")

    #Calculate total available PLB minutes
    window_minutes = ( PLANNING_END - PLANNING_START).total_seconds() / 60
    capacity = plb_stand_count * window_minutes
    if capacity == 0:
        return 0

    occupied_minutes = 0

    #Calculate occupied time for each PLB allocation
    for allocation in allocations:

        #Ignore remote stand allocations
        if allocation["stand_type"] != "PLB":
            continue

        #Clip flight times to the planning window
        start = max( allocation["arrival_time"], PLANNING_START)

        end = min( allocation["departure_time"], PLANNING_END )

        #Count only positive occupied time
        if end > start:
            occupied_minutes += ( end - start ).total_seconds() / 60

    return round(
        (occupied_minutes / capacity) * 100, 2)


def calculate_metrics(allocations, unassigned_flights, stands):
    total_flights = len(allocations) + len(unassigned_flights)
    assigned_count = len(allocations)
    unassigned_count = len(unassigned_flights)

    #Calculate assignment rate
    if total_flights > 0:
        assignment_rate = (assigned_count / total_flights) * 100
    else:
        assignment_rate = 0

    #Count flights allocated to PLB stands
    plb_count = sum( 1 for allocation in allocations if allocation["stand_type"] == "PLB" )

    if assigned_count > 0:
        plb_percentage = (plb_count / assigned_count) * 100
    else:
        plb_percentage = 0

    #Find how many different stands received at least one flight
    used_stand_ids = { allocation["stand_id"] for allocation in allocations }

    used_stands = len(used_stand_ids)
    total_stands = len(stands)

    if total_stands > 0:
        stand_usage_percentage = (used_stands / total_stands) * 100
    else:
        stand_usage_percentage = 0

    #Calculate time-based PLB occupancy
    plb_occupancy = plb_occupancy_percentage( allocations, stands )

    return {
        "total_valid_flights": total_flights,
        "assigned_flights": assigned_count,
        "unassigned_flights": unassigned_count,
        "assignment_rate_percentage": round(assignment_rate, 2),
        "plb_allocations": plb_count,
        "plb_allocation_percentage": round(plb_percentage, 2),
        "used_stands": used_stands,
        "total_stands": total_stands,
        "stand_usage_percentage": round(stand_usage_percentage, 2),
        "plb_occupancy_percentage": plb_occupancy
    }
