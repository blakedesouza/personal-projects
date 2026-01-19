# Architecture Patterns

**Domain:** PowerApps Canvas App - Warehouse Management
**Researched:** 2026-01-18
**Confidence:** HIGH (Microsoft official documentation verified)

## Recommended Architecture

### High-Level Structure

```
Warehouse Manager App
|
+-- App Object
|   +-- OnStart (minimal - user context, feature flags)
|   +-- Formulas (named formulas for constants, Dataverse views)
|   +-- StartScreen (conditional: Dashboard or Login redirect)
|
+-- Shared Components
|   +-- Navigation Menu Component
|   +-- Header Component
|   +-- Worker Card Component (reusable in lists/details)
|
+-- Screens (organized by domain)
|   +-- Dashboard Screen
|   +-- Worker Management (Browse/Detail/Edit pattern)
|   +-- Warehouse View Screen
|   +-- Clock In/Out Flow Screens
|   +-- Transfer Operation Screens
|
+-- Data Layer
|   +-- Dataverse Tables (source of truth)
|   +-- Dataverse Views (server-side filtering)
|   +-- Collections (small, cached lookups only)
|   +-- Context Variables (screen-local state)
|   +-- Global Variables (cross-screen state)
```

### Component Boundaries

| Component | Responsibility | Communicates With |
|-----------|---------------|-------------------|
| **App Object** | Initialization, global state, user context | All screens via global variables |
| **Navigation Component** | Screen switching, active state | All screens (embedded) |
| **Header Component** | Title, back button, user info | Parent screen |
| **Dashboard Screen** | KPIs, quick actions, alerts | Dataverse (direct), Power Automate |
| **Worker Browse Screen** | List workers, search, filter | Dataverse Views, Detail Screen |
| **Worker Detail Screen** | Read-only worker info | Context variable (passed record), Edit Screen |
| **Worker Edit Screen** | Create/update worker | Context variable (passed record), Dataverse |
| **Warehouse View Screen** | Visual warehouse layout, occupancy | Dataverse, Transfer Screen |
| **Clock In/Out Screens** | Shift start/end workflow | Dataverse, Power Automate (notifications) |
| **Transfer Screens** | Move inventory between locations | Dataverse, validation logic |

### Data Flow

```
User Action
    |
    v
Screen Control (Gallery, Form, Button)
    |
    v
[Delegable?] --YES--> Dataverse Query (server-side)
    |                      |
    NO                     v
    |                  Return filtered results
    v
Local Collection (if small dataset < 500)
    |
    v
Display in Gallery/Form
```

**Write operations:**
```
Form Submit / Button Action
    |
    v
Patch() / SubmitForm() / Power Automate
    |
    v
Dataverse Table
    |
    v
Refresh() affected data sources
    |
    v
UI updates automatically
```

## Screen Organization Pattern

### Recommended: Self-Contained Screens

**DO NOT** reference gallery selections across screens directly. This creates:
- Inefficient delay loading warnings
- Tight coupling between screens
- Inability to deep link to screens

**DO** pass data via Navigate context variables:

```powerfx
// On gallery item select (Browse Screen)
Navigate(
    WorkerDetailScreen,
    ScreenTransition.None,
    {locSelectedWorker: ThisItem}
)

// On Detail Screen - Form.Item property
locSelectedWorker
```

### Screen Types and Templates

| Screen Type | Purpose | Key Controls |
|-------------|---------|--------------|
| **Dashboard** | Overview, KPIs, quick actions | Cards, Charts, Buttons |
| **Browse** | List records, search, filter | Gallery, Search box, Filters |
| **Detail** | Read-only record view | Display Form, Related galleries |
| **Edit** | Create/update records | Edit Form, Submit/Cancel buttons |
| **Flow/Wizard** | Multi-step processes | Multiple containers, progress indicator |

### Screen Naming Convention

Follow Microsoft and community best practices (camelCase with descriptive names):

```
scrDashboard
scrWorkerBrowse
scrWorkerDetail
scrWorkerEdit
scrWarehouseView
scrClockIn
scrClockOut
scrTransferCreate
scrTransferConfirm
```

## Responsive Design Architecture

### Container Strategy for Tablet + Desktop

Since the app targets tablet and desktop, use **auto-layout containers** as the foundation:

```
Screen
|
+-- Horizontal Container (main layout)
    |
    +-- Vertical Container (navigation sidebar) [fixed width on desktop, collapsible on tablet]
    |
    +-- Vertical Container (content area) [flexible width]
        |
        +-- Header Container [fixed height]
        +-- Content Container [flexible, scrollable]
        +-- Footer/Action Container [fixed height, optional]
```

### Responsive Breakpoints

Use `Parent.Size` with the default SizeBreakpoints [600, 900, 1200]:

| Size Constant | Pixels | Use Case |
|---------------|--------|----------|
| ScreenSize.Small | < 600 | Phone (not primary, but handle gracefully) |
| ScreenSize.Medium | 600-900 | Tablet portrait |
| ScreenSize.Large | 900-1200 | Tablet landscape |
| ScreenSize.ExtraLarge | > 1200 | Desktop |

**Key responsive formulas:**

```powerfx
// Navigation sidebar width
If(Parent.Size >= ScreenSize.Large, 250, 60)

// Gallery columns (workers, items)
If(Parent.Size >= ScreenSize.ExtraLarge, 3,
   If(Parent.Size >= ScreenSize.Large, 2, 1))

// Show/hide labels in nav
Parent.Size >= ScreenSize.Large
```

### Critical: Disable Scale to Fit

In App Settings > Display:
- **Disable** "Scale to fit"
- **Disable** "Lock aspect ratio"
- **Disable** "Lock orientation"

This enables true responsive behavior where the app adapts to actual device dimensions.

## Data Layer Patterns

### Pattern 1: Dataverse Views for Filtered Lists

**What:** Pre-define filtered views in Dataverse, reference them in galleries.

**When:** Any list that needs consistent server-side filtering.

**Why:**
- Delegation is automatic (server executes the query)
- Reusable across canvas and model-driven apps
- Encapsulates complex filter logic

**Example:**
```powerfx
// Gallery.Items - using a Dataverse view
Filter(Workers, 'Workers (Active)')

// Or via the Views property
ShowColumns(
    'Active Workers',  // Dataverse view name
    "Name", "Warehouse", "Status"
)
```

### Pattern 2: Collections for Small Reference Data

**What:** Cache small, frequently-accessed lookup data in collections.

**When:**
- Dataset is small (< 500 records)
- Data rarely changes during session
- Accessed from multiple screens

**Why:** Reduces round-trips to Dataverse.

**Example:**
```powerfx
// App.OnStart - cache warehouse list
ClearCollect(
    colWarehouses,
    Warehouses  // Small lookup table
);

// Usage throughout app
Dropdown.Items = colWarehouses
```

**Collections to consider:**
- `colWarehouses` - list of warehouses (likely < 50)
- `colShiftTypes` - shift type options (likely < 10)
- `colTransferReasons` - transfer reason codes (likely < 20)

### Pattern 3: Context Variables for Screen State

**What:** Use `UpdateContext()` for screen-local state.

**When:** State only matters within one screen (form mode, selected tab, etc.)

**Example:**
```powerfx
// Toggle between view modes
UpdateContext({locViewMode: "Grid"})

// Check mode
If(locViewMode = "Grid", ShowGridView, ShowListView)
```

### Pattern 4: Global Variables for Cross-Screen State

**What:** Use `Set()` for app-wide state.

**When:** State needed across screens (current user, selected warehouse filter, etc.)

**Example:**
```powerfx
// App.OnStart - set current user context
Set(gblCurrentUser, LookUp(Workers, Email = User().Email));
Set(gblSelectedWarehouse, gblCurrentUser.DefaultWarehouse);

// Any screen can read
gblCurrentUser.Name
gblSelectedWarehouse.Name
```

### Pattern 5: Named Formulas for Constants

**What:** Define app-level constants in App.Formulas.

**When:** Values that don't change but are referenced often.

**Why:**
- No startup delay (calculated on demand)
- Single source of truth
- Can reference each other (no circular)

**Example:**
```powerfx
// App.Formulas
AppVersion = "1.0.0";
MaxClockInHours = 16;
DefaultPageSize = 50;
IsManager = gblCurrentUser.Role = "Manager";
```

## Delegation Strategy

### Dataverse Delegation Support

Dataverse has strong delegation support. These functions are fully delegable:

| Category | Delegable Functions |
|----------|---------------------|
| **Filtering** | Filter, Search, LookUp, First |
| **Logical** | And (&&), Or (||), Not (!), In |
| **Comparison** | =, <>, >=, <=, >, < |
| **String** | StartsWith, EndsWith, TrimEnds, IsBlank |
| **Sorting** | Sort, SortByColumns (single column) |
| **Aggregation** | Sum, Average, Min, Max, CountRows, Count |

### Non-Delegable (Avoid with Large Data)

- FirstN, Last, LastN
- Lower, Upper, Left, Mid, Len, Concatenate
- Multiplication, Division, Mod
- If conditions within Filter

### Practical Approach for This App

Given expected data sizes:
- **Workers:** Likely < 500 (collections safe, but prefer delegation)
- **Warehouses:** Likely < 50 (collection safe)
- **Shifts:** Could grow large (MUST use delegation)
- **Transfers:** Could grow large (MUST use delegation)

**Recommended pattern:**
```powerfx
// For Shifts gallery - always delegable
Filter(
    Shifts,
    Worker = gblCurrentUser &&
    'Shift Date' >= Today() - 30
)

// For Workers - delegable search
Filter(
    Workers,
    Warehouse = gblSelectedWarehouse &&
    StartsWith(Name, txtSearch.Text)
)
```

## Navigation Patterns

### Recommended: Component-Based Navigation

Create a **Navigation Menu Component** to reuse across screens:

**Component properties:**
- Input: `CurrentScreen` (Text) - to highlight active item
- Output: `SelectedScreen` (Text) - for navigation action

**Screen implementation:**
```powerfx
// Navigation component OnSelect (output property behavior)
Set(gblNavigateTo, Self.SelectedScreen);
Navigate(
    Switch(
        Self.SelectedScreen,
        "Dashboard", scrDashboard,
        "Workers", scrWorkerBrowse,
        "Warehouse", scrWarehouseView,
        "Clock", scrClockIn,
        "Transfer", scrTransferCreate
    ),
    ScreenTransition.None
)
```

### Navigation Menu Structure

| Menu Item | Target Screen | Icon | Visible To |
|-----------|--------------|------|------------|
| Dashboard | scrDashboard | Home | All |
| Workers | scrWorkerBrowse | People | Managers |
| Warehouse | scrWarehouseView | Building | All |
| Clock In/Out | scrClockIn | Clock | Workers |
| Transfers | scrTransferCreate | ArrowSwap | All |

### Deep Linking Consideration

If deep linking is needed later (e.g., from Power Automate notification):
- Use App.StartScreen formula to parse launch parameters
- Navigate to appropriate screen with context

## Anti-Patterns to Avoid

### Anti-Pattern 1: Cross-Screen Gallery References

**What:** Setting Form.Item to `BrowseGallery.Selected`

**Why bad:**
- Creates screen dependency
- Triggers "inefficient delay loading" warning
- Breaks deep linking
- Makes screens non-reusable

**Instead:** Pass record via Navigate context:
```powerfx
Navigate(DetailScreen, None, {locRecord: ThisItem})
// Form.Item = locRecord
```

### Anti-Pattern 2: Heavy OnStart

**What:** Loading all data, initializing all collections in OnStart.

**Why bad:**
- Delays app startup significantly
- Users wait before seeing any screen
- May load data never used

**Instead:**
- Keep OnStart minimal (user context only)
- Use Named Formulas for constants
- Load data in screen OnVisible with Concurrent
- Lazy-load data when needed

### Anti-Pattern 3: Ignoring Delegation Warnings

**What:** Using non-delegable functions with large tables.

**Why bad:**
- Only processes first 500/2000 records
- Results may be incomplete/wrong
- No runtime error - silent failure

**Instead:**
- Fix all delegation warnings (yellow triangles)
- Use Dataverse views for complex filters
- Test with row limit = 1 during development

### Anti-Pattern 4: Too Many Controls Per Screen

**What:** 500+ controls on a single screen.

**Why bad:**
- Severe performance degradation
- Slow rendering and interactions

**Instead:**
- Break complex screens into multiple screens
- Use galleries (one template vs many controls)
- Use components for repeated UI patterns

### Anti-Pattern 5: Screen Transitions

**What:** Using fancy transitions like Fade, Cover, etc.

**Why bad:**
- Slow on poor connections
- Inconsistent experience across devices

**Instead:**
- Use `ScreenTransition.None` (default recommendation in 2024+)

## Build Order (Dependencies)

Based on component dependencies, build in this order:

### Phase 1: Foundation
1. **App Object setup** - OnStart, Formulas, StartScreen
2. **Data connections** - Dataverse tables configured
3. **Base responsive layout** - Container structure template
4. **Navigation Component** - Menu component in library

**Rationale:** Everything depends on app structure, data connections, and navigation.

### Phase 2: Core Screens (No Complex Logic)
5. **Dashboard Screen** - Simple KPI display, read-only
6. **Warehouse View Screen** - Display warehouse layout

**Rationale:** These screens are read-heavy with minimal business logic. Good for establishing patterns.

### Phase 3: Worker Management
7. **Worker Browse Screen** - Gallery with search/filter
8. **Worker Detail Screen** - Display form, context variable pattern
9. **Worker Edit Screen** - Edit form, Patch pattern

**Rationale:** Establishes the Browse-Detail-Edit pattern used throughout.

### Phase 4: Clock In/Out Flow
10. **Clock In Screen** - Worker clock-in flow
11. **Clock Out Screen** - Worker clock-out with shift summary

**Rationale:** Depends on Worker existing, creates Shift records.

### Phase 5: Transfer Operations
12. **Transfer Create Screen** - Initiate transfer
13. **Transfer Confirm Screen** - Review and submit

**Rationale:** Most complex, depends on Warehouse and Worker patterns being established.

### Phase 6: Polish & Integration
14. **Power Automate integration** - Notifications
15. **Error handling** - Consistent error patterns
16. **Performance optimization** - Concurrent loading, caching

## Performance Guidelines

### App Startup
- Keep OnStart under 2-3 seconds
- Use `Concurrent()` for parallel data loading
- Defer non-essential data to OnVisible

### Screen Loading
```powerfx
// Screen.OnVisible - load data in parallel
Concurrent(
    ClearCollect(colActiveWorkers,
        Filter(Workers, Status = "Active" && Warehouse = gblSelectedWarehouse)),
    Set(locTodayShifts,
        CountRows(Filter(Shifts, 'Shift Date' = Today())))
)
```

### Data Operations
- Limit connections to < 30
- Use Dataverse views for complex queries
- Cache small lookup tables in collections
- Always use delegable functions for large tables

### Control Count
- Target < 200 controls per screen
- Use galleries instead of repeated controls
- Use components for repeated patterns

## Sources

**Microsoft Official Documentation (HIGH confidence):**
- [Create responsive layouts in canvas apps](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/create-responsive-layout)
- [Understand delegation in canvas apps](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/delegation-overview)
- [Add and navigate screens](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/add-screen-context-variables)
- [Component library](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/component-library)
- [Back and Navigate functions](https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-navigate)
- [Dataverse as canvas app data source](https://learn.microsoft.com/en-us/power-platform/architecture/reference-architectures/dataverse-canvas-app)
- [Where to place logic](https://learn.microsoft.com/en-us/power-apps/guidance/planning/logic)
- [Performance considerations](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/app-performance-considerations)
- [App object reference](https://learn.microsoft.com/en-us/power-platform/power-fx/reference/object-app)

**Community Best Practices (MEDIUM confidence):**
- [Matthew Devaney - Power Apps Coding Standards 2024](https://www.matthewdevaney.com/power-apps-coding-standards-for-canvas-apps/)
- [Matthew Devaney - Naming Conventions](https://www.matthewdevaney.com/power-apps-coding-standards-for-canvas-apps/power-apps-standards-naming-conventions/)
- [PowerApps Guide - Best practice for form items](https://powerappsguide.com/blog/post/best-practice-for-setting-form-item)
- [Forward Forever - Rethinking App OnStart](https://forwardforever.com/rethinking-app-onstart/)
