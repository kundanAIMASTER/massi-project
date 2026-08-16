def insertion_sort(records, key):
    """Sorts a list of dictionaries in-place by key."""
    for i in range(1, len(records)):
        current = records[i]
        val = current[key]
        j = i - 1
        
        while j >= 0 and records[j][key] > val:
            records[j + 1] = records[j]
            j -= 1
            
        records[j + 1] = current
    return

def binary_search(sorted_records, target_value, key):
    """Searches for target_value in a sorted list of records, returns index or -1."""
    low = 0
    high = len(sorted_records) - 1
    
    while low <= high:
        mid = (low + high) // 2
        mid_val = sorted_records[mid][key]
        
        if mid_val == target_value:
            return mid
        elif mid_val < target_value:
            low = mid + 1
        else:
            high = mid - 1
            
    return -1

def linear_search(records, target_value, key):
    """Sequential scan for target_value, returns first matching index or -1."""
    for index in range(len(records)):
        if records[index][key] == target_value:
            return index
    return -1


# Comparison counting helpers for benchmarking

def insertion_sort_count(records, key):
    comparisons = 0
    for i in range(1, len(records)):
        current = records[i]
        val = current[key]
        j = i - 1
        
        while j >= 0:
            comparisons += 1
            if records[j][key] > val:
                records[j + 1] = records[j]
                j -= 1
            else:
                break
                
        records[j + 1] = current
    return comparisons

def binary_search_count(sorted_records, target_value, key):
    comparisons = 0
    low = 0
    high = len(sorted_records) - 1
    
    while low <= high:
        mid = (low + high) // 2
        mid_val = sorted_records[mid][key]
        
        comparisons += 1
        if mid_val == target_value:
            return {"index": mid, "comparison_count": comparisons}
            
        comparisons += 1
        if mid_val < target_value:
            low = mid + 1
        else:
            high = mid - 1
            
    return {"index": -1, "comparison_count": comparisons}

def linear_search_count(records, target_value, key):
    comparisons = 0
    for index in range(len(records)):
        comparisons += 1
        if records[index][key] == target_value:
            return {"index": index, "comparison_count": comparisons}
    return {"index": -1, "comparison_count": comparisons}
