# Requirements: Warehouse Manager PowerApps

**Defined:** 2025-01-18
**Core Value:** Demonstrate real PowerApps competency through complex business logic, proper data modeling, and polished UX

## v1 Requirements

Requirements for portfolio-ready release. Each maps to roadmap phases.

### Data Foundation

> **Note:** Pivoted from Dataverse to SharePoint Lists due to school M365 account restrictions. Core data modeling remains the same; calculated fields moved to app-side formulas.

- [x] **DATA-01**: SharePoint Workers list with Title (name), employee_id, age fields
- [x] **DATA-02**: SharePoint Warehouses list with Title (name), location, capacity, min_required fields
- [x] **DATA-03**: SharePoint Shifts list with clock_in, clock_out, expected_hours, notes
- [x] **DATA-04**: Lookup columns linking Shift → Worker and Shift → Warehouse
- [ ] **DATA-05**: App-side formula for shift duration (hours worked) — moved to dashboard/display layer
- [ ] **DATA-06**: App-side formula for overtime flag (duration > 8 hours) — moved to dashboard/display layer
- [x] **DATA-07**: SharePoint permissions for access control (simplified from Dataverse security roles)

### Dashboard

- [ ] **DASH-01**: Dashboard screen showing all warehouses with staffing status
- [ ] **DASH-02**: Color-coded status indicators (green ≥100%, yellow ≥50%, red <50% of min_required)
- [ ] **DASH-03**: Active shifts gallery showing who's clocked in where
- [ ] **DASH-04**: Live duration counter for active shifts
- [ ] **DASH-05**: Auto-refresh timer (60 second interval)
- [ ] **DASH-06**: Warehouse filter to show specific warehouse data

### Worker Management

- [ ] **WORK-01**: Worker browse screen with search by name or employee_id
- [ ] **WORK-02**: Worker detail screen showing worker info and shift history
- [ ] **WORK-03**: Add new worker form with validation
- [ ] **WORK-04**: Edit worker form
- [ ] **WORK-05**: Current status indicator (clocked in/out, current warehouse if active)

### Clock Operations

- [ ] **CLCK-01**: Clock in operation creating new Shift record
- [ ] **CLCK-02**: Clock out operation updating Shift with clock_out timestamp
- [ ] **CLCK-03**: Smart auto-assignment to most understaffed warehouse on clock in
- [ ] **CLCK-04**: Manual warehouse selection option when clocking in
- [ ] **CLCK-05**: Capacity validation preventing clock-in to full warehouses

### Transfers

- [ ] **TRAN-01**: Transfer active worker to different warehouse
- [ ] **TRAN-02**: Capacity validation on transfer destination
- [ ] **TRAN-03**: Transfer history tracking (create TransferLog table or use Shift notes)

### Warehouse View

- [ ] **WARE-01**: Warehouse browse screen showing all warehouses with status
- [ ] **WARE-02**: Warehouse detail screen with current workers and capacity info
- [ ] **WARE-03**: Bulk clock-out operation for all workers in a warehouse

### Overtime & Automation

- [ ] **AUTO-01**: Visual overtime warning indicator for shifts exceeding 8 hours
- [ ] **AUTO-02**: Power Automate flow triggering notification when worker exceeds 8 hours
- [ ] **AUTO-03**: Power Automate flow sending daily/weekly shift summary email

### UI & Polish

- [x] **UI-01**: Responsive design working on tablet and desktop
- [x] **UI-02**: Navigation on all screens with current-screen highlighting (implemented as gallery per screen due to Navigate() component limitation)
- [ ] **UI-03**: Loading state indicators during data operations
- [ ] **UI-04**: User-friendly error handling with clear messages

## v2 Requirements

Deferred to future release. Tracked but not in current roadmap.

### Advanced Features

- **ADV-01**: Reports screen with charts and analytics
- **ADV-02**: Power BI embedded dashboard
- **ADV-03**: Offline capability for warehouse floor use
- **ADV-04**: Barcode scanning for worker clock-in

### Admin Features

- **ADMN-01**: Warehouse CRUD (add/edit warehouses)
- **ADMN-02**: User management screen
- **ADMN-03**: Audit log viewing

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| Simulation mode | Demo data can be seeded manually; not a skill demonstration |
| Keyboard shortcuts | PowerApps is touch-first; not applicable |
| Dark mode | Nice-to-have but doesn't demonstrate core skills |
| CSV export | Can add later; not core to portfolio |
| Undo functionality | Complex state management; diminishing returns |
| Excel backend | SharePoint lists are acceptable; Excel tables lack relational features |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| DATA-01 | Phase 1 | Complete |
| DATA-02 | Phase 1 | Complete |
| DATA-03 | Phase 1 | Complete |
| DATA-04 | Phase 1 | Complete |
| DATA-05 | Phase 3 | Pending |
| DATA-06 | Phase 3 | Pending |
| DATA-07 | Phase 2 | Complete |
| UI-01 | Phase 2 | Complete |
| UI-02 | Phase 2 | Complete |
| DASH-01 | Phase 3 | Pending |
| DASH-02 | Phase 3 | Pending |
| DASH-03 | Phase 3 | Pending |
| DASH-04 | Phase 3 | Pending |
| DASH-05 | Phase 3 | Pending |
| DASH-06 | Phase 3 | Pending |
| WORK-01 | Phase 4 | Pending |
| WORK-02 | Phase 4 | Pending |
| WORK-03 | Phase 4 | Pending |
| WORK-04 | Phase 4 | Pending |
| WORK-05 | Phase 4 | Pending |
| WARE-01 | Phase 4 | Pending |
| WARE-02 | Phase 4 | Pending |
| CLCK-01 | Phase 5 | Pending |
| CLCK-02 | Phase 5 | Pending |
| CLCK-03 | Phase 5 | Pending |
| CLCK-04 | Phase 5 | Pending |
| CLCK-05 | Phase 5 | Pending |
| TRAN-01 | Phase 6 | Pending |
| TRAN-02 | Phase 6 | Pending |
| TRAN-03 | Phase 6 | Pending |
| WARE-03 | Phase 6 | Pending |
| AUTO-01 | Phase 7 | Pending |
| AUTO-02 | Phase 7 | Pending |
| AUTO-03 | Phase 7 | Pending |
| UI-03 | Phase 8 | Pending |
| UI-04 | Phase 8 | Pending |

**Coverage:**
- v1 requirements: 34 total
- Mapped to phases: 34
- Unmapped: 0 [OK]

---
*Requirements defined: 2025-01-18*
*Last updated: 2025-01-18 after initial definition*
