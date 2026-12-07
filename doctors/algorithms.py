"""Basic algorithms used by the appointment system."""


                                        
def linear_search_doctors(doctors, keyword):
    """Check every doctor one by one. O(n)."""
    keyword = keyword.lower()
    results = []
    for doctor in doctors:
        if keyword in doctor.full_name.lower() or keyword in doctor.specialization.lower():
            results.append(doctor)
    return results


                                     
def merge_sort(items, key=lambda x: x):
    """Split in half, sort each half, merge them back. O(n log n)."""
    if len(items) <= 1:
        return items

    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)

    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


                                        
def is_slot_free(booked, start, end):
    """
    `booked` is a list of (start, end) times SORTED by start time.
    Binary search finds where the new slot would go, then only the
    neighbour before and the neighbour after can overlap it. O(log n).
    """
    low, high = 0, len(booked)
    while low < high:                                                                  
        mid = (low + high) // 2
        if booked[mid][0] < start:
            low = mid + 1
        else:
            high = mid
    pos = low

    if pos > 0 and booked[pos - 1][1] > start:                                            
        return False
    if pos < len(booked) and booked[pos][0] < end:                                     
        return False
    return True