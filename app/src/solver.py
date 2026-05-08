"""
solver.py - Student A: CSP Backtracking Solver with MRV Heuristic
Finds valid room-time assignments for a booking request
"""
import pandas as pd
from constraints import validate_room  # ✅ Fixed: Removed 'src.' prefix

def find_valid_rooms(group_size, day, start_hour, duration, required_features, 
                     rooms_df=None, bookings_df=None):
    """
    Main solver function - returns (valid_rooms: list, rejected_reasons: list)
    """
    # Load data if not provided
    if rooms_df is None:
        rooms_df = pd.read_excel("data/rooms.xlsx")
    if bookings_df is None:
        bookings_df = pd.read_excel("data/bookings.csv.xlsx")
    
    valid_rooms = []
    rejected_reasons = []
    
    # MRV Heuristic: Sort rooms by capacity (smaller rooms first = more constrained)
    sorted_rooms = rooms_df.sort_values("capacity").to_dict("records")
    
    for room in sorted_rooms:
        is_valid, reason = validate_room(
            room, bookings_df, group_size, day, start_hour, duration, required_features
        )
        if is_valid:
            valid_rooms.append(room)  # ✅ FIX: room is already a dict, just append it
        else:
            rejected_reasons.append(f"❌ {room['room_name']}: {reason}")
    
    return valid_rooms, rejected_reasons