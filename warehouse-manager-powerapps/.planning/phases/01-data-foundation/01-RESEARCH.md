# Phase 1: Data Foundation - Research

**Researched:** 2026-01-18
**Domain:** Microsoft Dataverse (table design, relationships, formula columns, security roles)
**Confidence:** HIGH

## Summary

This research covers creating a Dataverse data model for a warehouse management system. The data model includes Worker, Warehouse, and Shift tables with lookup relationships, formula columns for duration calculations, and security roles for access control.

Dataverse provides enterprise-grade relational data storage with built-in security, relationships, and calculated columns. Formula columns (Power Fx) replace legacy calculated columns and support date/time arithmetic needed for shift duration calculations. Security roles follow a privilege-based model with granular CRUD permissions per table.

**Primary recommendation:** Use the Power Apps Developer Plan to create a free developer environment with full Dataverse access. This sidesteps potential M365 Education license limitations and provides a proper sandbox for development.

## Standard Stack

The established approach for Dataverse data modeling:

### Core Components
| Component | Version/Type | Purpose | Why Standard |
|-----------|--------------|---------|--------------|
| Dataverse | Current (2025+) | Relational data storage | Built-in relationships, security, formula columns |
| Power Fx | Formula columns | Calculated values | Replaces legacy calculated columns, Excel-like syntax |
| Security Roles | Role-based | Access control | Granular CRUD per table, cumulative permissions |

### Supporting Components
| Component | Purpose | When to Use |
|-----------|---------|-------------|
| Publisher Prefix | Table/column namespacing | Always - prevents naming conflicts |
| Solutions | Package deployments | Group all tables, security roles, relationships |
| Lookup Columns | Table relationships | When tables need referential integrity |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Formula columns | Legacy calculated columns | Formula columns are the current standard; calculated columns being deprecated |
| Custom security roles | Predefined roles | Custom gives precise control; predefined may over-grant |
| Dataverse | SharePoint lists | SharePoint lacks relationships, formula columns, proper security model |

**Environment Setup:**
1. Sign up for Power Apps Developer Plan at https://powerapps.microsoft.com/developerplan
2. Create a developer environment in Power Platform admin center
3. Create a solution with custom publisher prefix (e.g., "wm" for warehouse manager)

## Architecture Patterns

### Recommended Table Structure

```
Tables:
├── wm_Worker           # Employee data
│   ├── wm_workerid (PK)
│   ├── wm_name
│   ├── wm_employeeid
│   └── wm_age
│
├── wm_Warehouse        # Warehouse locations
│   ├── wm_warehouseid (PK)
│   ├── wm_name
│   ├── wm_location
│   ├── wm_capacity
│   └── wm_minrequired
│
└── wm_Shift            # Clock records
    ├── wm_shiftid (PK)
    ├── wm_workerid (Lookup → Worker)
    ├── wm_warehouseid (Lookup → Warehouse)
    ├── wm_clockin (DateTime, User Local)
    ├── wm_clockout (DateTime, User Local)
    ├── wm_expectedhours
    ├── wm_notes
    ├── wm_durationhours (Formula)
    └── wm_isovertime (Formula)
```

### Pattern 1: Naming Conventions

**What:** Consistent naming for tables, columns, and relationships
**When to use:** Always - from project start
**Example:**

```
Publisher prefix: wm_ (warehouse manager)

Table naming:
- Display name: Worker (singular, title case)
- Logical name: wm_worker (prefix + lowercase)

Column naming:
- Display name: Employee ID (readable)
- Logical name: wm_employeeid (prefix + lowercase, no spaces)

Lookup column naming:
- Display name: Worker
- Logical name: wm_workerid (suffix with "id")

Relationship naming:
- wm_shift_N1_worker (tablename_cardinality_relatedtable)
```

Source: [Microsoft Learn - Naming Conventions](https://learn.microsoft.com/en-us/microsoft-365/community/cds-and-model-driven-apps-standards-and-naming-conventions)

### Pattern 2: DateTime Behavior Configuration

**What:** Selecting the correct DateTime behavior for clock in/out fields
**When to use:** Any DateTime column that tracks real-world events across time zones
**Critical decision:**

| Behavior | Use Case | Clock In/Out? |
|----------|----------|---------------|
| User Local | Times that adjust to user's timezone | YES - recommended |
| Time Zone Independent | Times that stay constant regardless of viewer | No |
| Date Only | Calendar dates without time component | No |

**Why User Local:** Workers clock in at their local time. If a worker in New York clocks in at 9:00 AM EST, that should display as 9:00 AM to other New York users but 6:00 AM to users in Los Angeles. This maintains accurate local business context.

Source: [Microsoft Learn - DateTime Behavior](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/behavior-format-date-time-field)

### Pattern 3: Formula Column for Duration

**What:** Calculating shift duration in hours
**When to use:** When clock_out is populated
**Formula:**

```powerfx
// Duration in decimal hours
// Both clock_in and clock_out must be User Local behavior
If(
    IsBlank('Clock Out'),
    Blank(),
    DateDiff('Clock In', 'Clock Out', TimeUnit.Minutes) / 60
)
```

**Configuration:**
- Data type: fx Formula
- Result type: Decimal Number
- Precision: 2 decimal places

**Important:** The DateDiff function only works between columns of the SAME DateTime behavior. Both clock_in and clock_out must be User Local.

Source: [Microsoft Learn - Formula Columns](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/formula-columns)

### Pattern 4: Formula Column for Overtime Flag

**What:** Boolean indicating shift exceeds 8 hours
**When to use:** After duration is calculable
**Formula:**

```powerfx
// Returns Yes/No (Boolean)
If(
    IsBlank('Clock Out'),
    false,
    DateDiff('Clock In', 'Clock Out', TimeUnit.Hours) > 8
)
```

**Configuration:**
- Data type: fx Formula
- Result type: Yes/No (Boolean)

**Alternative approach (if referencing duration column):**
```powerfx
If(
    IsBlank('Duration Hours'),
    false,
    'Duration Hours' > 8
)
```

Source: [Microsoft Learn - Formula Reference](https://learn.microsoft.com/en-us/power-platform/power-fx/formula-reference-formula-columns)

### Pattern 5: Security Role Structure

**What:** Two-tier access control (Manager vs Worker)
**When to use:** When different user groups need different access levels

| Role | Worker Table | Warehouse Table | Shift Table |
|------|--------------|-----------------|-------------|
| Manager | Full CRUD (Organization) | Full CRUD (Organization) | Full CRUD (Organization) |
| Worker | Read (Organization) | Read (Organization) | Read Own, Create |

**Privilege Levels:**
- **Organization:** Access all records regardless of owner
- **Business Unit:** Access records in user's business unit
- **User:** Access only records owned by user or shared with user
- **None:** No access

Source: [Microsoft Learn - Security Roles](https://learn.microsoft.com/en-us/power-platform/admin/security-roles-privileges)

### Anti-Patterns to Avoid

- **Working outside solutions:** Creates "crXXX_" prefix instead of your custom prefix; makes deployment difficult
- **Changing DateTime behavior after creation:** One-way operation that can corrupt data
- **Mixing DateTime behaviors in DateDiff:** Causes "operation cannot be performed on values of different behavior" error
- **Using Now()/UTCNow() with User Local columns:** These return Time Zone Independent values; incompatible for DateDiff

## Don't Hand-Roll

Problems that have existing Dataverse solutions:

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Calculated fields | Custom plugin/flow | Formula columns | Built-in, real-time calculation, no code |
| Access control | Custom logic in app | Security roles | Enterprise-grade, auditable, inherited |
| Referential integrity | Manual validation | Lookup relationships | Cascade behavior, enforced at data layer |
| Unique identifiers | Custom ID generation | Autonumber column | Built-in, gap-free option available |
| Data validation | App-side only | Column constraints | Enforced at database level |

**Key insight:** Dataverse is not just a database - it includes business logic, security, and validation. Leverage these instead of building in the app layer.

## Common Pitfalls

### Pitfall 1: DateTime Behavior Mismatch in Formula Columns

**What goes wrong:** DateDiff formula fails with "This operation cannot be performed on values of different Date Time Behaviors"
**Why it happens:** Mixing User Local columns with UTCNow() or Time Zone Independent columns
**How to avoid:** Ensure all DateTime columns in a DateDiff formula have identical behavior (all User Local for clock in/out)
**Warning signs:** Formula column shows error icon or blank values unexpectedly

### Pitfall 2: Publisher Prefix Lock-In

**What goes wrong:** Tables created with wrong publisher prefix; can't be renamed
**Why it happens:** Creating tables outside a solution or with default publisher
**How to avoid:**
1. Create solution with custom publisher FIRST
2. Create ALL tables within that solution
3. Never use the "default" publisher
**Warning signs:** Tables named "crXXX_" instead of your chosen prefix

### Pitfall 3: M365 Education License Limitations

**What goes wrong:** Cannot create Dataverse environment or custom tables
**Why it happens:** Base M365 Education licenses include limited Dataverse capabilities
**How to avoid:** Use Power Apps Developer Plan (free, includes full Dataverse)
**Warning signs:** "You need a Power Apps license" errors, missing "Create" buttons

### Pitfall 4: Lookup Relationship Direction Confusion

**What goes wrong:** Lookup column appears on wrong table
**Why it happens:** Confusion between Many-to-One (creates lookup on current table) and One-to-Many (creates lookup on related table)
**How to avoid:** For Shift -> Worker relationship, create Many-to-One from Shift table, selecting Worker as related table
**Warning signs:** Cannot find the lookup column where expected

### Pitfall 5: Formula Column Limitations

**What goes wrong:** Cannot trigger workflow, use in rollup, or reference across tables
**Why it happens:** Formula columns are calculated at read time, not stored
**How to avoid:** Use calculated columns if you need workflow triggers (though these are deprecated); plan for limitations
**Warning signs:** Power Automate triggers don't fire on formula column changes

## Code Examples

Verified patterns from official sources:

### Creating a Lookup Column (Many-to-One Relationship)

```
Steps in Power Apps Maker Portal:
1. Navigate to Tables > Shift table
2. Select "Relationships" area
3. Click "Add relationship" > "Many-to-one"
4. Related table: Worker
5. Lookup column name: Worker (Display), wm_workerid (Logical)
6. Relationship behavior: Referential (default)
7. Save
```

Source: [Microsoft Learn - Create Lookup](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/data-platform-entity-lookup)

### Duration Formula Column

```powerfx
// Column: Duration Hours
// Type: fx Formula, Decimal Number, Precision 2

If(
    IsBlank('Clock Out'),
    Blank(),
    Round(DateDiff('Clock In', 'Clock Out', TimeUnit.Minutes) / 60, 2)
)
```

### Overtime Flag Formula Column

```powerfx
// Column: Is Overtime
// Type: fx Formula, Yes/No (Boolean)

If(
    IsBlank('Clock Out'),
    false,
    DateDiff('Clock In', 'Clock Out', TimeUnit.Hours) > 8
)
```

### Security Role Configuration

```
Create custom security role "Warehouse Manager":
1. Admin center > Environments > [env] > Settings > Security roles
2. Create new role based on "Basic User"
3. Configure table permissions:

   Worker table:
   - Create: Organization
   - Read: Organization
   - Write: Organization
   - Delete: Organization
   - Append: Organization
   - Append To: Organization

   (Repeat for Warehouse and Shift tables)

Create custom security role "Warehouse Worker":
1. Create new role based on "Basic User"
2. Configure table permissions:

   Worker table:
   - Read: Organization

   Warehouse table:
   - Read: Organization

   Shift table:
   - Create: User
   - Read: User (own records only)
   - Write: User (own records only)
```

Source: [Microsoft Learn - Security Role Configuration](https://learn.microsoft.com/en-us/power-platform/admin/database-security)

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Calculated columns | Formula columns (Power Fx) | 2022+ | More functions, Excel-like syntax |
| Manual entity metadata | Maker portal table designer | Current | No-code table creation |
| XRM SDK for relationships | Portal relationship editor | Current | Visual relationship management |

**Deprecated/outdated:**
- **Calculated columns:** Being replaced by formula columns; still functional but formula columns are recommended
- **Working outside solutions:** Always use solutions for ALM and proper prefix control

## Open Questions

Things that need validation during implementation:

1. **School M365 Account Dataverse Access**
   - What we know: Base M365 Education may have limited Dataverse capabilities
   - What's unclear: Exact feature availability varies by institution's license tier
   - Recommendation: Test in the actual school account first; fall back to Power Apps Developer Plan if blocked

2. **Formula Column Real-Time Update**
   - What we know: Formula columns calculate at read time
   - What's unclear: Exact refresh behavior in Canvas Apps (may need explicit Refresh())
   - Recommendation: Test duration display updates after clock-out; add Refresh() if needed

3. **Security Role Inheritance with Teams**
   - What we know: Roles can be assigned to teams, inherited by members
   - What's unclear: Whether school environment has team management capabilities
   - Recommendation: Start with direct user-role assignment; add teams if needed

## Sources

### Primary (HIGH confidence)
- [Microsoft Learn - Formula Columns](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/formula-columns) - Formula syntax, limitations, data types
- [Microsoft Learn - Formula Reference](https://learn.microsoft.com/en-us/power-platform/power-fx/formula-reference-formula-columns) - Complete function list including DateDiff
- [Microsoft Learn - Lookup Relationships](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/data-platform-entity-lookup) - Creating lookup columns
- [Microsoft Learn - Security Roles](https://learn.microsoft.com/en-us/power-platform/admin/security-roles-privileges) - Privilege levels, CRUD permissions
- [Microsoft Learn - DateTime Behavior](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/behavior-format-date-time-field) - User Local vs Date Only
- [Microsoft Learn - Naming Conventions](https://learn.microsoft.com/en-us/microsoft-365/community/cds-and-model-driven-apps-standards-and-naming-conventions) - Table/column naming standards
- [Microsoft Learn - Power Apps Developer Plan](https://learn.microsoft.com/en-us/power-platform/developer/plan) - Free developer environment details

### Secondary (MEDIUM confidence)
- [Telstra Purple - Naming Conventions Guide](https://purple.telstra.com/blog/guide-to-dataverse-naming-conventions-and-best-practices) - Community best practices, verified against Microsoft docs
- [Power Apps Guide - Duration Calculations](https://powerappsguide.com/blog/post/dataverse-how-to-calculate-durations-with-calcaulated-columns) - Practical DateDiff examples
- [Aric Levin - DateDiff Formula Columns](https://www.ariclevin.com/powerapps/post/calculation-of-datediff-formula-columns/) - DateTime behavior workarounds

### Tertiary (LOW confidence)
- Community forum discussions on licensing - Varies by organization; validate in your environment

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - Official Microsoft documentation covers all components
- Architecture patterns: HIGH - Based on Microsoft-published best practices and naming conventions
- Pitfalls: HIGH - Documented in official troubleshooting guides and verified by community experience
- Formula syntax: HIGH - Verified against official Power Fx reference
- Security roles: HIGH - Official admin center documentation
- M365 Education licensing: MEDIUM - General guidance; specific availability varies by institution

**Research date:** 2026-01-18
**Valid until:** 2026-04-18 (90 days - Dataverse is stable, major changes are announced)
