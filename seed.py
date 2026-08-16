import json
import random
import copy
from sqlalchemy.orm import Session
from backend.database import SessionLocal, engine, Base
from backend.models import User, Project, Task
from backend.algorithms import (
    insertion_sort_count, 
    binary_search_count, 
    linear_search_count
)

def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    user = db.query(User).filter(User.email == "ops.lead@blinkit.com").first()
    if not user:
        user = User(email="ops.lead@blinkit.com")
        db.add(user)
        db.commit()
        db.refresh(user)
        
    project = db.query(Project).filter(Project.owner_id == user.id).first()
    if not project:
        project = Project(owner_id=user.id)
        db.add(project)
        db.commit()
        db.refresh(project)
        
    existing_count = db.query(Task).count()
    if existing_count < 15:
        sample_tasks = [
            ("Inspect freezer temperature telemetry sensors", "high", "today"),
            ("Restock barcode scanner battery backups", "medium", "tomorrow"),
            ("Audit dark-store dispatch conveyor belts", "high", "next friday"),
            ("Calibrate weighing scale pod 4", "medium", "next monday"),
            ("Update firmware on picking handheld tablets", "low", "next week"),
            ("Review weekly order dispatch SLA latency", "high", "today"),
            ("Organize shelf racks aisle 3B", "low", None),
            ("Clean cooling fan air intake filters", "medium", "wednesday"),
            ("Replace thermal receipt printer roll at packing station", "low", None),
            ("Verify battery health of emergency UPS backup", "high", "tomorrow"),
            ("Install firmware patch 2.4 on packing scanners", "medium", "next thursday"),
            ("Conduct morning safety walk in cold storage unit", "high", "today"),
            ("Sync inventory log database with central ERP", "medium", "next week"),
            ("Replace damaged rubber wheel on dispatch cart 12", "low", None),
            ("Test emergency stop button on main sorting loop", "high", "today")
        ]
        
        for title, priority, due_date in sample_tasks:
            task = Task(
                title=title,
                priority=priority,
                due_date=due_date,
                project_id=project.id
            )
            db.add(task)
        db.commit()
        print(f"Seeded {len(sample_tasks)} initial tasks.")
    else:
        print(f"Database already has {existing_count} tasks.")

    db.close()

def generate_benchmark_dataset(size: int):
    priorities = ["low", "medium", "high"]
    due_dates = ["today", "tomorrow", "next monday", "next friday", "next week", None]
    prefixes = [
        "Audit cold storage pod", "Replace barcode scanner", "Calibrate scale",
        "Inspect dispatch conveyor", "Update handheld tablet", "Restock packing bags",
        "Check battery level", "Verify safety sensor", "Clean sorting roller", "Review SLA log"
    ]

    records = []
    rng = random.Random(42)
    for i in range(size):
        prefix = rng.choice(prefixes)
        records.append({
            "id": i + 1,
            "title": f"{prefix} #{i + 1:04d} - area {rng.randint(1, 99)}",
            "priority": rng.choice(priorities),
            "due_date": rng.choice(due_dates),
            "project_id": 1
        })
    return records

def run_benchmarks():
    sizes = [10, 500, 3000]
    results = {}

    print("Running sorting and search comparison benchmarks...")

    for size in sizes:
        dataset = generate_benchmark_dataset(size)
        target_title = dataset[-1]["title"]

        # Linear search count
        ls_copy = copy.deepcopy(dataset)
        ls_res = linear_search_count(ls_copy, target_title, "title")

        # Insertion sort count
        is_copy = copy.deepcopy(dataset)
        is_comparisons = insertion_sort_count(is_copy, "title")

        # Binary search count on sorted data
        bs_res = binary_search_count(is_copy, target_title, "title")

        results[str(size)] = {
            "size": size,
            "linear_search_comparisons": ls_res["comparison_count"],
            "insertion_sort_comparisons": is_comparisons,
            "binary_search_comparisons": bs_res["comparison_count"]
        }

        print(f"\nSize {size}:")
        print(f"  Linear search comparisons: {ls_res['comparison_count']}")
        print(f"  Insertion sort comparisons: {is_comparisons}")
        print(f"  Binary search comparisons: {bs_res['comparison_count']}")

    with open("benchmark_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4)
    print("\nSaved benchmark results to benchmark_results.json")
    return results

if __name__ == "__main__":
    seed_database()
    run_benchmarks()
