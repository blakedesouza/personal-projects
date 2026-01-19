# Phase 3: Dashboard - Research

**Researched:** 2026-01-18
**Domain:** Power Apps Canvas App dashboard with galleries, timers, conditional formatting, and SharePoint data aggregation
**Confidence:** HIGH

## Summary

This research covers building a real-time warehouse staffing dashboard in Power Apps Canvas App. The dashboard displays warehouses with color-coded status indicators, active shifts with live duration counters, auto-refresh capability, and filtering. Key challenges addressed include calculating staffing percentages from related SharePoint lists, implementing live duration counters using Timer controls, and creating responsive gallery layouts.

Power Apps provides Timer controls for auto-refresh (60-second intervals), conditional color formatting using If/Switch formulas for status indicators (green/yellow/red), and DateDiff with Now() for duration calculations. SharePoint lookup columns enable filtering shifts by warehouse. The main limitation is delegation - aggregate functions like CountRows are not delegable for SharePoint, limiting accurate counts to 2000 rows per query.

**Primary recommendation:** Use a Timer control with Repeat=true, Duration=60000, Visible=false for background auto-refresh. Calculate staffing status using AddColumns/CountRows on Shifts collection filtered by warehouse. Display duration using DateDiff(clock_in, Now(), TimeUnit.Minutes) with Text formatting for HH:mm display.

## Standard Stack

The established approach for real-time dashboards in Power Apps Canvas Apps:

### Core Components
| Component | Type | Purpose | Why Standard |
|-----------|------|---------|--------------|
| Gallery control | Modern control | Display warehouses and active shifts | Native data binding, template-based rows |
| Timer control | Input control | Auto-refresh data, update duration counters | Built-in repeat/autostart, OnTimerEnd event |
| Horizontal/Vertical Containers | Layout control | Responsive card layout for warehouse tiles | Auto-positioning, flexible sizing |
| Dropdown/ComboBox | Input control | Warehouse filter selection | Native data binding, delegation-friendly filtering |

### Supporting Components
| Component | Purpose | When to Use |
|-----------|---------|-------------|
| Label control | Display text, numbers, duration | Static and dynamic text display |
| Rectangle/Circle | Status indicator shapes | Visual color-coded indicators |
| AddColumns function | Add calculated columns to tables | Staffing count, percentage calculation |
| Filter function | Subset data by criteria | Active shifts, warehouse filtering |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Gallery for warehouse cards | Individual controls | Gallery auto-handles dynamic count; manual controls require fixed count |
| Timer for refresh | Button-only refresh | Timer provides hands-free UX; button requires user action |
| Dropdown filter | ComboBox multi-select | Dropdown simpler for single selection; ComboBox adds complexity |
| Gallery TemplateFill | Individual card backgrounds | TemplateFill enables per-row conditional colors |

## Architecture Patterns

### Recommended Dashboard Structure

```
DashboardScreen
└── conMainLayout (Horizontal)
    ├── conSidebar (Vertical, fixed 220-280px)
    │   └── galNav (Navigation gallery)
    │
    └── conContent (Vertical, flexible)
        ├── conHeader (Horizontal, fixed 60px)
        │   ├── lblScreenTitle ("Dashboard")
        │   └── conFilters
        │       └── ddWarehouseFilter (Dropdown)
        │
        └── conBody (Vertical, flexible, scroll)
            ├── conWarehouseSection (Vertical)
            │   ├── lblWarehousesTitle
            │   └── galWarehouses (Gallery - horizontal wrap or vertical)
            │
            ├── conActiveShiftsSection (Vertical)
            │   ├── lblActiveShiftsTitle
            │   └── galActiveShifts (Gallery - vertical)
            │
            └── tmrRefresh (Timer - hidden)
```

### Pattern 1: Color-Coded Status Indicator

**What:** Visual indicator showing staffing level (green >= 100%, yellow >= 50%, red < 50%)
**When to use:** Warehouse card/tile status display
**Example:**

```powerfx
// For a circle or rectangle Fill property
// Assumes ThisItem has StaffingPercentage calculated
If(
    ThisItem.StaffingPercentage >= 100,
    Color.Green,
    ThisItem.StaffingPercentage >= 50,
    Color.Gold,
    Color.Red
)

// Alternative with RGBA for custom colors
If(
    ThisItem.StaffingPercentage >= 100,
    RGBA(40, 167, 69, 1),      // Bootstrap green
    ThisItem.StaffingPercentage >= 50,
    RGBA(255, 193, 7, 1),      // Bootstrap yellow
    RGBA(220, 53, 69, 1)       // Bootstrap red
)
```

Source: [Microsoft Power Platform Blog - Conditional Formatting](https://powerapps.microsoft.com/en-us/blog/conditional-formatting-in-powerapps/)

### Pattern 2: Staffing Count and Percentage Calculation

**What:** Count active shifts per warehouse and calculate percentage of min_required
**When to use:** Warehouse gallery Items property or App.Formulas
**Example:**

```powerfx
// Calculate staffing data for each warehouse
// Use in App.Formulas or as gallery Items
WarehouseStaffing =
    AddColumns(
        Warehouses,
        "ActiveCount",
        CountRows(
            Filter(
                Shifts,
                IsBlank(clock_out) && Warehouse.Id = ThisRecord.ID
            )
        ),
        "StaffingPercentage",
        If(
            ThisRecord.min_required = 0,
            100,
            Round(
                CountRows(
                    Filter(
                        Shifts,
                        IsBlank(clock_out) && Warehouse.Id = ThisRecord.ID
                    )
                ) / ThisRecord.min_required * 100,
                0
            )
        )
    )
```

**Note on Delegation:** CountRows is NOT delegable for SharePoint. If Shifts list exceeds 2000 rows, counts may be inaccurate. For this portfolio project with small data sets, this is acceptable.

Source: [SPGuides - PowerApps CountRows Function](https://www.spguides.com/powerapps-countrows-function/)

### Pattern 3: Active Shifts Filter

**What:** Filter shifts to show only currently clocked-in workers
**When to use:** Active shifts gallery Items property
**Example:**

```powerfx
// Filter for active shifts (clock_out is blank)
// With optional warehouse filter
If(
    IsBlank(ddWarehouseFilter.Selected.ID),
    // Show all active shifts
    Filter(Shifts, IsBlank(clock_out)),
    // Filter by selected warehouse
    Filter(
        Shifts,
        IsBlank(clock_out) && Warehouse.Id = ddWarehouseFilter.Selected.ID
    )
)
```

Source: [Microsoft Learn - Filter, Search, and LookUp Functions](https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-filter-lookup)

### Pattern 4: Live Duration Counter

**What:** Display elapsed time since clock-in, updating every second
**When to use:** Active shifts gallery duration label
**Example:**

```powerfx
// Timer configuration (tmrDuration)
Duration: 1000           // 1 second
Repeat: true
AutoStart: true
Visible: false           // Hidden timer

// In OnTimerEnd, update a global time variable
Set(gblCurrentTime, Now())

// Duration label Text property in gallery
// Shows hours:minutes format
With(
    {
        totalMinutes: DateDiff(ThisItem.clock_in, gblCurrentTime, TimeUnit.Minutes)
    },
    Text(RoundDown(totalMinutes / 60, 0), "0") & ":" &
    Text(Mod(totalMinutes, 60), "00")
)

// Alternative: Show hours and minutes with labels
With(
    {
        totalMinutes: DateDiff(ThisItem.clock_in, gblCurrentTime, TimeUnit.Minutes)
    },
    RoundDown(totalMinutes / 60, 0) & "h " &
    Mod(totalMinutes, 60) & "m"
)
```

Source: [Microsoft Learn - DateDiff Function](https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-dateadd-datediff)

### Pattern 5: Auto-Refresh Timer (60 seconds)

**What:** Background timer that refreshes SharePoint data every 60 seconds
**When to use:** Dashboard screen for real-time data updates
**Example:**

```powerfx
// Timer configuration (tmrRefresh)
Duration: 60000          // 60 seconds
Repeat: true
AutoStart: true
Visible: false           // Hidden from users

// OnTimerEnd - refresh all data sources
Refresh(Shifts);
Refresh(Workers);
Refresh(Warehouses)

// Optional: Also update the time variable
Set(gblCurrentTime, Now())
```

**Best Practice:** Hide refresh timer with Visible: false. Users don't need to see it.

Source: [Microsoft Learn - Timer Control](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/controls/control-timer)

### Pattern 6: Warehouse Dropdown Filter

**What:** Dropdown to filter dashboard by specific warehouse
**When to use:** Dashboard header filter section
**Example:**

```powerfx
// Dropdown configuration (ddWarehouseFilter)
Items:
    // Add "All" option at top
    Table({ID: Blank(), Title: "All Warehouses"}) & Warehouses
DefaultSelectedItems:
    {ID: Blank(), Title: "All Warehouses"}

// Gallery Items with filter applied
If(
    IsBlank(ddWarehouseFilter.Selected.ID),
    WarehouseStaffing,                    // Show all
    Filter(
        WarehouseStaffing,
        ID = ddWarehouseFilter.Selected.ID
    )
)
```

Source: [Matthew Devaney - Filter Gallery With Multiple Dropdowns](https://www.matthewdevaney.com/power-apps-filter-gallery-with-multiple-dropdowns/)

### Anti-Patterns to Avoid

- **Using CountRows directly on large SharePoint lists:** Not delegable; max 2000 rows. Use collections or accept limitation for small data sets.
- **Multiple Timer controls for same purpose:** Use single timer for both data refresh and duration updates.
- **Refresh in App.OnStart:** Causes slow startup. Use screen OnVisible instead.
- **Now() in gallery item formula without timer:** Now() evaluates once at load; won't update. Use timer to update global variable.
- **Complex nested calculations in gallery Items:** Slow performance. Pre-calculate in App.Formulas or collection.

## Don't Hand-Roll

Problems with existing Power Apps solutions:

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Auto-refresh | SetInterval JavaScript hacks | Timer control | Native, supported, configurable |
| Color indicators | Complex If/Then in multiple places | Named formula or reusable function | Single source of truth |
| Duration formatting | Custom string manipulation | Text() with format placeholders | Handles edge cases, localization |
| Data aggregation | Manual iteration | AddColumns + CountRows | Declarative, cleaner code |
| Filter state | Manual variable management | Dropdown.Selected | Automatic state management |

**Key insight:** Power Apps galleries handle most dynamic display needs. Don't build custom controls when galleries with conditional formatting suffice.

## Common Pitfalls

### Pitfall 1: Now() Not Updating in Gallery

**What goes wrong:** Duration counter shows same value, doesn't tick
**Why it happens:** Now() evaluates once when formula is set; doesn't continuously update
**How to avoid:** Use Timer with 1-second interval to update global variable (gblCurrentTime), reference that in duration formula
**Warning signs:** All duration values static, don't change over time

### Pitfall 2: CountRows Delegation Warning

**What goes wrong:** Yellow delegation warning on CountRows; counts may be wrong
**Why it happens:** CountRows is not delegable for SharePoint; limited to first 2000 rows
**How to avoid:** For small datasets (<2000 shifts), ignore warning. For large datasets, consider Dataverse or accept approximation
**Warning signs:** Yellow triangle warning icon in formula bar

### Pitfall 3: Timer Runs in Preview Only

**What goes wrong:** Timer doesn't work while editing, only in preview mode
**Why it happens:** Power Apps Studio design view doesn't execute timers
**How to avoid:** Always test timer functionality in Preview mode (F5 or Play button)
**Warning signs:** Timer appears to do nothing while editing

### Pitfall 4: Refresh Causes Flicker

**What goes wrong:** Gallery flickers or resets scroll position on refresh
**Why it happens:** Refresh() reloads entire data source; gallery re-renders
**How to avoid:** Accept minor visual reset, or use UpdateIf for specific record updates instead of full Refresh
**Warning signs:** Gallery jumps to top, selected item clears on timer tick

### Pitfall 5: Filter Function Not Delegable for Lookup.Id

**What goes wrong:** Filter on Warehouse.Id returns partial results or warning
**Why it happens:** Lookup column comparisons have delegation limits in SharePoint
**How to avoid:** Filter on Warehouse.Value (the display text) if possible, or accept delegation limit for small datasets
**Warning signs:** Delegation warning on Filter with lookup column

### Pitfall 6: Multiple Timers Cause Performance Issues

**What goes wrong:** App becomes slow or unresponsive
**Why it happens:** Multiple timers firing frequently, each triggering re-evaluation
**How to avoid:** Use single timer for multiple purposes (refresh data AND update time variable in same OnTimerEnd)
**Warning signs:** Laggy UI, delayed response to user input

## Code Examples

Verified patterns for dashboard implementation:

### Complete Timer Configuration

```powerfx
// Timer: tmrRefresh
// Purpose: Refresh data every 60 seconds, update time every second

Duration:   60000        // 60 seconds for data refresh cycle
Repeat:     true
AutoStart:  true
Visible:    false

OnTimerStart:
    // Initialize time variable on screen load
    Set(gblCurrentTime, Now())

OnTimerEnd:
    // Refresh all SharePoint data sources
    Refresh(Shifts);
    Refresh(Workers);
    Refresh(Warehouses);
    // Update current time for duration calculations
    Set(gblCurrentTime, Now())
```

### Duration Timer (1 second for live counter)

```powerfx
// Timer: tmrDuration
// Purpose: Update duration display every second

Duration:   1000         // 1 second
Repeat:     true
AutoStart:  true
Visible:    false

OnTimerEnd:
    Set(gblCurrentTime, Now())
```

### Warehouse Gallery with Staffing Status

```powerfx
// Gallery: galWarehouses
// Items property with calculated staffing data

Items:
    AddColumns(
        If(
            IsBlank(ddWarehouseFilter.Selected.ID),
            Warehouses,
            Filter(Warehouses, ID = ddWarehouseFilter.Selected.ID)
        ),
        "ActiveCount",
        CountRows(
            Filter(Shifts, IsBlank(clock_out) && Warehouse.Id = ID)
        ),
        "StaffingPct",
        If(
            min_required = 0,
            100,
            Round(
                CountRows(
                    Filter(Shifts, IsBlank(clock_out) && Warehouse.Id = ID)
                ) / min_required * 100,
                0
            )
        ),
        "StatusColor",
        If(
            (CountRows(Filter(Shifts, IsBlank(clock_out) && Warehouse.Id = ID)) /
                Max(min_required, 1)) * 100 >= 100,
            Color.Green,
            (CountRows(Filter(Shifts, IsBlank(clock_out) && Warehouse.Id = ID)) /
                Max(min_required, 1)) * 100 >= 50,
            Color.Gold,
            Color.Red
        )
    )

// Inside gallery template:
// Circle/Rectangle for status indicator
Fill: ThisItem.StatusColor

// Label for staffing count
Text: ThisItem.ActiveCount & " / " & ThisItem.min_required

// Label for warehouse name
Text: ThisItem.Title

// Label for location
Text: ThisItem.location
```

### Active Shifts Gallery with Duration

```powerfx
// Gallery: galActiveShifts
// Items property filtered to active (clock_out is blank)

Items:
    If(
        IsBlank(ddWarehouseFilter.Selected.ID),
        Filter(Shifts, IsBlank(clock_out)),
        Filter(
            Shifts,
            IsBlank(clock_out) && Warehouse.Id = ddWarehouseFilter.Selected.ID
        )
    )

// Inside gallery template:
// Label for worker name (via lookup)
Text: ThisItem.Worker.Value

// Label for warehouse name (via lookup)
Text: ThisItem.Warehouse.Value

// Label for duration (DATA-05: shift duration formula)
Text:
    With(
        {
            mins: DateDiff(ThisItem.clock_in, gblCurrentTime, TimeUnit.Minutes)
        },
        Text(RoundDown(mins / 60, 0), "0") & ":" & Text(Mod(mins, 60), "00")
    )

// Color for duration label (DATA-06: overtime flag - red if > 8 hours)
Color:
    If(
        DateDiff(ThisItem.clock_in, gblCurrentTime, TimeUnit.Hours) > 8,
        Color.Red,
        Color.Black
    )
```

### Warehouse Filter Dropdown

```powerfx
// Dropdown: ddWarehouseFilter
// Located in conHeader > conFilters

Items:
    Table({ID: Blank(), Title: "All Warehouses"}) & Warehouses

DefaultSelectedItems:
    {ID: Blank(), Title: "All Warehouses"}

// Note: When selecting "All Warehouses", ID will be Blank()
// Filter formulas check IsBlank(ddWarehouseFilter.Selected.ID) to show all
```

### Overtime Warning Indicator

```powerfx
// Icon or label showing overtime warning (DATA-06)
// Visible property - show only when overtime

Visible:
    DateDiff(ThisItem.clock_in, gblCurrentTime, TimeUnit.Hours) > 8

// Or display warning text
Text:
    If(
        DateDiff(ThisItem.clock_in, gblCurrentTime, TimeUnit.Hours) > 8,
        "OVERTIME",
        ""
    )

Color: Color.Red
FontWeight: FontWeight.Bold
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Manual refresh button only | Timer auto-refresh + manual button | Current | Hands-free dashboard UX |
| Static duration (calculated once) | Timer-based live counter | Current | Real-time duration display |
| Separate timers per purpose | Single timer with multiple actions | Current | Better performance |
| Complex nested formulas | App.Formulas named formulas | 2023+ | Cleaner, reusable calculations |
| Classic gallery control | Modern gallery control | 2024+ | Better theming support |

**Deprecated/outdated:**
- **Calculating duration in Dataverse formula columns with Now():** Not supported. Now() unavailable in Dataverse formula columns.
- **Using App.OnStart for data initialization:** Slows app startup. Use OnVisible instead.

## Open Questions

Things that need validation during implementation:

1. **SharePoint Lookup Column Delegation**
   - What we know: Filter on lookup columns has delegation limits
   - What's unclear: Whether Warehouse.Id comparison is delegable for this specific data model
   - Recommendation: Test with sample data; accept delegation warning if data stays under 2000 rows

2. **Timer Performance with Two Timers**
   - What we know: One timer for refresh (60s), one for duration updates (1s)
   - What's unclear: Whether two timers cause noticeable performance impact
   - Recommendation: Start with two timers; consolidate if performance issues arise

3. **Gallery Scroll Position on Refresh**
   - What we know: Refresh() may reset gallery scroll position
   - What's unclear: Exact behavior with SharePoint connector
   - Recommendation: Test during implementation; consider ClearCollect pattern if problematic

4. **Optimal Card Layout for Warehouses**
   - What we know: Can use vertical gallery or horizontal wrap gallery
   - What's unclear: Which layout best fits responsive design established in Phase 2
   - Recommendation: Use vertical gallery inside container; test horizontal wrap if space permits

## Sources

### Primary (HIGH confidence)
- [Microsoft Learn - Timer Control](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/controls/control-timer) - Timer properties, Duration, Repeat, OnTimerEnd
- [Microsoft Learn - DateDiff Function](https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-dateadd-datediff) - DateDiff syntax, TimeUnit options
- [Microsoft Learn - Filter Function](https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-filter-lookup) - Filter syntax, IsBlank, multiple criteria
- [Microsoft Learn - Refresh Function](https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-refresh) - Refresh data sources

### Secondary (MEDIUM confidence)
- [Matthew Devaney - Filter Gallery With Multiple Dropdowns](https://www.matthewdevaney.com/power-apps-filter-gallery-with-multiple-dropdowns/) - Dropdown filter patterns
- [Matthew Devaney - Gallery Conditional Formatting](https://www.matthewdevaney.com/7-power-apps-gallery-conditional-formatting-examples/) - Color formatting patterns
- [SPGuides - PowerApps CountRows Function](https://www.spguides.com/powerapps-countrows-function/) - CountRows with AddColumns
- [Power Apps Guide - Duration Display](https://powerappsguide.com/blog/post/convert-display-minutes-as-days-hours-minutes) - Minutes to HH:mm formatting
- [Mister Shaik - Live Timer](https://mistershaik.in/show-live-time-or-count-down-timer-in-power-apps/) - Timer for live updates

### Tertiary (LOW confidence)
- Community forum discussions on delegation workarounds - Specific to data volumes, may not apply

## Metadata

**Confidence breakdown:**
- Timer control usage: HIGH - Official Microsoft documentation
- DateDiff/duration formulas: HIGH - Official Power Fx reference
- Color-coded status indicators: HIGH - Well-documented conditional formatting patterns
- Filter patterns: HIGH - Official documentation with examples
- CountRows delegation: MEDIUM - Documented limitation, workarounds vary
- Two-timer performance: LOW - Needs validation during implementation

**Research date:** 2026-01-18
**Valid until:** 2026-04-18 (90 days - Canvas app patterns are stable)
