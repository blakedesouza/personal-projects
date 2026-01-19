import os
import csv
import io
import random
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash, Response, session
from faker import Faker
from models import db, Worker, Warehouse, Shift

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///warehouse_manager.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

WAREHOUSES_DATA = [
    {"name": "Warehouse A", "location": "Building 1, North Wing", "capacity": 150, "min_required": 40},
    {"name": "Warehouse B", "location": "Building 1, South Wing", "capacity": 120, "min_required": 35},
    {"name": "Warehouse C", "location": "Building 2, East Side", "capacity": 200, "min_required": 50},
    {"name": "Warehouse D", "location": "Building 2, West Side", "capacity": 100, "min_required": 25},
    {"name": "Warehouse E", "location": "Building 3, Main Floor", "capacity": 180, "min_required": 45},
    {"name": "Distribution Center", "location": "Building 4", "capacity": 250, "min_required": 60},
    {"name": "Cold Storage", "location": "Building 5", "capacity": 75, "min_required": 20},
    {"name": "Overflow Storage", "location": "Building 6", "capacity": 300, "min_required": 30},
]

def auto_seed_if_empty():
    """Auto-seed demo data if database is empty (for cloud deployment)."""
    if Worker.query.count() == 0:
        print("Database empty, seeding demo data...")
        fake = Faker()

        # Create warehouses
        for wh_data in WAREHOUSES_DATA:
            warehouse = Warehouse(
                name=wh_data["name"],
                location=wh_data["location"],
                capacity=wh_data["capacity"],
                min_required=wh_data["min_required"]
            )
            db.session.add(warehouse)
        db.session.commit()

        # Create workers
        worker_count = random.randint(300, 600)
        workers = []
        used_ids = set()

        for _ in range(worker_count):
            while True:
                emp_id = f"EMP{random.randint(10000, 99999)}"
                if emp_id not in used_ids:
                    used_ids.add(emp_id)
                    break
            worker = Worker(
                name=f"{fake.first_name()} {fake.last_name()}",
                employee_id=emp_id,
                age=random.randint(18, 65)
            )
            workers.append(worker)

        db.session.bulk_save_objects(workers)
        db.session.commit()

        # Clock in some workers
        all_workers = Worker.query.all()
        random.shuffle(all_workers)
        warehouses = Warehouse.query.all()
        warehouse_counts = {w.id: 0 for w in warehouses}

        def get_best_wh():
            available = []
            for w in warehouses:
                current = warehouse_counts[w.id]
                if current < w.capacity:
                    pct = int((current / w.min_required) * 100) if w.min_required > 0 else 100
                    status = 'green' if pct >= 100 else ('yellow' if pct >= 50 else 'red')
                    available.append((w, status, pct))
            if not available:
                return None
            available.sort(key=lambda x: ({'red': 0, 'yellow': 1, 'green': 2}[x[1]], x[2]))
            return available[0][0]

        num_to_clock_in = int(len(all_workers) * random.uniform(0.3, 0.5))
        shifts = []

        for i in range(num_to_clock_in):
            warehouse = get_best_wh()
            if not warehouse:
                break
            hours_ago = random.uniform(0.5, 8.0)
            shift = Shift(
                worker_id=all_workers[i].id,
                warehouse_id=warehouse.id,
                clock_in=datetime.utcnow() - timedelta(hours=hours_ago),
                expected_hours=random.choice([6.0, 7.0, 8.0, 8.0, 8.0, 9.0, 10.0])
            )
            shifts.append(shift)
            warehouse_counts[warehouse.id] += 1

        db.session.bulk_save_objects(shifts)
        db.session.commit()
        print(f"Seeded {worker_count} workers, {len(shifts)} active shifts.")

with app.app_context():
    db.create_all()
    auto_seed_if_empty()


@app.route('/')
def dashboard():
    page = request.args.get('page', 1, type=int)
    per_page = 20
    warehouse_filter = request.args.get('warehouse', type=int)

    workers = Worker.query.all()
    warehouses = Warehouse.query.all()

    # Build active shifts query with optional warehouse filter
    shifts_query = Shift.query.filter_by(clock_out=None)
    if warehouse_filter:
        shifts_query = shifts_query.filter_by(warehouse_id=warehouse_filter)

    active_shifts = shifts_query.order_by(
        Shift.clock_in.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)

    total_active = Shift.query.filter_by(clock_out=None).count()
    filtered_count = shifts_query.count() if warehouse_filter else total_active

    recent_shifts = Shift.query.filter(
        Shift.clock_out.isnot(None)
    ).order_by(Shift.clock_out.desc()).limit(10).all()

    from datetime import date
    early_leaves_today = Shift.query.filter(
        Shift.clock_out.isnot(None),
        db.func.date(Shift.clock_out) == date.today()
    ).all()
    early_leaves_today = [s for s in early_leaves_today if s.left_early]

    return render_template('dashboard.html',
                           workers=workers,
                           warehouses=warehouses,
                           active_shifts=active_shifts,
                           total_active=total_active,
                           filtered_count=filtered_count,
                           warehouse_filter=warehouse_filter,
                           recent_shifts=recent_shifts,
                           early_leaves_today=early_leaves_today)


# ============ WORKER ROUTES ============

@app.route('/workers')
def list_workers():
    page = request.args.get('page', 1, type=int)
    per_page = 50
    search = request.args.get('search', '').strip()

    query = Worker.query

    if search:
        query = query.filter(
            (Worker.name.ilike(f'%{search}%')) |
            (Worker.employee_id.ilike(f'%{search}%'))
        )

    workers = query.order_by(Worker.name).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return render_template('workers.html', workers=workers, search=search)


@app.route('/workers/add', methods=['GET', 'POST'])
def add_worker():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        employee_id = request.form.get('employee_id', '').strip()
        age = request.form.get('age', '').strip()

        if not name or not employee_id:
            flash('Name and Employee ID are required.', 'error')
            return redirect(url_for('add_worker'))

        existing = Worker.query.filter_by(employee_id=employee_id).first()
        if existing:
            flash('Employee ID already exists.', 'error')
            return redirect(url_for('add_worker'))

        try:
            age = int(age) if age else None
        except ValueError:
            age = None

        worker = Worker(name=name, employee_id=employee_id, age=age)
        db.session.add(worker)
        db.session.commit()
        flash(f'Worker {name} added successfully.', 'success')
        return redirect(url_for('list_workers'))

    return render_template('add_worker.html')


@app.route('/workers/<int:worker_id>')
def view_worker(worker_id):
    worker = Worker.query.get_or_404(worker_id)
    shifts = Shift.query.filter_by(worker_id=worker_id).order_by(Shift.clock_in.desc()).all()
    return render_template('view_worker.html', worker=worker, shifts=shifts)


# ============ WAREHOUSE ROUTES ============

@app.route('/warehouses')
def list_warehouses():
    warehouses = Warehouse.query.order_by(Warehouse.name).all()
    return render_template('warehouses.html', warehouses=warehouses)


@app.route('/warehouses/add', methods=['GET', 'POST'])
def add_warehouse():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        location = request.form.get('location', '').strip()
        capacity = request.form.get('capacity', 50)

        if not name:
            flash('Warehouse name is required.', 'error')
            return redirect(url_for('add_warehouse'))

        try:
            capacity = int(capacity)
        except ValueError:
            capacity = 50

        warehouse = Warehouse(name=name, location=location, capacity=capacity)
        db.session.add(warehouse)
        db.session.commit()
        flash(f'Warehouse {name} added successfully.', 'success')
        return redirect(url_for('list_warehouses'))

    return render_template('add_warehouse.html')


@app.route('/warehouses/<int:warehouse_id>')
def view_warehouse(warehouse_id):
    warehouse = Warehouse.query.get_or_404(warehouse_id)
    active_shifts = Shift.query.filter_by(
        warehouse_id=warehouse_id,
        clock_out=None
    ).all()
    return render_template('view_warehouse.html',
                           warehouse=warehouse,
                           active_shifts=active_shifts)


# ============ SHIFT ROUTES ============

def get_best_warehouse():
    """Find the warehouse that needs staff the most."""
    warehouses = Warehouse.query.all()
    available = [w for w in warehouses if w.available_capacity > 0]

    if not available:
        return None

    # Sort by staffing status (red first, then yellow, then green) and then by staffing percent
    def sort_key(w):
        status_priority = {'red': 0, 'yellow': 1, 'green': 2}
        return (status_priority.get(w.staffing_status, 2), w.staffing_percent)

    available.sort(key=sort_key)
    return available[0]


@app.route('/clock-in', methods=['GET', 'POST'])
def clock_in():
    if request.method == 'POST':
        worker_id = request.form.get('worker_id')
        auto_assign = request.form.get('auto_assign') == 'on'
        warehouse_id = request.form.get('warehouse_id')
        expected_hours = request.form.get('expected_hours', 8.0)

        if not worker_id:
            flash('Worker is required.', 'error')
            return redirect(url_for('clock_in'))

        worker = Worker.query.get(worker_id)
        if not worker:
            flash('Invalid worker.', 'error')
            return redirect(url_for('clock_in'))

        if worker.is_clocked_in:
            flash(f'{worker.name} is already clocked in.', 'error')
            return redirect(url_for('clock_in'))

        # Auto-assign or manual warehouse selection
        if auto_assign:
            warehouse = get_best_warehouse()
            if not warehouse:
                flash('All warehouses are at full capacity.', 'error')
                return redirect(url_for('clock_in'))
        else:
            if not warehouse_id:
                flash('Warehouse is required when not using auto-assign.', 'error')
                return redirect(url_for('clock_in'))
            warehouse = Warehouse.query.get(warehouse_id)
            if not warehouse:
                flash('Invalid warehouse.', 'error')
                return redirect(url_for('clock_in'))
            if warehouse.available_capacity <= 0:
                flash(f'{warehouse.name} is at full capacity.', 'error')
                return redirect(url_for('clock_in'))

        try:
            expected_hours = float(expected_hours)
        except ValueError:
            expected_hours = 8.0

        shift = Shift(
            worker_id=worker.id,
            warehouse_id=warehouse.id,
            expected_hours=expected_hours
        )
        db.session.add(shift)
        db.session.commit()

        # Save for undo
        session['last_action'] = {
            'type': 'clock_in',
            'shift_id': shift.id,
            'worker_name': worker.name,
            'warehouse_name': warehouse.name
        }

        if auto_assign:
            flash(f'{worker.name} auto-assigned to {warehouse.name}.', 'success')
        else:
            flash(f'{worker.name} clocked in at {warehouse.name}.', 'success')
        return redirect(url_for('dashboard'))

    available_workers = [w for w in Worker.query.all() if not w.is_clocked_in]
    warehouses = Warehouse.query.all()
    return render_template('clock_in.html',
                           workers=available_workers,
                           warehouses=warehouses)


@app.route('/clock-out', methods=['GET', 'POST'])
def clock_out():
    if request.method == 'POST':
        shift_id = request.form.get('shift_id')
        notes = request.form.get('notes', '').strip()

        if not shift_id:
            flash('No shift selected.', 'error')
            return redirect(url_for('clock_out'))

        shift = Shift.query.get(shift_id)
        if not shift or not shift.is_active:
            flash('Invalid or already completed shift.', 'error')
            return redirect(url_for('clock_out'))

        worker_name = shift.worker.name
        warehouse_name = shift.warehouse.name
        shift.clock_out = datetime.utcnow()
        shift.notes = notes
        db.session.commit()

        # Save for undo
        session['last_action'] = {
            'type': 'clock_out',
            'shift_id': shift.id,
            'worker_name': worker_name,
            'warehouse_name': warehouse_name
        }

        msg = f'{worker_name} clocked out. Worked {shift.hours_worked} hours.'
        if shift.left_early:
            msg += f' (Left {shift.early_by_hours} hours early)'
            flash(msg, 'warning')
        else:
            flash(msg, 'success')

        return redirect(url_for('dashboard'))

    active_shifts = Shift.query.filter_by(clock_out=None).all()
    return render_template('clock_out.html', active_shifts=active_shifts)


@app.route('/transfer', methods=['GET', 'POST'])
def transfer_worker():
    if request.method == 'POST':
        shift_id = request.form.get('shift_id')
        new_warehouse_id = request.form.get('warehouse_id')

        if not shift_id or not new_warehouse_id:
            flash('Please select a worker and destination warehouse.', 'error')
            return redirect(url_for('transfer_worker'))

        shift = Shift.query.get(shift_id)
        new_warehouse = Warehouse.query.get(new_warehouse_id)

        if not shift or not shift.is_active:
            flash('Invalid or inactive shift.', 'error')
            return redirect(url_for('transfer_worker'))

        if not new_warehouse:
            flash('Invalid warehouse.', 'error')
            return redirect(url_for('transfer_worker'))

        if new_warehouse.id == shift.warehouse_id:
            flash('Worker is already at this warehouse.', 'error')
            return redirect(url_for('transfer_worker'))

        if new_warehouse.available_capacity <= 0:
            flash(f'{new_warehouse.name} is at full capacity.', 'error')
            return redirect(url_for('transfer_worker'))

        old_warehouse_id = shift.warehouse_id
        old_warehouse_name = shift.warehouse.name
        worker_name = shift.worker.name
        shift.warehouse_id = new_warehouse.id
        db.session.commit()

        # Save for undo
        session['last_action'] = {
            'type': 'transfer',
            'shift_id': shift.id,
            'worker_name': worker_name,
            'old_warehouse_id': old_warehouse_id,
            'old_warehouse_name': old_warehouse_name,
            'new_warehouse_name': new_warehouse.name
        }

        flash(f'{worker_name} transferred from {old_warehouse_name} to {new_warehouse.name}.', 'success')
        return redirect(url_for('dashboard'))

    active_shifts = Shift.query.filter_by(clock_out=None).order_by(Shift.warehouse_id).all()
    warehouses = Warehouse.query.all()
    return render_template('transfer.html', active_shifts=active_shifts, warehouses=warehouses)


@app.route('/bulk-clock-out', methods=['GET', 'POST'])
def bulk_clock_out():
    if request.method == 'POST':
        shift_ids = request.form.getlist('shift_ids')
        if not shift_ids:
            flash('No workers selected.', 'error')
            return redirect(url_for('bulk_clock_out'))

        count = 0
        for shift_id in shift_ids:
            shift = Shift.query.get(shift_id)
            if shift and shift.is_active:
                shift.clock_out = datetime.utcnow()
                count += 1

        db.session.commit()
        flash(f'Successfully clocked out {count} workers.', 'success')
        return redirect(url_for('dashboard'))

    active_shifts = Shift.query.filter_by(clock_out=None).order_by(
        Shift.warehouse_id, Shift.clock_in
    ).all()
    warehouses = Warehouse.query.all()
    return render_template('bulk_clock_out.html',
                           active_shifts=active_shifts,
                           warehouses=warehouses)


@app.route('/shifts')
def list_shifts():
    page = request.args.get('page', 1, type=int)
    shifts = Shift.query.order_by(Shift.clock_in.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    return render_template('shifts.html', shifts=shifts)


@app.route('/reports/early-leaves')
def early_leaves_report():
    shifts = Shift.query.filter(Shift.clock_out.isnot(None)).order_by(
        Shift.clock_out.desc()
    ).all()
    early_shifts = [s for s in shifts if s.left_early]
    return render_template('early_leaves.html', shifts=early_shifts)


# ============ EXPORT ROUTES ============

@app.route('/export/workers')
def export_workers():
    workers = Worker.query.order_by(Worker.name).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Employee ID', 'Name', 'Age', 'Currently Clocked In', 'Current Warehouse'])

    for w in workers:
        current_wh = w.current_shift.warehouse.name if w.current_shift else ''
        writer.writerow([w.id, w.employee_id, w.name, w.age or '', 'Yes' if w.is_clocked_in else 'No', current_wh])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=workers.csv'}
    )


@app.route('/export/shifts')
def export_shifts():
    include = request.args.get('include', 'all')

    if include == 'active':
        shifts = Shift.query.filter_by(clock_out=None).order_by(Shift.clock_in.desc()).all()
        filename = 'active_shifts.csv'
    elif include == 'completed':
        shifts = Shift.query.filter(Shift.clock_out.isnot(None)).order_by(Shift.clock_out.desc()).all()
        filename = 'completed_shifts.csv'
    else:
        shifts = Shift.query.order_by(Shift.clock_in.desc()).all()
        filename = 'all_shifts.csv'

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Shift ID', 'Worker Name', 'Employee ID', 'Warehouse', 'Clock In', 'Clock Out',
                     'Hours Worked', 'Expected Hours', 'Left Early', 'Notes'])

    for s in shifts:
        writer.writerow([
            s.id,
            s.worker.name,
            s.worker.employee_id,
            s.warehouse.name,
            s.clock_in.strftime('%Y-%m-%d %H:%M'),
            s.clock_out.strftime('%Y-%m-%d %H:%M') if s.clock_out else 'Active',
            s.hours_worked,
            s.expected_hours,
            'Yes' if s.left_early else 'No',
            s.notes or ''
        ])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename={filename}'}
    )


# ============ UNDO ============

@app.route('/undo', methods=['POST'])
def undo_action():
    last = session.get('last_action')

    if not last:
        flash('Nothing to undo.', 'error')
        return redirect(url_for('dashboard'))

    action_type = last.get('type')
    shift_id = last.get('shift_id')
    shift = Shift.query.get(shift_id)

    if not shift:
        flash('Cannot undo - shift no longer exists.', 'error')
        session.pop('last_action', None)
        return redirect(url_for('dashboard'))

    if action_type == 'clock_in':
        # Undo clock in = delete the shift
        worker_name = last.get('worker_name')
        db.session.delete(shift)
        db.session.commit()
        flash(f'Undone: {worker_name} clock-in removed.', 'success')

    elif action_type == 'clock_out':
        # Undo clock out = set clock_out to None
        worker_name = last.get('worker_name')
        shift.clock_out = None
        shift.notes = None
        db.session.commit()
        flash(f'Undone: {worker_name} is now clocked back in.', 'success')

    elif action_type == 'transfer':
        # Undo transfer = revert to old warehouse
        worker_name = last.get('worker_name')
        old_wh_id = last.get('old_warehouse_id')
        old_wh_name = last.get('old_warehouse_name')
        shift.warehouse_id = old_wh_id
        db.session.commit()
        flash(f'Undone: {worker_name} moved back to {old_wh_name}.', 'success')

    else:
        flash('Unknown action type.', 'error')

    session.pop('last_action', None)
    return redirect(url_for('dashboard'))


@app.route('/api/last-action')
def get_last_action():
    last = session.get('last_action')
    if last:
        return {'has_action': True, 'action': last}
    return {'has_action': False}


# ============ SIMULATION API ============

@app.route('/api/simulate-clock-in', methods=['POST'])
def simulate_clock_in():
    """Clock in a random available worker using auto-assign."""
    # Find available workers (not clocked in)
    available_workers = [w for w in Worker.query.all() if not w.is_clocked_in]

    if not available_workers:
        return {'success': False, 'message': 'No available workers'}

    # Get best warehouse
    warehouse = get_best_warehouse()
    if not warehouse:
        return {'success': False, 'message': 'All warehouses full'}

    # Pick random worker and clock them in
    worker = random.choice(available_workers)
    expected_hours = random.choice([6.0, 7.0, 8.0, 8.0, 8.0, 9.0, 10.0])

    shift = Shift(
        worker_id=worker.id,
        warehouse_id=warehouse.id,
        expected_hours=expected_hours
    )
    db.session.add(shift)
    db.session.commit()

    return {
        'success': True,
        'worker': worker.name,
        'warehouse': warehouse.name,
        'warehouse_id': warehouse.id,
        'staffing_status': warehouse.staffing_status,
        'staffing_percent': warehouse.staffing_percent,
        'current_count': warehouse.current_worker_count,
        'min_required': warehouse.min_required
    }


@app.route('/api/warehouse-status')
def warehouse_status():
    """Get current warehouse staffing status."""
    warehouses = Warehouse.query.all()

    # Get recent active shifts (last 20)
    active_shifts = Shift.query.filter_by(clock_out=None).order_by(
        Shift.clock_in.desc()
    ).limit(20).all()

    return {
        'warehouses': [{
            'id': w.id,
            'name': w.name,
            'current_count': w.current_worker_count,
            'min_required': w.min_required,
            'capacity': w.capacity,
            'staffing_status': w.staffing_status,
            'staffing_percent': w.staffing_percent,
            'available_capacity': w.available_capacity
        } for w in warehouses],
        'active_shifts': [{
            'id': s.id,
            'worker_id': s.worker.id,
            'worker_name': s.worker.name,
            'warehouse_id': s.warehouse.id,
            'warehouse_name': s.warehouse.name,
            'clock_in': s.clock_in.strftime('%H:%M'),
            'clock_in_iso': s.clock_in.isoformat(),
            'hours_worked': s.hours_worked,
            'expected_hours': s.expected_hours
        } for s in active_shifts],
        'total_active': Shift.query.filter_by(clock_out=None).count(),
        'available_workers': len([w for w in Worker.query.all() if not w.is_clocked_in])
    }


# ============ ADMIN / SEED ROUTES ============

@app.route('/admin/reseed', methods=['GET', 'POST'])
def reseed_database():
    if request.method == 'POST':
        fake = Faker()

        # Clear all data
        Shift.query.delete()
        Worker.query.delete()
        Warehouse.query.delete()
        db.session.commit()

        # Create warehouses
        for wh_data in WAREHOUSES_DATA:
            warehouse = Warehouse(
                name=wh_data["name"],
                location=wh_data["location"],
                capacity=wh_data["capacity"],
                min_required=wh_data["min_required"]
            )
            db.session.add(warehouse)
        db.session.commit()

        # Create workers (300-1400 random)
        worker_count = random.randint(300, 1400)
        workers = []
        used_ids = set()

        for _ in range(worker_count):
            while True:
                emp_id = f"EMP{random.randint(10000, 99999)}"
                if emp_id not in used_ids:
                    used_ids.add(emp_id)
                    break

            worker = Worker(
                name=f"{fake.first_name()} {fake.last_name()}",
                employee_id=emp_id,
                age=random.randint(18, 65)
            )
            workers.append(worker)

        db.session.bulk_save_objects(workers)
        db.session.commit()

        # Auto-assign workers to warehouses
        all_workers = Worker.query.all()
        random.shuffle(all_workers)
        warehouses = Warehouse.query.all()

        warehouse_counts = {w.id: 0 for w in warehouses}

        def get_best_wh():
            available = []
            for w in warehouses:
                current = warehouse_counts[w.id]
                if current < w.capacity:
                    pct = int((current / w.min_required) * 100) if w.min_required > 0 else 100
                    status = 'green' if pct >= 100 else ('yellow' if pct >= 50 else 'red')
                    available.append((w, status, pct))
            if not available:
                return None
            available.sort(key=lambda x: ({'red': 0, 'yellow': 1, 'green': 2}[x[1]], x[2]))
            return available[0][0]

        num_to_clock_in = int(len(all_workers) * random.uniform(0.3, 0.6))
        shifts = []

        for i in range(num_to_clock_in):
            warehouse = get_best_wh()
            if not warehouse:
                break

            hours_ago = random.uniform(0.5, 8.0)
            shift = Shift(
                worker_id=all_workers[i].id,
                warehouse_id=warehouse.id,
                clock_in=datetime.utcnow() - timedelta(hours=hours_ago),
                expected_hours=random.choice([6.0, 7.0, 8.0, 8.0, 8.0, 9.0, 10.0])
            )
            shifts.append(shift)
            warehouse_counts[warehouse.id] += 1

        db.session.bulk_save_objects(shifts)
        db.session.commit()

        flash(f'Database reseeded: {worker_count} workers, {len(shifts)} active shifts.', 'success')
        return redirect(url_for('dashboard'))

    return render_template('reseed.html')


if __name__ == '__main__':
    app.run(debug=True, port=5000)
