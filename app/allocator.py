from app.config import SIZE_RANK, TURNAROUND_BUFFER

def allocate_flights(flights, stands):
    allocations = []
    unassigned_flights = []

    #Maintain a schedule for every stand
    stand_schedules = { stand["stand_id"]: [] for stand in stands }

    #Process earlier arrivals first
    #For equal arrival times, consider larger aircraft first
    sorted_flights = sorted(
        flights,
        key=lambda flight: (
            flight["arrival_time"],
            -SIZE_RANK[flight["aircraft_size"]]
        )
    )

    for flight in sorted_flights:
        suitable_stands = []

        #Find stands that can accommodate this aircraft
        for stand in stands:
            if SIZE_RANK[stand["max_size"]] >= SIZE_RANK[flight["aircraft_size"]]:
                suitable_stands.append(stand)

        #Prefer PLB stands, then smaller suitable stands
        suitable_stands.sort(
            key=lambda stand: (
                stand["stand_type"] != "PLB",
                SIZE_RANK[stand["max_size"]]
            )
        )
        assigned_stand = None

        #Check each suitable stand until an available one is found
        for stand in suitable_stands:
            schedule = stand_schedules[stand["stand_id"]]
            is_available = True

            #Check against every existing flight on this stand
            for existing_flight in schedule:

                #Check whether the two aircraft have sufficient separation, including the turnaround buffer.
                enough_gap = (
                    flight["arrival_time"]
                    >= existing_flight["departure_time"] + TURNAROUND_BUFFER
                    or
                    existing_flight["arrival_time"]
                    >= flight["departure_time"] + TURNAROUND_BUFFER
                )

                if not enough_gap:
                    is_available = False
                    break

            #If this stand is unavailable, try the next stand
            if is_available:
                assigned_stand = stand
                break

        #Assign the flight if a suitable stand is available
        if assigned_stand:
            allocation = {
                "flight_id": flight["flight_id"],
                "aircraft_size": flight["aircraft_size"],
                "arrival_time": flight["arrival_time"],
                "departure_time": flight["departure_time"],
                "stand_id": assigned_stand["stand_id"],
                "stand_type": assigned_stand["stand_type"]
            }

            allocations.append(allocation)
            stand_schedules[assigned_stand["stand_id"]].append(flight)

        else:
            unassigned_flights.append({
                "flight_id": flight["flight_id"],
                "aircraft_size": flight["aircraft_size"],
                "arrival_time": flight["arrival_time"],
                "departure_time": flight["departure_time"],
                "reason": (
                    "No compatible stand is available "
                    "with the required turnaround buffer."
                )
            })

    return {
        "allocations": allocations,
        "unassigned_flights": unassigned_flights
    }
