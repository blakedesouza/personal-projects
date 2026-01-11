from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Worker(db.Model):
    __tablename__ = 'workers'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    employee_id = db.Column(db.String(20), unique=True, nullable=False)
    age = db.Column(db.Integer, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    shifts = db.relationship('Shift', backref='worker', lazy=True)

    def __repr__(self):
        return f'<Worker {self.employee_id}: {self.name}>'

    @property
    def is_clocked_in(self):
        active_shift = Shift.query.filter_by(
            worker_id=self.id,
            clock_out=None
        ).first()
        return active_shift is not None

    @property
    def current_shift(self):
        return Shift.query.filter_by(
            worker_id=self.id,
            clock_out=None
        ).first()


class Warehouse(db.Model):
    __tablename__ = 'warehouses'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200))
    capacity = db.Column(db.Integer, default=50)
    min_required = db.Column(db.Integer, default=10)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    shifts = db.relationship('Shift', backref='warehouse', lazy=True)

    def __repr__(self):
        return f'<Warehouse {self.name}>'

    @property
    def current_worker_count(self):
        return Shift.query.filter_by(
            warehouse_id=self.id,
            clock_out=None
        ).count()

    @property
    def available_capacity(self):
        return self.capacity - self.current_worker_count

    @property
    def staffing_percent(self):
        if self.min_required == 0:
            return 100
        return int((self.current_worker_count / self.min_required) * 100)

    @property
    def staffing_status(self):
        """Returns 'green', 'yellow', or 'red' based on staffing level."""
        percent = self.staffing_percent
        if percent >= 100:
            return 'green'
        elif percent >= 50:
            return 'yellow'
        else:
            return 'red'

    @property
    def staffing_needed(self):
        """Returns how many more workers needed to reach minimum."""
        diff = self.min_required - self.current_worker_count
        return max(0, diff)


class Shift(db.Model):
    __tablename__ = 'shifts'

    id = db.Column(db.Integer, primary_key=True)
    worker_id = db.Column(db.Integer, db.ForeignKey('workers.id'), nullable=False)
    warehouse_id = db.Column(db.Integer, db.ForeignKey('warehouses.id'), nullable=False)
    clock_in = db.Column(db.DateTime, default=datetime.utcnow)
    clock_out = db.Column(db.DateTime, nullable=True)
    expected_hours = db.Column(db.Float, default=8.0)
    notes = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f'<Shift {self.worker_id} @ {self.warehouse_id}>'

    @property
    def is_active(self):
        return self.clock_out is None

    @property
    def hours_worked(self):
        end_time = self.clock_out or datetime.utcnow()
        delta = end_time - self.clock_in
        return round(delta.total_seconds() / 3600, 2)

    @property
    def left_early(self):
        if self.clock_out is None:
            return False
        return self.hours_worked < self.expected_hours

    @property
    def early_by_hours(self):
        if not self.left_early:
            return 0
        return round(self.expected_hours - self.hours_worked, 2)
