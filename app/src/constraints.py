"""
constraints.py - Student A: Rule Definitions
Checks if a room satisfies a booking request
"""
import pandas as pd

# Working hours constants
WORKING_START = 9   # 9 AM
WORKING_END = 18    # 6 PM (18:00)

def _safe_get_hour(time_val):
    """Helper: Extracts hour from string or datetime.time object safely"""
    if hasattr(time_val, 'hour'):
        return time_val.hour
    return int(str(time_val).split(":")[0])

def check_working_hours(start_hour, duration):
    """Rule 0: Booking must be within working hours (9 AM - 6 PM)"""
    end_hour = start_hour + duration
    
    # Can't start before 9 AM
    if start_hour < WORKING_START:
        return False, f"Booking cannot start before {WORKING_START}:00 AM"
    
    # Can't end after 6 PM (18:00)
    if end_hour > WORKING_END:
        return False, f"Booking cannot extend past {WORKING_END}:00 (6 PM). Requested end: {end_hour}:00"
    
    # Can't start at or after 6 PM
    if start_hour >= WORKING_END:
        return False, f"Booking cannot start at or after {WORKING_END}:00 (closing time)"
    
    return True, None

def check_capacity(room, group_size):
    """Rule 1: Room must fit the group"""
    return room["capacity"] >= group_size

def check_features(room, required_features):
    """Rule 2: Room must have all required features"""
    if "Projector" in required_features and not room["projector"]:
        return False
    if "PCs" in required_features and not room["pcs"]:
        return False
    if "Lab Equipment" in required_features and not room["lab"]:
        return False
    return True

def check_time_overlap(bookings_df, room_id, day, start_hour, duration):
    """Rule 3: No double-booking (time overlap check)"""
    end_hour = start_hour + duration
    room_bookings = bookings_df[bookings_df["room_id"] == room_id]
    
    for _, booking in room_bookings.iterrows():
        if booking["day"] != day:
            continue
        
        b_start = _safe_get_hour(booking["start_time"])
        b_end = _safe_get_hour(booking["end_time"])
        
        # Check overlap
        if not (end_hour <= b_start or start_hour >= b_end):
            return True  # Overlap found
    return False  # No overlap

def validate_room(room, bookings_df, group_size, day, start_hour, duration, required_features):
    """
    Master validator: returns (is_valid: bool, rejection_reason: str or None)
    """
    reasons = []
    
    # 🔹 Rule 0: Check working hours (NEW!)
    is_valid_hours, hours_reason = check_working_hours(start_hour, duration)
    if not is_valid_hours:
        return False, hours_reason  # Immediately reject if outside working hours
    
    # Rule 1: Capacity
    if not check_capacity(room, group_size):
        reasons.append(f"Capacity too low ({room['capacity']} < {group_size})")
    
    # Rule 2: Features
    if not check_features(room, required_features):
        missing = []
        if "Projector" in required_features and not room["projector"]: missing.append("projector")
        if "PCs" in required_features and not room["pcs"]: missing.append("PCs")
        if "Lab Equipment" in required_features and not room["lab"]: missing.append("lab equipment")
        reasons.append(f"Missing: {', '.join(missing)}")
    
    # Rule 3: Time Overlap
    if check_time_overlap(bookings_df, room["room_id"], day, start_hour, duration):
        # Find the conflicting booking for a helpful message
        room_bookings = bookings_df[(bookings_df["room_id"] == room["room_id"]) & (bookings_df["day"] == day)]
        for _, b in room_bookings.iterrows():
            b_start = _safe_get_hour(b["start_time"])
            b_end = _safe_get_hour(b["end_time"])
            if not (start_hour + duration <= b_start or start_hour >= b_end):
                reasons.append(f"Booked {b_start}:00-{b_end}:00")
                break
    
    if reasons:
        return False, "; ".join(reasons)
    return True, None