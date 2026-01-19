# Phase 4: Entity Management - Research

**Researched:** 2026-01-19
**Domain:** Power Apps Canvas App browse/detail/edit screens with SharePoint Lists, search/filter galleries, form validation, and Patch function
**Confidence:** HIGH

## Summary

This research covers building entity management screens for Workers and Warehouses in Power Apps Canvas App with SharePoint Lists as the data source. The phase requires browse screens with search functionality, detail screens showing related data (shift history for workers, current workers for warehouses), and add/edit forms with validation.

Power Apps provides two primary approaches for data entry: Edit Form controls with built-in data binding and validation, or custom forms using Text Input controls with the Patch function. For this project, custom forms with Patch provide more layout flexibility and better demonstrate Power Apps skills. Search functionality uses the delegable `StartsWith` function within Filter for SharePoint compatibility. Navigation between browse, detail, and edit screens uses context variables passed through Navigate() to maintain selected record context.

**Primary recommendation:** Use gallery-based browse screens with StartsWith filter for search. Navigate to detail screens passing the selected record via context variable. Use custom forms with Patch function for add/edit, implementing validation with IsBlank checks and visual feedback before enabling submit.

## Standard Stack

The established approach for entity management in Power Apps Canvas Apps with SharePoint:

### Core Components
| Component | Type | Purpose | Why Standard |
|-----------|------|---------|--------------|
| Gallery control | Modern control | Browse/list screens | Native data binding, selection, scrolling |
| Text Input control | Modern control | Search box and form fields | User input, delegable with StartsWith |
| Filter function | Power Fx | Search and filter galleries | Delegable with StartsWith for SharePoint |
| Patch function | Power Fx | Create and update records | Full control over record operations |
| Navigate function | Power Fx | Screen navigation with context | Pass selected record between screens |
| Context variables | Power Fx | Store selected record | Scope-limited data passing |

### Supporting Components
| Component | Purpose | When to Use |
|-----------|---------|-------------|
| Label control | Display text, field values | Detail screens, form labels |
| Button control | Submit, cancel, edit actions | Form submission, navigation |
| Back function | Return to previous screen | Cancel operations, back navigation |
| IsBlank function | Validation checks | Required field validation |
| Notify function | User feedback | Validation errors, success messages |
| LookUp function | Retrieve single record | Get current shift for worker status |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Custom Patch forms | Edit Form control | Edit Form has built-in validation but less layout flexibility; Patch demonstrates more skill |
| StartsWith filter | Search function | Search is not delegable for SharePoint; StartsWith works with >500 records |
| Context variables | Global variables | Context is cleaner for screen-specific data; global pollutes namespace |
| Navigate with context | Set + Navigate | Combining is cleaner and more efficient |
| Gallery OnSelect | Separate button | OnSelect on gallery row is cleaner UX for detail navigation |

## Architecture Patterns

### Recommended Screen Structure

```
Workers Screen (scrWorkers)
├── conMainLayout (Horizontal)
│   ├── conSidebar (galNav)
│   └── conContent (Vertical)
│       ├── conHeader
│       │   ├── lblScreenTitle ("Workers")
│       │   ├── txtWorkerSearch (search input)
│       │   └── btnAddWorker ("+ Add Worker")
│       └── conBody
│           └── galWorkers (browse gallery)
│               ├── lblWorkerName
│               ├── lblEmployeeId
│               ├── lblWorkerStatus (clocked in/out indicator)
│               └── icoChevron (navigate to detail)

Worker Detail Screen (scrWorkerDetail)
├── conMainLayout
│   ├── conSidebar (galNav)
│   └── conContent
│       ├── conHeader
│       │   ├── btnBack (Back arrow)
│       │   ├── lblWorkerName
│       │   └── btnEdit ("Edit")
│       └── conBody
│           ├── conWorkerInfo (worker details card)
│           │   ├── lblEmployeeId
│           │   ├── lblAge
│           │   └── conStatus (current status indicator)
│           └── galShiftHistory (related shifts)

Worker Add/Edit Screen (scrWorkerForm)
├── conMainLayout
│   ├── conSidebar (galNav)
│   └── conContent
│       ├── conHeader
│       │   ├── btnCancel
│       │   └── lblFormTitle ("Add Worker" / "Edit Worker")
│       └── conBody
│           └── conForm
│               ├── txtName (required)
│               ├── txtEmployeeId (required)
│               ├── txtAge
│               └── btnSubmit (disabled until valid)
```

### Pattern 1: Delegable Search with StartsWith

**What:** Search gallery items using StartsWith for delegation compatibility
**When to use:** Any browse screen with search functionality on SharePoint data
**Example:**

```powerfx
// Gallery Items property with search
// txtWorkerSearch is the search text input
Filter(
    Workers,
    StartsWith(Title, txtWorkerSearch.Text) ||
    StartsWith(employee_id, txtWorkerSearch.Text)
)

// Handle empty search (show all)
If(
    IsBlank(txtWorkerSearch.Text),
    Workers,
    Filter(
        Workers,
        StartsWith(Title, txtWorkerSearch.Text) ||
        StartsWith(employee_id, txtWorkerSearch.Text)
    )
)
```

Source: [Microsoft Learn - Filter, Search, and LookUp Functions](https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-filter-lookup)

### Pattern 2: Navigate with Context Variable

**What:** Pass selected record to detail screen via context variable
**When to use:** Gallery item selection to detail screen navigation
**Example:**

```powerfx
// Gallery OnSelect property
Navigate(
    scrWorkerDetail,
    ScreenTransition.Cover,
    { locSelectedWorker: ThisItem }
)

// On detail screen, reference locSelectedWorker
// Label Text property
locSelectedWorker.Title

// For form Item property when editing
locSelectedWorker
```

Source: [Microsoft Learn - Back and Navigate Functions](https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-navigate)

### Pattern 3: Worker Status Indicator

**What:** Show clocked-in/out status with current warehouse if active
**When to use:** Worker browse gallery and detail screen
**Example:**

```powerfx
// Check if worker has an active shift (clock_out is blank)
// Returns the active shift record or blank
With(
    {
        activeShift: LookUp(
            Shifts,
            Worker.Id = ThisItem.ID && IsBlank(clock_out)
        )
    },
    If(
        !IsBlank(activeShift),
        "Clocked in at " & activeShift.Warehouse.Value,
        "Clocked out"
    )
)

// For status indicator color
If(
    !IsBlank(LookUp(Shifts, Worker.Id = ThisItem.ID && IsBlank(clock_out))),
    Color.Green,    // Clocked in
    Color.Gray      // Clocked out
)
```

### Pattern 4: Add/Edit Form with Patch

**What:** Custom form using Patch function for create and update operations
**When to use:** Worker add/edit functionality
**Example:**

```powerfx
// Determine if adding or editing (check if locSelectedWorker exists)
// Form title
If(IsBlank(locSelectedWorker), "Add Worker", "Edit Worker")

// Pre-populate fields when editing
// txtName Default property
If(IsBlank(locSelectedWorker), "", locSelectedWorker.Title)

// Submit button OnSelect - Create new record
If(
    IsBlank(locSelectedWorker),
    // CREATE
    Patch(
        Workers,
        Defaults(Workers),
        {
            Title: txtName.Text,
            employee_id: txtEmployeeId.Text,
            age: Value(txtAge.Text)
        }
    ),
    // UPDATE
    Patch(
        Workers,
        locSelectedWorker,
        {
            Title: txtName.Text,
            employee_id: txtEmployeeId.Text,
            age: Value(txtAge.Text)
        }
    )
);
Back()
```

Source: [Microsoft Learn - Patch Function](https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-patch)

### Pattern 5: Form Validation with Visual Feedback

**What:** Validate required fields and disable submit until valid
**When to use:** Add/edit forms
**Example:**

```powerfx
// Submit button DisplayMode property
// Disabled until required fields are filled
If(
    IsBlank(txtName.Text) || IsBlank(txtEmployeeId.Text),
    DisplayMode.Disabled,
    DisplayMode.Edit
)

// Border color feedback for required fields
// txtName BorderColor property
If(
    IsBlank(txtName.Text),
    RGBA(220, 53, 69, 1),    // Red border if empty
    RGBA(200, 200, 200, 1)   // Normal border
)

// Show validation message
// lblNameError Visible property
IsBlank(txtName.Text)
// lblNameError Text property
"Name is required"
```

Source: [Matthew Devaney - How To Validate A Power Apps Form Before Submission](https://www.matthewdevaney.com/how-to-validate-a-power-apps-form-before-submission/)

### Pattern 6: Related Records Gallery (Shift History)

**What:** Display child records related to selected parent record
**When to use:** Worker detail screen showing shift history
**Example:**

```powerfx
// Gallery Items property for shift history
// Filter shifts by the selected worker
SortByColumns(
    Filter(
        Shifts,
        Worker.Id = locSelectedWorker.ID
    ),
    "clock_in",
    SortOrder.Descending
)

// Show shift details in gallery
// Warehouse name
ThisItem.Warehouse.Value

// Clock in time
Text(ThisItem.clock_in, "mmm d, yyyy h:mm AM/PM")

// Duration (if clock_out exists)
If(
    IsBlank(ThisItem.clock_out),
    "Active",
    Text(
        DateDiff(ThisItem.clock_in, ThisItem.clock_out, TimeUnit.Hours),
        "0"
    ) & "h " &
    Text(
        Mod(DateDiff(ThisItem.clock_in, ThisItem.clock_out, TimeUnit.Minutes), 60),
        "0"
    ) & "m"
)
```

### Pattern 7: Warehouse Detail with Current Workers

**What:** Display warehouse info and list of currently assigned workers
**When to use:** Warehouse detail screen
**Example:**

```powerfx
// Gallery Items for current workers at warehouse
Filter(
    Shifts,
    Warehouse.Id = locSelectedWarehouse.ID && IsBlank(clock_out)
)

// Inside gallery, show worker info via lookup
ThisItem.Worker.Value    // Worker name

// Duration (same as dashboard pattern)
With(
    { mins: DateDiff(ThisItem.clock_in, gblCurrentTime, TimeUnit.Minutes) },
    Text(RoundDown(mins / 60, 0), "0") & ":" & Text(Mod(mins, 60), "00")
)
```

### Anti-Patterns to Avoid

- **Using Search() function with SharePoint:** Search is not delegable; use Filter with StartsWith instead.
- **Global variables for screen-specific data:** Use context variables (locXxx) for selected records passed between screens.
- **LookUp in gallery for every row:** Expensive; pre-calculate status in AddColumns if needed, or accept for small datasets.
- **Edit Form for custom layouts:** Edit Form has rigid structure; use Patch for flexible layouts.
- **Forgetting validation before Patch:** Always validate required fields before submitting.
- **Not handling errors from Patch:** Use IfError or Errors() to catch and display failures.

## Don't Hand-Roll

Problems with existing Power Apps solutions:

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Text search | Custom string matching | Filter + StartsWith | Delegable, handles partial matches |
| Record navigation | Manual state management | Navigate with context | Built-in, maintains back stack |
| Form validation | OnSelect validation only | DisplayMode.Disabled + visual feedback | Better UX, prevents submission |
| Error display | Alert popups | Notify function | Native, non-blocking, themed |
| Back navigation | Navigate to specific screen | Back() function | Maintains navigation stack |
| Field pre-population | Manual conditionals | Default property with context check | Cleaner, automatic |

**Key insight:** Power Apps galleries and navigation functions handle most browse/detail/edit patterns. Don't build complex state machines when Navigate + context variables + Back() provide the workflow naturally.

## Common Pitfalls

### Pitfall 1: Search Function Delegation Warning

**What goes wrong:** Search returns incomplete results on lists with >500 items
**Why it happens:** Search() is not delegable for SharePoint; only first 500 records searched
**How to avoid:** Use Filter with StartsWith instead of Search for text matching
**Warning signs:** Yellow delegation warning, inconsistent search results

### Pitfall 2: Context Variable Not Defined on Direct Navigation

**What goes wrong:** Error or blank values when accessing locSelectedWorker on detail screen
**Why it happens:** Context variables only exist when Navigate() creates them; direct navigation skips this
**How to avoid:** Handle IsBlank(locSelectedWorker) case, redirect to browse screen if needed
**Warning signs:** Blank detail screen, error on control properties

### Pitfall 3: Gallery OnSelect Overrides Item Selection

**What goes wrong:** Clicking anywhere in gallery row triggers navigation, can't select items
**Why it happens:** OnSelect on gallery fires for any tap within the gallery row
**How to avoid:** Either use OnSelect for navigation (standard pattern) or use a specific button/icon for navigation and leave OnSelect for selection only
**Warning signs:** Accidental navigation when trying to select

### Pitfall 4: Patch Without Refresh

**What goes wrong:** New/edited record doesn't appear in gallery after save
**Why it happens:** Gallery still shows cached data; SharePoint not refreshed
**How to avoid:** Call Refresh(Workers) after Patch, or navigate away and back
**Warning signs:** "Save successful" but record not visible

### Pitfall 5: LookUp for Status in Large Galleries

**What goes wrong:** Gallery scrolling becomes slow/laggy
**Why it happens:** LookUp executes for every visible row; expensive with large Shifts list
**How to avoid:** For small datasets (<500 workers), accept the performance hit. For larger sets, consider pre-calculating status via AddColumns or a collection.
**Warning signs:** Sluggish scrolling, delayed rendering

### Pitfall 6: Missing Back Navigation from Form

**What goes wrong:** User stuck on form screen after cancel/save
**Why it happens:** Forgot to add Back() or Navigate() after Patch/cancel
**How to avoid:** Always include navigation in submit OnSelect and cancel OnSelect
**Warning signs:** User feedback "can't go back"

## Code Examples

Verified patterns for entity management implementation:

### Complete Worker Browse Screen Gallery

```powerfx
// galWorkers Items property
// Combines search filter with showing all when search is empty
If(
    IsBlank(txtWorkerSearch.Text),
    Workers,
    Filter(
        Workers,
        StartsWith(Title, txtWorkerSearch.Text) ||
        StartsWith(employee_id, txtWorkerSearch.Text)
    )
)

// galWorkers OnSelect property
Navigate(
    scrWorkerDetail,
    ScreenTransition.Cover,
    { locSelectedWorker: ThisItem }
)

// Inside gallery template:
// lblWorkerName.Text
ThisItem.Title

// lblEmployeeId.Text
ThisItem.employee_id

// lblWorkerStatus.Text (shows current status)
With(
    {
        activeShift: LookUp(
            Shifts,
            Worker.Id = ThisItem.ID && IsBlank(clock_out)
        )
    },
    If(
        !IsBlank(activeShift),
        activeShift.Warehouse.Value,
        "Off"
    )
)

// cirStatusIndicator.Fill (green if active, gray if not)
If(
    !IsBlank(LookUp(Shifts, Worker.Id = ThisItem.ID && IsBlank(clock_out))),
    RGBA(40, 167, 69, 1),
    RGBA(150, 150, 150, 1)
)
```

### Add Worker Button

```powerfx
// btnAddWorker.OnSelect
Navigate(
    scrWorkerForm,
    ScreenTransition.Cover,
    { locSelectedWorker: Blank() }
)
```

### Worker Detail Screen

```powerfx
// btnBack.OnSelect
Back()

// btnEdit.OnSelect
Navigate(
    scrWorkerForm,
    ScreenTransition.Cover,
    { locSelectedWorker: locSelectedWorker }
)

// lblDetailName.Text
locSelectedWorker.Title

// lblDetailEmployeeId.Text
"Employee ID: " & locSelectedWorker.employee_id

// lblDetailAge.Text
"Age: " & locSelectedWorker.age

// lblCurrentStatus.Text
With(
    {
        activeShift: LookUp(
            Shifts,
            Worker.Id = locSelectedWorker.ID && IsBlank(clock_out)
        )
    },
    If(
        !IsBlank(activeShift),
        "Currently working at " & activeShift.Warehouse.Value &
        " (since " & Text(activeShift.clock_in, "h:mm AM/PM") & ")",
        "Not currently clocked in"
    )
)
```

### Worker Add/Edit Form

```powerfx
// lblFormTitle.Text
If(IsBlank(locSelectedWorker), "Add Worker", "Edit Worker")

// txtName.Default
If(IsBlank(locSelectedWorker), "", locSelectedWorker.Title)

// txtEmployeeId.Default
If(IsBlank(locSelectedWorker), "", locSelectedWorker.employee_id)

// txtAge.Default
If(IsBlank(locSelectedWorker), "", Text(locSelectedWorker.age))

// txtName.BorderColor (validation visual)
If(IsBlank(txtName.Text), RGBA(220, 53, 69, 1), RGBA(200, 200, 200, 1))

// btnSubmit.DisplayMode
If(
    IsBlank(txtName.Text) || IsBlank(txtEmployeeId.Text),
    DisplayMode.Disabled,
    DisplayMode.Edit
)

// btnSubmit.OnSelect
If(
    IsBlank(locSelectedWorker),
    // Create new worker
    Patch(
        Workers,
        Defaults(Workers),
        {
            Title: txtName.Text,
            employee_id: txtEmployeeId.Text,
            age: Value(txtAge.Text)
        }
    ),
    // Update existing worker
    Patch(
        Workers,
        locSelectedWorker,
        {
            Title: txtName.Text,
            employee_id: txtEmployeeId.Text,
            age: Value(txtAge.Text)
        }
    )
);
Notify("Worker saved successfully", NotificationType.Success);
Back()

// btnCancel.OnSelect
Back()
```

### Warehouse Browse Gallery

```powerfx
// galWarehouses Items property (reuse staffing calculation from dashboard)
AddColumns(
    If(
        IsBlank(txtWarehouseSearch.Text),
        Warehouses,
        Filter(Warehouses, StartsWith(Title, txtWarehouseSearch.Text))
    ),
    "ActiveCount",
    CountRows(Filter(Shifts, IsBlank(clock_out) && Warehouse.Id = ID)),
    "StaffingPct",
    If(
        min_required = 0,
        100,
        Round(
            CountRows(Filter(Shifts, IsBlank(clock_out) && Warehouse.Id = ID))
            / min_required * 100,
            0
        )
    )
)

// galWarehouses OnSelect
Navigate(
    scrWarehouseDetail,
    ScreenTransition.Cover,
    { locSelectedWarehouse: ThisItem }
)
```

### Warehouse Detail with Current Workers

```powerfx
// lblWarehouseName.Text
locSelectedWarehouse.Title

// lblLocation.Text
locSelectedWarehouse.location

// lblCapacity.Text
"Capacity: " & locSelectedWarehouse.ActiveCount & " / " & locSelectedWarehouse.capacity

// galCurrentWorkers.Items (workers currently clocked in at this warehouse)
Filter(
    Shifts,
    Warehouse.Id = locSelectedWarehouse.ID && IsBlank(clock_out)
)

// Inside galCurrentWorkers template:
// lblWorkerName.Text
ThisItem.Worker.Value

// lblShiftDuration.Text
With(
    { mins: DateDiff(ThisItem.clock_in, gblCurrentTime, TimeUnit.Minutes) },
    Text(RoundDown(mins / 60, 0), "0") & ":" & Text(Mod(mins, 60), "00")
)
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Search() function for text | Filter + StartsWith | Current | Delegable search for SharePoint |
| Set + Navigate separately | Navigate with context | Current | Cleaner, atomic operation |
| Form control only | Patch forms for flexibility | Current | Better layouts, more skill demonstration |
| Classic controls | Modern controls | 2024+ | Better theming, accessibility |
| Manual validation alerts | Notify() + DisplayMode | Current | Better UX, non-blocking feedback |

**Deprecated/outdated:**
- **Search() for SharePoint lists:** Use Filter + StartsWith for delegation support.
- **App.OnStart for variable initialization:** Use screen OnVisible instead for better performance.

## Open Questions

Things that need validation during implementation:

1. **LookUp Performance for Worker Status**
   - What we know: Each gallery row calls LookUp to check active shift status
   - What's unclear: Performance impact with current dataset size
   - Recommendation: Implement straightforward LookUp; optimize only if performance issues observed

2. **Navigation Stack Depth**
   - What we know: Workers > Detail > Edit creates 3-screen stack
   - What's unclear: Whether Back() returns correctly from Edit after Save
   - Recommendation: Test Back() behavior; may need explicit Navigate to Detail after Save

3. **Search Input Debounce**
   - What we know: Search fires on every keystroke
   - What's unclear: Whether this causes performance issues with StartsWith filter
   - Recommendation: Use default behavior (delegable filter is fast); add delay only if needed

4. **Warehouse Screen Reuse of Dashboard Patterns**
   - What we know: Warehouse browse is similar to dashboard warehouse gallery
   - What's unclear: Whether to refactor into shared component or duplicate
   - Recommendation: Duplicate for now (components can't Navigate); refactor in polish phase if needed

## Sources

### Primary (HIGH confidence)
- [Microsoft Learn - Filter, Search, and LookUp Functions](https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-filter-lookup) - Delegation, StartsWith, Filter syntax
- [Microsoft Learn - Patch Function](https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-patch) - Create/update records
- [Microsoft Learn - Back and Navigate Functions](https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-navigate) - Navigation with context variables
- [Microsoft Learn - Add and Navigate Screens](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/add-screen-context-variables) - Screen patterns

### Secondary (MEDIUM confidence)
- [Matthew Devaney - Everything About Patch Forms](https://www.matthewdevaney.com/everything-you-need-to-know-about-power-apps-patch-forms/) - Patch form patterns
- [Matthew Devaney - Form Validation](https://www.matthewdevaney.com/how-to-validate-a-power-apps-form-before-submission/) - Validation patterns
- [Matthew Devaney - Search Delegation Workarounds](https://www.matthewdevaney.com/power-apps-search-function-delegation-warning-workarounds/) - StartsWith pattern
- [SPGuides - Filter Gallery by Lookup Column](https://www.spguides.com/filter-power-apps-gallery-by-sharepoint-lookup-column/) - Related records patterns
- [Collab365 - Parent/Child PowerApp](https://collab365.com/powerapps-and-related-lists/) - Parent-child relationships

### Tertiary (LOW confidence)
- Community forum discussions on navigation patterns - Specific to use cases
- Power Users community on gallery performance - Dataset-dependent

## Metadata

**Confidence breakdown:**
- Browse/search patterns: HIGH - Official Microsoft documentation, verified patterns
- Navigate with context: HIGH - Official documentation with examples
- Patch forms: HIGH - Official documentation + verified community patterns
- Form validation: HIGH - Well-documented pattern with multiple sources
- Worker status LookUp: MEDIUM - Pattern is correct, performance needs validation
- Related records gallery: HIGH - Standard filter pattern, well-documented

**Research date:** 2026-01-19
**Valid until:** 2026-04-19 (90 days - Canvas app patterns are stable)
