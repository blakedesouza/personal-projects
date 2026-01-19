# Technology Stack: PowerApps Warehouse Management

**Project:** Warehouse Manager PowerApps
**Researched:** 2026-01-18
**Overall Confidence:** HIGH

## Executive Summary

For a portfolio-quality PowerApps Canvas App demonstrating real business logic, use a Dataverse-native architecture with strategic Power Automate flows for complex calculations. The 2025 Power Platform best practices heavily emphasize:

1. **App.Formulas over OnStart** for better performance
2. **Dataverse views** for server-side filtering and reusable queries
3. **Formula columns** (Power Fx in Dataverse) replacing legacy calculated columns
4. **Lookup relationships** over choice columns for scalable data
5. **Timer-based refresh** for dashboard real-time feel (not true real-time)

---

## Recommended Stack

### Core Platform

| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|------------|
| PowerApps Canvas App | Current | Main application UI | Full control over layout, demonstrates Power Fx competency | HIGH |
| Microsoft Dataverse | Current | Data storage and business rules | Direct connection (no connector overhead), built-in security, relationship support, formula columns | HIGH |
| Power Automate | Current | Complex business logic, scheduled tasks | Handles logic too complex for Power Fx, overtime calculations, auto-assignment algorithms | HIGH |

### Dataverse Table Design

| Table | Purpose | Key Columns | Relationships |
|-------|---------|-------------|---------------|
| **Worker** | Employee records | Name, Status (Choice), CurrentWarehouse (Lookup) | 1:N to Shift, 1:N to Transfer |
| **Warehouse** | Location master | Name, Capacity, MinStaff, CurrentStaff (Rollup) | 1:N to Worker, 1:N to Shift |
| **Shift** | Clock in/out records | Worker (Lookup), Warehouse (Lookup), ClockIn, ClockOut, Duration (Formula) | N:1 to Worker, N:1 to Warehouse |
| **Transfer** | Movement history | Worker (Lookup), FromWarehouse (Lookup), ToWarehouse (Lookup), TransferDate | N:1 to Worker, N:1 to Warehouse (x2) |

**Rationale:** Lookup columns enable cascading behaviors and provide navigational properties in Power Fx. Choice columns should only be used for truly static, small lists (like Status: Active/Inactive).

### Dataverse Column Types to Use

| Column Type | Use Case | Example | Confidence |
|-------------|----------|---------|------------|
| **Formula Column** | Real-time calculations from row data | Shift Duration = DateDiff(ClockIn, ClockOut, TimeUnit.Hours) | HIGH |
| **Rollup Column** | Aggregations from child records | Warehouse.CurrentStaff = Count of Active Workers | MEDIUM |
| **Lookup** | Relationships, foreign keys | Worker.CurrentWarehouse | HIGH |
| **Choice (Local)** | Small, fixed lists | Worker.Status (Active/Inactive/OnLeave) | HIGH |
| **Date/Time** | Timestamps | Shift.ClockIn, Shift.ClockOut | HIGH |

**Warning on Rollup Columns:** Default recalculation is every 12 hours. For "real-time" dashboard, either:
- Use Power Automate to force recalculation on trigger
- Calculate in Power Fx (gallery aggregations) for display purposes

---

## Power Fx Patterns

### Variable Strategy

| Type | Prefix | Scope | Use Case |
|------|--------|-------|----------|
| **Named Formula** (App.Formulas) | n/a | App-wide, always current | Current user, computed values, constants |
| **Global Variable** | `gbl` | App-wide, set once | User role, environment settings |
| **Context Variable** | `loc` | Screen only | Form state, popup visibility, temp selections |
| **Collection** | `col` | App-wide, manual refresh | Cached data for offline/performance |
| **With()** | n/a | Expression only | Intermediate calculations, avoid temp variables |

**Best Practice:** Minimize variable use. If you can reference a control property or data source directly, do that instead.

### App.Formulas (Recommended over OnStart)

```powerfx
// App.Formulas - runs just-in-time, always current
CurrentUser = User();
UserEmail = User().Email;
ActiveWorker = LookUp(Workers, Email = UserEmail);
IsManager = ActiveWorker.Role = "Manager";

// Static reference data - computed once when needed
AllWarehouses = Sort(Warehouses, Name, SortOrder.Ascending);
```

**Why:** Named formulas are evaluated just-in-time rather than blocking app startup. Microsoft explicitly recommends this over OnStart for large apps.

### OnStart (Keep Minimal)

```powerfx
// App.OnStart - only for truly one-time setup
Set(gblAppVersion, "1.0.0");
// Navigation handled by App.StartScreen instead
```

### Dashboard Aggregation Pattern

```powerfx
// Gallery showing warehouse staffing levels
// Use Filter + CountIf for real-time calculations
Gallery.Items =
    AddColumns(
        Warehouses,
        "ActiveWorkers", CountIf(Workers, CurrentWarehouse.Id = ThisRecord.Id And Status = 'Status (Workers)'.Active),
        "IsUnderstaffed", CountIf(Workers, CurrentWarehouse.Id = ThisRecord.Id And Status = 'Status (Workers)'.Active) < ThisRecord.MinStaff
    )
```

### Clock In/Out Pattern

```powerfx
// Clock In button
Patch(
    Shifts,
    Defaults(Shifts),
    {
        Worker: ActiveWorker,
        Warehouse: ActiveWorker.CurrentWarehouse,
        ClockIn: Now()
    }
);

// Clock Out button
Patch(
    LookUp(Shifts, Worker.Id = ActiveWorker.Id And IsBlank(ClockOut)),
    {ClockOut: Now()}
);
```

### With() for Complex Calculations

```powerfx
// Overtime calculation without polluting variable space
With(
    {
        TodayShifts: Filter(Shifts, Worker.Id = ActiveWorker.Id And ClockIn >= Today()),
        TotalHours: Sum(
            Filter(Shifts, Worker.Id = ActiveWorker.Id And ClockIn >= Today()),
            Duration
        )
    },
    If(TotalHours > 8, TotalHours - 8, 0)
)
```

---

## Real-Time Dashboard Strategy

PowerApps Canvas Apps do NOT have true real-time/push updates. Strategy:

### Timer-Based Refresh (Recommended)

```powerfx
// Hidden Timer control
Timer1.Duration = 60000  // 60 seconds
Timer1.Repeat = true
Timer1.AutoStart = true
Timer1.Visible = false

Timer1.OnTimerEnd =
    ClearCollect(colDashboardData,
        AddColumns(Warehouses, "CurrentStaff", ...)
    )
```

**Best Practice:**
- 60-second refresh is reasonable for staffing dashboard
- Don't use Refresh() on large data sources (performance hit)
- Use collections with ClearCollect for gallery binding

### Manual Refresh Button

```powerfx
// Explicit refresh for users who want instant update
RefreshButton.OnSelect =
    ClearCollect(colDashboardData, ...);
    Notify("Dashboard updated", NotificationType.Success)
```

---

## Power Automate Flows

### Recommended Flow Patterns

| Flow Type | Trigger | Use Case | Confidence |
|-----------|---------|----------|------------|
| **Automated** | When row added/modified | Update related records, send notifications | HIGH |
| **Scheduled** | Recurrence (daily) | Overtime summary calculations, cleanup | HIGH |
| **Instant** | PowerApps button | Complex assignment algorithm | MEDIUM |

### Auto-Assignment Flow (Instant, Called from PowerApps)

**Trigger:** PowerApps (V2)
**Purpose:** Find understaffed warehouse and assign available worker

```
1. Get unassigned worker (passed from PowerApps)
2. List Warehouses
3. Filter to understaffed (CurrentStaff < MinStaff)
4. Sort by staffing gap (descending)
5. Get first result
6. Update Worker.CurrentWarehouse
7. Return new assignment to PowerApps
```

**Why Instant Flow:** The assignment algorithm involves multiple queries and conditional logic that would be inefficient in Power Fx with delegation limits.

### Overtime Tracking Flow (Scheduled)

**Trigger:** Recurrence (Daily at midnight)
**Purpose:** Calculate and flag overtime for previous day

```
1. List all Shifts where ClockIn = Yesterday
2. Group by Worker
3. Calculate total hours per worker
4. If > 8 hours, create OvertimeRecord or update Worker.OvertimeHours
```

### Row Change Trigger Best Practice

Use single flow with SdkMessage branching instead of separate Create/Update/Delete flows:

```
Trigger: When row added, modified, or deleted (Shifts table)
Condition: triggerBody()?['SdkMessage']
- If "Create": [Clock-in logic]
- If "Update": [Clock-out logic, duration calc]
```

---

## Delegation and Performance

### Delegation-Safe Functions with Dataverse

| Function | Delegable | Notes |
|----------|-----------|-------|
| Filter | YES | Use with delegable operators |
| Sort | YES | Single column only |
| SortByColumns | YES | Multiple columns supported |
| Search | YES | Dataverse supports |
| LookUp | YES | Returns first match |
| First | YES | - |
| CountRows | YES | - |
| Sum/Average/Min/Max | YES | - |
| StartsWith | YES | - |
| In | YES | Dataverse supports |
| = (equals) | YES | - |
| <, >, <=, >= | YES | - |

### Non-Delegable (Avoid in Filter/LookUp)

| Pattern | Problem | Alternative |
|---------|---------|-------------|
| `Len()`, `Left()`, `Right()` | Not delegable | Use Dataverse calculated column |
| Nested `LookUp()` in `Filter()` | Not delegable | Denormalize or use view |
| `Or()` with many conditions | Partial delegation | Use `In` operator |
| Complex `And()` chains | May lose delegation | Simplify or use view |

### Row Limit Settings

Default: 500 rows (can increase to 2,000 in app settings)

**For this project:** With typical warehouse counts (10-50), worker counts (100-500), delegation shouldn't be a major concern. Still, use Dataverse views for complex queries.

---

## Dataverse Views (Server-Side Queries)

Create reusable views in Dataverse for complex, frequently-used queries:

| View Name | Table | Filter | Use |
|-----------|-------|--------|-----|
| Active Workers | Workers | Status = Active | Worker galleries |
| Understaffed Warehouses | Warehouses | CurrentStaff < MinStaff | Dashboard alerts |
| Today's Shifts | Shifts | ClockIn >= Today | Daily reporting |
| Open Shifts | Shifts | ClockOut is blank | Active clock-ins |

**Access in Power Fx:**
```powerfx
// Reference view instead of table with filter
Gallery.Items = 'Active Workers'
```

**Why Views:** Query logic runs on server, results cached, reusable across apps.

---

## Component Strategy

### Build as Components (Reusable)

| Component | Purpose | Properties |
|-----------|---------|------------|
| WorkerCard | Display worker info | WorkerRecord (input) |
| WarehouseStatusTile | Show staffing level | WarehouseRecord (input), ShowAlert (boolean) |
| ShiftTimer | Display active shift duration | ShiftRecord (input) |
| ClockButton | Clock in/out toggle | WorkerId (input), OnClockIn (output), OnClockOut (output) |

**Recommendation:** For a portfolio piece, creating 2-3 custom components demonstrates advanced PowerApps skills. Use Component Library if planning multiple apps.

---

## What NOT to Use (Anti-Patterns)

### Avoid These Patterns

| Anti-Pattern | Why | Alternative |
|--------------|-----|-------------|
| **Heavy OnStart** | Blocks app load, hard to debug | Use App.Formulas and OnVisible |
| **Refresh() on large tables** | Performance hit, may timeout | Use ClearCollect with Timer |
| **Nested ForAll in flows** | Exponential execution time | Use batch actions or dataflows |
| **Choice columns for growing lists** | Hard to maintain, no metadata | Use Lookup tables |
| **Many-to-many direct in Canvas** | Triggers don't support N:N | Use intermediate table |
| **Collections for everything** | Memory bloat, stale data | Direct data source reference |
| **More than 30 connectors** | Slow startup, auth prompts | Consolidate data sources |
| **500+ controls** | Performance degradation | Split into multiple screens |

### SharePoint vs Dataverse

**Do NOT use SharePoint** for this project:
- Delegation limits are worse (no Sort on complex columns)
- No relationships (fake it with lookup columns)
- No formula columns
- Performance issues at scale

Dataverse is the correct choice for demonstrating professional Power Platform development.

---

## Licensing Considerations

**For School Microsoft 365 Account:**

| License Type | Cost | Includes |
|--------------|------|----------|
| Seeded (M365) | Free with M365 | Limited Dataverse (read-only standard tables) |
| Per App | $5/user/month | Full Dataverse for one app |
| Per User | $20/user/month | Full Dataverse, unlimited apps |
| Developer Plan | Free | Full features, dev environment only |

**Recommendation:** Use the Power Apps Developer Plan for building this portfolio piece. It provides full Dataverse access in a developer environment at no cost.

---

## Project-Specific Recommendations

### For Warehouse Manager Portfolio App

1. **Data Model:** 4 core tables (Worker, Warehouse, Shift, Transfer) with proper relationships
2. **Dashboard:** Timer-refreshed gallery showing warehouse staffing with visual indicators
3. **Clock In/Out:** Direct Patch() operations with formula column for duration
4. **Auto-Assignment:** Power Automate instant flow called from PowerApps button
5. **Overtime:** Scheduled daily flow + dashboard display via aggregation
6. **Components:** WorkerCard and WarehouseStatusTile to show component skills

### Portfolio Differentiation

To stand out, demonstrate:
- **App.Formulas** (shows you know 2025 best practices)
- **Dataverse views** (server-side optimization)
- **Power Automate integration** (hybrid architecture)
- **Custom components** (reusability thinking)
- **Proper variable naming** (gbl/loc/col prefixes)

---

## Sources

### Official Microsoft Documentation (HIGH Confidence)
- [Use Dataverse as a data source for canvas apps](https://learn.microsoft.com/en-us/power-platform/architecture/reference-architectures/dataverse-canvas-app)
- [Optimize performance for canvas apps](https://learn.microsoft.com/en-us/power-platform/architecture/reference-architectures/optimize-performance-canvas-apps)
- [Timer control in Power Apps](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/controls/control-timer)
- [Understand delegation in canvas apps](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/delegation-overview)
- [How to create performant Power Apps](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/create-performant-apps-overview)
- [Work with Dataverse formula columns](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/formula-columns)
- [Create relationships using lookup columns](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/data-platform-entity-lookup)
- [Trigger flows when row added/modified/deleted](https://learn.microsoft.com/en-us/power-automate/dataverse/create-update-delete-trigger)
- [Understand variables in canvas apps](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/working-with-variables)
- [Canvas component overview](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/create-component)
- [Avoid Power Automate anti-patterns](https://learn.microsoft.com/en-us/power-automate/guidance/coding-guidelines/avoid-anti-patterns)

### Community Best Practices (MEDIUM Confidence)
- [Matthew Devaney - Power Apps Coding Standards](https://www.matthewdevaney.com/power-apps-coding-standards-for-canvas-apps/)
- [Power Apps Guide - Dataverse Views in Canvas Apps](https://powerappsguide.com/blog/post/how-to-create-and-use-dataverse-views)
- [CloudThat - Mastering Power FX Guide](https://www.cloudthat.com/resources/blog/mastering-power-fx-in-power-apps-a-comprehensive-guide-with-real-world-scenarios)
- [Power Sync Solutions - Variable Types Deep Dive](https://powersync-solutions.com/master-your-apps-a-power-fx-deep-dive-into-power-apps-variable-types/)

### 2025 Updates (HIGH Confidence)
- [What's new in Power Apps: February 2025](https://www.microsoft.com/en-us/power-platform/blog/power-apps/whats-new-in-power-apps-february-2025-feature-update/)
- [What's new in Power Apps: April 2025](https://www.microsoft.com/en-us/power-platform/blog/power-apps/whats-new-in-power-apps-april-2025-feature-update/)
- [Forvis Mazars - Formula Columns in Dataverse (May 2025)](https://www.forvismazars.us/forsights/2025/05/how-to-use-formula-columns-in-microsoft-dataverse)
