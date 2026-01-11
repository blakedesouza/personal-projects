"""
Seed script to populate the database with sample data.
Generates random workers with names and ages, plus sample warehouses.
"""

import random
from datetime import datetime, timedelta
from faker import Faker
from app import app, db
from models import Worker, Warehouse, Shift

fake = Faker()

# Warehouse data with min_required for staffing levels
WAREHOUSES = [
    {"name": "Warehouse A", "location": "Building 1, North Wing", "capacity": 150, "min_required": 40},
    {"name": "Warehouse B", "location": "Building 1, South Wing", "capacity": 120, "min_required": 35},
    {"name": "Warehouse C", "location": "Building 2, East Side", "capacity": 200, "min_required": 50},
    {"name": "Warehouse D", "location": "Building 2, West Side", "capacity": 100, "min_required": 25},
    {"name": "Warehouse E", "location": "Building 3, Main Floor", "capacity": 180, "min_required": 45},
    {"name": "Distribution Center", "location": "Building 4", "capacity": 250, "min_required": 60},
    {"name": "Cold Storage", "location": "Building 5", "capacity": 75, "min_required": 20},
    {"name": "Overflow Storage", "location": "Building 6", "capacity": 300, "min_required": 30},
]


def clear_database():
    """Clear all existing data."""
    print("Clearing existing data...")
    Shift.query.delete()
    Worker.query.delete()
    Warehouse.query.delete()
    db.session.commit()
    print("Database cleared.")


def seed_warehouses():
    """Create sample warehouses."""
    print("Creating warehouses...")
    for wh_data in WAREHOUSES:
        warehouse = Warehouse(
            name=wh_data["name"],
            location=wh_data["location"],
            capacity=wh_data["capacity"],
            min_required=wh_data["min_required"]
        )
        db.session.add(warehouse)
    db.session.commit()
    print(f"Created {len(WAREHOUSES)} warehouses.")


def seed_workers(count):
    """Create sample workers with random names and ages."""
    print(f"Creating {count} workers...")

    workers = []
    used_ids = set()

    for i in range(count):
        # Generate unique employee ID
        while True:
            emp_id = f"EMP{random.randint(10000, 99999)}"
            if emp_id not in used_ids:
                used_ids.add(emp_id)
                break

        # Generate random name and age
        first_name = fake.first_name()
        last_name = fake.last_name()
        full_name = f"{first_name} {last_name}"
        age = random.randint(18, 65)

        worker = Worker(
            name=full_name,
            employee_id=emp_id,
            age=age
        )
        workers.append(worker)

        # Batch insert every 500 records for performance
        if len(workers) >= 500:
            db.session.bulk_save_objects(workers)
            db.session.commit()
            print(f"  Inserted {i + 1} workers...")
            workers = []

    # Insert remaining workers
    if workers:
        db.session.bulk_save_objects(workers)
        db.session.commit()

    print(f"Created {count} workers.")


def get_best_warehouse_for_seed():
    """Find the warehouse that needs staff the most (same logic as app.py)."""
    warehouses = Warehouse.query.all()
    available = [w for w in warehouses if w.available_capacity > 0]

    if not available:
        return None

    def sort_key(w):
        status_priority = {'red': 0, 'yellow': 1, 'green': 2}
        return (status_priority.get(w.staffing_status, 2), w.staffing_percent)

    available.sort(key=sort_key)
    return available[0]


def seed_sample_shifts():
    """Create sample active shifts using auto-assign logic (optimized)."""
    print("Creating sample active shifts using auto-assign...")

    all_workers = Worker.query.all()
    random.shuffle(all_workers)

    warehouses = Warehouse.query.all()

    # Track assignments locally for speed (simulate auto-assign without DB hits)
    warehouse_counts = {w.id: 0 for w in warehouses}
    warehouse_map = {w.id: w for w in warehouses}

    def get_best_warehouse_local():
        """Local version that uses tracked counts."""
        available = []
        for w in warehouses:
            current = warehouse_counts[w.id]
            if current < w.capacity:
                # Calculate staffing percent locally
                pct = int((current / w.min_required) * 100) if w.min_required > 0 else 100
                if pct >= 100:
                    status = 'green'
                elif pct >= 50:
                    status = 'yellow'
                else:
                    status = 'red'
                available.append((w, status, pct))

        if not available:
            return None

        # Sort: red first, then yellow, then green, then by percent
        status_priority = {'red': 0, 'yellow': 1, 'green': 2}
        available.sort(key=lambda x: (status_priority[x[1]], x[2]))
        return available[0][0]

    # Clock in a random number of workers (30-60% of total)
    num_to_clock_in = int(len(all_workers) * random.uniform(0.3, 0.6))
    print(f"  Auto-assigning {num_to_clock_in} workers to warehouses...")

    shifts = []

    for i in range(num_to_clock_in):
        worker = all_workers[i]

        # Use auto-assign logic
        warehouse = get_best_warehouse_local()
        if not warehouse:
            print(f"  All warehouses full after {len(shifts)} assignments")
            break

        # Random clock-in time between 0.5-8 hours ago
        hours_ago = random.uniform(0.5, 8.0)
        clock_in_time = datetime.utcnow() - timedelta(hours=hours_ago)

        # Random expected hours (6-10 hour shifts)
        expected = random.choice([6.0, 7.0, 8.0, 8.0, 8.0, 9.0, 10.0])

        shift = Shift(
            worker_id=worker.id,
            warehouse_id=warehouse.id,
            clock_in=clock_in_time,
            expected_hours=expected
        )
        shifts.append(shift)
        warehouse_counts[warehouse.id] += 1  # Track locally

        # Progress indicator every 100 workers
        if len(shifts) % 100 == 0:
            print(f"    Assigned {len(shifts)} workers...")

    # Batch insert all shifts
    db.session.bulk_save_objects(shifts)
    db.session.commit()

    print(f"Created {len(shifts)} active shifts via auto-assign.")

    # Print staffing summary
    print("\nStaffing Summary (after auto-assign):")
    for warehouse in Warehouse.query.all():
        status = warehouse.staffing_status.upper()
        pct = warehouse.staffing_percent
        print(f"  {warehouse.name}: {warehouse.current_worker_count}/{warehouse.min_required} ({pct}% - {status})")


def main():
    """Run the seed script."""
    print("=" * 50)
    print("Seeding database...")
    print("=" * 50)

    # Random worker count between 300-1400
    worker_count = random.randint(300, 1400)

    with app.app_context():
        # Drop and recreate all tables (handles schema changes)
        db.drop_all()
        db.create_all()
        print("Database tables recreated.")

        # Seed data
        seed_warehouses()
        seed_workers(worker_count)
        seed_sample_shifts()

        # Print summary
        print("=" * 50)
        print("Seeding complete!")
        print(f"  Workers: {Worker.query.count()}")
        print(f"  Warehouses: {Warehouse.query.count()}")
        print(f"  Active Shifts: {Shift.query.filter_by(clock_out=None).count()}")
        print("=" * 50)


if __name__ == "__main__":
    main()
