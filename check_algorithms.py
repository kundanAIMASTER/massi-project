import os
import sys

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from backend.algorithms import (
    insertion_sort, 
    binary_search, 
    linear_search,
    insertion_sort_count, 
    binary_search_count, 
    linear_search_count
)

def run_checks():
    print("Running algorithm checks...\n")

    # Case 1: insertion_sort on an empty list
    case_1 = "insertion_sort on an empty list leaves it empty and completes without error"
    empty_list = []
    try:
        insertion_sort(empty_list, "val")
        if empty_list == []:
            print(f"PASS: {case_1}")
        else:
            print(f"FAIL: {case_1} — expected [], got {empty_list}")
    except Exception as e:
        print(f"FAIL: {case_1} — raised exception {e}")

    # Case 2: insertion_sort on a single-element list
    case_2 = "insertion_sort on a single-element list leaves that element unchanged"
    single_element_list = [{"title": "Single Task", "val": 42}]
    try:
        insertion_sort(single_element_list, "val")
        if len(single_element_list) == 1 and single_element_list[0]["val"] == 42:
            print(f"PASS: {case_2}")
        else:
            print(f"FAIL: {case_2} — expected element unchanged, got {single_element_list}")
    except Exception as e:
        print(f"FAIL: {case_2} — raised exception {e}")

    # Case 3: binary_search finds value at first, middle, last
    case_3 = "binary_search correctly finds a value at the first index, the last index, and the middle"
    sorted_sample = [
        {"id": 1, "title": "A"},
        {"id": 2, "title": "B"},
        {"id": 3, "title": "C"},
        {"id": 4, "title": "D"},
        {"id": 5, "title": "E"}
    ]
    idx_first = binary_search(sorted_sample, "A", "title")
    idx_mid = binary_search(sorted_sample, "C", "title")
    idx_last = binary_search(sorted_sample, "E", "title")

    if idx_first == 0 and idx_mid == 2 and idx_last == 4:
        print(f"PASS: {case_3}")
    else:
        print(f"FAIL: {case_3} — expected (0, 2, 4), got ({idx_first}, {idx_mid}, {idx_last})")

    # Case 4: binary_search absent target
    case_4 = "binary_search correctly returns the not-found result when the target is absent"
    idx_absent = binary_search(sorted_sample, "Z", "title")
    if idx_absent == -1:
        print(f"PASS: {case_4}")
    else:
        print(f"FAIL: {case_4} — expected -1, got {idx_absent}")

    # Case 5: insertion_sort_count on hand-checkable list
    case_5 = "insertion_sort_count sorts list and returns plain int > 0"
    unsorted_hand = [{"val": 4}, {"val": 2}, {"val": 5}, {"val": 1}, {"val": 3}]
    comparisons = insertion_sort_count(unsorted_hand, "val")
    is_sorted = [item["val"] for item in unsorted_hand] == [1, 2, 3, 4, 5]
    is_int_gt_zero = type(comparisons) is int and comparisons > 0

    if is_sorted and is_int_gt_zero:
        print(f"PASS: {case_5}")
    else:
        print(f"FAIL: {case_5} — sorted={is_sorted}, comparisons={comparisons}")

    # Case 6: binary_search_count
    case_6 = "binary_search_count returns expected index and comparison_count int > 0"
    bs_result = binary_search_count(sorted_sample, "D", "title")
    if bs_result.get("index") == 3 and type(bs_result.get("comparison_count")) is int and bs_result.get("comparison_count") > 0:
        print(f"PASS: {case_6}")
    else:
        print(f"FAIL: {case_6} — expected index 3 with int > 0 count, got {bs_result}")

    # Case 7: linear_search_count for absent value
    case_7 = "linear_search_count for absent value returns -1 and count == len(records)"
    ls_result = linear_search_count(sorted_sample, "NON_EXISTENT", "title")
    if ls_result.get("index") == -1 and ls_result.get("comparison_count") == len(sorted_sample):
        print(f"PASS: {case_7}")
    else:
        print(f"FAIL: {case_7} — expected index -1 and count {len(sorted_sample)}, got {ls_result}")

    print("\nAll checks completed.")

if __name__ == "__main__":
    run_checks()
