# Roadmap: Warehouse Manager PowerApps

## Overview

This roadmap transforms a Flask-based warehouse management system into a PowerApps Canvas App portfolio piece. The journey progresses from Dataverse data foundation through UI scaffolding, core screens, clock operations, transfers, automation, and final polish. Each phase delivers verifiable capability, building toward a complete demonstration of Power Platform competency.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

- [x] **Phase 1: Data Foundation** - SharePoint lists, relationships, and lookup columns
- [x] **Phase 2: UI Foundation** - Responsive layout template and reusable navigation component
- [x] **Phase 3: Dashboard** - Real-time warehouse staffing overview with color-coded status
- [ ] **Phase 4: Entity Management** - Worker and warehouse browse/detail/edit screens
- [ ] **Phase 5: Clock Operations** - Clock in/out with smart auto-assignment and capacity validation
- [ ] **Phase 6: Transfers & Bulk Operations** - Worker transfers and bulk clock-out
- [ ] **Phase 7: Automation** - Power Automate flows for overtime alerts and summaries
- [ ] **Phase 8: Polish** - Loading states, error handling, and final UI refinements

## Phase Details

### Phase 1: Data Foundation
**Goal**: Establish the Dataverse data model that all app features depend on
**Depends on**: Nothing (first phase)
**Requirements**: DATA-01, DATA-02, DATA-03, DATA-04, DATA-05, DATA-06, DATA-07
**Success Criteria** (what must be TRUE):
  1. User can view Worker, Warehouse, and Shift tables in Dataverse with all specified columns present
  2. User can create a Shift record and see it automatically linked to existing Worker and Warehouse records via lookups
  3. User can view a Shift's calculated duration field showing hours worked (when clock_out is set)
  4. User can view overtime flag automatically computed as true when shift duration exceeds 8 hours
  5. Manager role user has full CRUD access; Worker role user has read-only access to warehouses
**Plans**: 3 plans

Plans:
- [ ] 01-01-PLAN.md - Environment setup, publisher, and solution creation
- [ ] 01-02-PLAN.md - Worker, Warehouse, and Shift tables with lookup relationships
- [ ] 01-03-PLAN.md - Formula columns (duration, overtime) and security roles

### Phase 2: UI Foundation
**Goal**: Establish responsive design patterns and navigation that all screens will inherit
**Depends on**: Phase 1
**Requirements**: UI-01, UI-02, DATA-07
**Success Criteria** (what must be TRUE):
  1. App layout adjusts properly when viewed on tablet (1024px) and desktop (1920px) screen sizes
  2. Navigation menu component appears on every screen and highlights the current screen
  3. User can tap any navigation item and navigate to that screen without layout breaking
**Plans**: 3 plans

Plans:
- [x] 02-01-PLAN.md - Canvas app creation, responsive settings, and template screen layout
- [x] 02-02-PLAN.md - Reusable navigation component with screen highlighting
- [x] 02-03-PLAN.md - SharePoint custom permissions for app-only access

### Phase 3: Dashboard
**Goal**: Provide real-time visibility into warehouse staffing levels at a glance
**Depends on**: Phase 2
**Requirements**: DASH-01, DASH-02, DASH-03, DASH-04, DASH-05, DASH-06, DATA-05, DATA-06
**Success Criteria** (what must be TRUE):
  1. User sees all warehouses displayed with staffing count and capacity on dashboard load
  2. User sees green/yellow/red status indicator matching staffing percentage (green >=100%, yellow >=50%, red <50% of min_required)
  3. User sees list of all currently clocked-in workers with their warehouse assignments
  4. User sees live duration counter updating for active shifts (showing hours:minutes since clock-in)
  5. Dashboard data refreshes automatically every 60 seconds without user interaction
  6. User can filter dashboard to show only a specific warehouse's data
**Plans**: 2 plans

Plans:
- [x] 03-01-PLAN.md - Timers, warehouse filter, and warehouse staffing gallery
- [x] 03-02-PLAN.md - Active shifts gallery with duration counters and verification

### Phase 4: Entity Management
**Goal**: Enable full worker and warehouse browsing, viewing, and worker editing capabilities
**Depends on**: Phase 3
**Requirements**: WORK-01, WORK-02, WORK-03, WORK-04, WORK-05, WARE-01, WARE-02
**Success Criteria** (what must be TRUE):
  1. User can browse all workers in a searchable list (search by name or employee_id returns matching results)
  2. User can tap a worker to see their details including personal info and complete shift history
  3. User can add a new worker with validated form fields and see them appear in the worker list
  4. User can edit an existing worker's information and see changes persist after saving
  5. User can see each worker's current status indicator showing clocked-in/out and current warehouse if active
  6. User can browse all warehouses with current staffing count, capacity, and status visible
  7. User can tap a warehouse to see detailed view with list of currently assigned workers
**Plans**: 3 plans

Plans:
- [ ] 04-01-PLAN.md - Worker browse screen with search and worker detail screen with shift history
- [ ] 04-02-PLAN.md - Worker add/edit form with validation
- [ ] 04-03-PLAN.md - Warehouse browse and detail screens with current workers

### Phase 5: Clock Operations
**Goal**: Enable workers to clock in (with smart assignment) and clock out with proper business logic
**Depends on**: Phase 4
**Requirements**: CLCK-01, CLCK-02, CLCK-03, CLCK-04, CLCK-05
**Success Criteria** (what must be TRUE):
  1. User can clock in a worker and see a new Shift record created with current timestamp
  2. User can clock out an active worker and see their Shift record updated with clock_out timestamp
  3. User can clock in without selecting a warehouse and system assigns to most understaffed location (red > yellow > green priority)
  4. User can manually select a specific warehouse when clocking in instead of auto-assignment
  5. User receives error message when attempting to clock into a warehouse at full capacity
**Plans**: TBD

Plans:
- [ ] 05-01: TBD

### Phase 6: Transfers & Bulk Operations
**Goal**: Enable mid-shift warehouse transfers and efficient bulk clock-out operations
**Depends on**: Phase 5
**Requirements**: TRAN-01, TRAN-02, TRAN-03, WARE-03
**Success Criteria** (what must be TRUE):
  1. User can transfer a currently clocked-in worker to a different warehouse
  2. User receives error message when attempting to transfer to a warehouse at full capacity
  3. User can view transfer history showing when workers moved between warehouses
  4. User can bulk clock-out all workers in a warehouse with a single action
**Plans**: TBD

Plans:
- [ ] 06-01: TBD

### Phase 7: Automation
**Goal**: Demonstrate Power Automate integration with proactive overtime alerts and summaries
**Depends on**: Phase 6
**Requirements**: AUTO-01, AUTO-02, AUTO-03
**Success Criteria** (what must be TRUE):
  1. User sees visual overtime warning indicator on any shift exceeding 8 hours in dashboard and shift lists
  2. User (manager) receives automated notification when a worker's shift exceeds 8 hours
  3. User (manager) receives automated daily or weekly email summarizing shift activity
**Plans**: TBD

Plans:
- [ ] 07-01: TBD

### Phase 8: Polish
**Goal**: Add professional-grade UX polish that differentiates this from basic CRUD apps
**Depends on**: Phase 7
**Requirements**: UI-03, UI-04
**Success Criteria** (what must be TRUE):
  1. User sees loading indicator during all data operations (save, delete, refresh)
  2. User sees clear, friendly error messages when operations fail (not technical Power Fx errors)
  3. App feels responsive and professional with no jarring transitions or broken layouts
**Plans**: TBD

Plans:
- [ ] 08-01: TBD

## Progress

**Execution Order:**
Phases execute in numeric order: 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 7 -> 8

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Data Foundation | N/A | Complete | 2025-01-18 |
| 2. UI Foundation | 3/3 | Complete | 2025-01-18 |
| 3. Dashboard | 2/2 | Complete | 2025-01-19 |
| 4. Entity Management | 0/3 | Not started | - |
| 5. Clock Operations | 0/? | Not started | - |
| 6. Transfers & Bulk Ops | 0/? | Not started | - |
| 7. Automation | 0/? | Not started | - |
| 8. Polish | 0/? | Not started | - |

---
*Roadmap created: 2025-01-18*
*Last updated: 2025-01-19*
