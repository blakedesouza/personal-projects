# Warehouse Manager (PowerApps)

## What This Is

A PowerApps recreation of an existing Flask-based warehouse management system, built as a portfolio piece to demonstrate Power Platform competency for a job application. Manages warehouse operations, worker shifts, and real-time staffing levels with complex business logic.

## Core Value

Demonstrate that you can build real business applications in PowerApps — not just forms, but complex logic, proper data modeling, and polished UX that would impress in an interview.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Dataverse data model with Worker, Warehouse, Shift tables and proper relationships
- [ ] Real-time dashboard showing warehouse staffing status (color-coded: green/yellow/red)
- [ ] Worker clock-in with smart auto-assignment to understaffed warehouses
- [ ] Worker clock-out with shift duration tracking
- [ ] Transfer workers between warehouses with capacity validation
- [ ] Overtime warnings (8+ hours)
- [ ] Bulk clock-out operations
- [ ] Worker management (add, view, search)
- [ ] Warehouse management (view capacity, staffing levels)
- [ ] Responsive design (tablet + desktop)
- [ ] Power Automate flow for overtime alerts or shift summaries

### Out of Scope

- Simulation mode — demo data can be seeded manually, no need for live simulation
- Keyboard shortcuts — PowerApps is touch-first, not applicable
- Dark mode — nice-to-have, not a skill demonstration priority
- CSV export — can be added later, not core to demonstrating competency
- Undo functionality — complex state management, diminishing returns for portfolio

## Context

**Source application:** Flask/SQLAlchemy web app with SQLite database. Features real-time dashboard, worker/shift/warehouse management, auto-assignment algorithm, and various operational tools.

**Original data model:**
- Worker (id, name, employee_id, age)
- Warehouse (id, name, location, capacity, min_required)
- Shift (worker_id, warehouse_id, clock_in, clock_out, expected_hours, notes)

**Key business logic to recreate:**
- Staffing status calculation: green (≥100% of min_required), yellow (≥50%), red (<50%)
- Auto-assignment: prioritize warehouses by staffing need (red → yellow → green)
- Capacity enforcement: prevent assignments exceeding warehouse capacity
- Overtime detection: flag shifts exceeding 8 hours

**Target environment:** Power Apps with Dataverse (via school Microsoft 365 account)

## Constraints

- **Platform**: Power Apps Canvas App with Dataverse — demonstrates enterprise-grade approach
- **License**: School Microsoft 365 account — may have some premium connector limitations
- **Purpose**: Portfolio piece — prioritize demonstrating skills over production-readiness

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Canvas App (not Model-driven) | Custom dashboard UX is the centerpiece; model-driven would limit design control | — Pending |
| Dataverse (not SharePoint) | Shows proper enterprise data modeling; relationships, calculated fields | — Pending |
| Include Power Automate | Demonstrates broader Power Platform knowledge beyond just apps | — Pending |

---
*Last updated: 2025-01-18 after initialization*
