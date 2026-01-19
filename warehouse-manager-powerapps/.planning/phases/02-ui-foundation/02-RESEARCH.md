# Phase 2: UI Foundation - Research

**Researched:** 2026-01-18
**Domain:** Power Apps Canvas App responsive design, navigation components, SharePoint permissions
**Confidence:** HIGH

## Summary

This research covers establishing the UI foundation for a Power Apps Canvas App connecting to SharePoint Lists. The focus is on responsive design patterns for tablet (1024px) and desktop (1920px), creating a reusable navigation component, and configuring SharePoint permissions for access control.

Power Apps Canvas Apps support responsive design through containers (horizontal/vertical), the SizeBreakpoints property, and screen formulas. Components enable reusable UI elements like navigation menus. SharePoint permissions can be configured through custom permission levels to restrict direct list access while allowing Power Apps interaction.

**Primary recommendation:** Use the Sidebar screen template as a starting point, with a horizontal container layout that has a fixed-width sidebar for navigation and a flexible main content area. Disable "Scale to fit" and configure responsive formulas using Parent.Width and Parent.Size properties.

## Standard Stack

The established approach for responsive Canvas App development:

### Core Components
| Component | Version/Type | Purpose | Why Standard |
|-----------|--------------|---------|--------------|
| Horizontal Container | Modern control | Main responsive layout | Auto-positions children, flexible sizing |
| Vertical Container | Modern control | Stacked layouts within sections | Works with horizontal for grid-like layouts |
| Screen.Size | Property | Breakpoint detection | Maps to ScreenSize enum (Small, Medium, Large, ExtraLarge) |
| Canvas Component | Built-in | Reusable navigation menu | Encapsulates UI, works across screens |
| Modern Controls | Fluent 2 | Buttons, icons, text | Consistent theming, better UX |

### Supporting Components
| Component | Purpose | When to Use |
|-----------|---------|-------------|
| Gallery control | Navigation item list | Inside navigation component |
| App.Theme | Theming | Consistent colors across app |
| ScreenTransition | Navigation effects | When moving between screens |
| App.Formulas | Named formulas | Global calculations, menu data |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Containers | Manual X/Y positioning | Containers auto-layout; manual requires formulas for each control |
| Components | Copy/paste controls | Components update everywhere; copy/paste requires manual sync |
| App.Formulas | App.OnStart | App.Formulas are declarative and always available; OnStart has timing dependencies |

**Setup Configuration:**
```
Settings > Display:
- Scale to fit: OFF
- Lock aspect ratio: OFF
- Lock orientation: OFF (if supporting both orientations)
```

## Architecture Patterns

### Recommended Screen Structure

```
Screen
├── conMainLayout (Horizontal Container)
│   ├── conSidebar (Vertical Container, fixed width)
│   │   ├── imgLogo
│   │   ├── cmpNavMenu (Navigation Component)
│   │   └── lblUserInfo
│   │
│   └── conContent (Vertical Container, flexible width)
│       ├── conHeader (Horizontal Container, fixed height)
│       │   ├── lblScreenTitle
│       │   └── conHeaderActions
│       │
│       └── conBody (Vertical Container, flexible height)
│           └── [Screen-specific content]
```

### Pattern 1: Responsive Root Layout

**What:** Top-level container that fills the screen and distributes space
**When to use:** Every screen as the foundation
**Example:**

```powerfx
// conMainLayout (Horizontal Container) properties:
X:          0
Y:          0
Width:      Parent.Width
Height:     Parent.Height
Gap:        0
```

Source: [Microsoft Learn - Create Responsive Layouts](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/create-responsive-layout)

### Pattern 2: Fixed Sidebar + Flexible Content

**What:** Navigation sidebar with fixed width, content area takes remaining space
**When to use:** Dashboard-style apps with persistent navigation
**Example:**

```powerfx
// conSidebar (Vertical Container) properties:
Flexible width:     false
Width:              250        // Fixed 250px sidebar
Fill:               RGBA(36, 36, 36, 1)  // Dark background
PaddingTop:         20
PaddingLeft:        20
PaddingRight:       20
PaddingBottom:      20
Gap:                16

// conContent (Vertical Container) properties:
Flexible width:     true
Fill portions:      1          // Takes all remaining space
VerticalOverflow:   Scroll
```

Source: [Microsoft Learn - Building Responsive Canvas Apps](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/build-responsive-apps)

### Pattern 3: Navigation Component with Current Screen Highlighting

**What:** Reusable component that shows menu items and highlights current screen
**When to use:** Any app with multiple screens needing consistent navigation
**Component properties:**

```
Input Properties:
- Items: Table         // Menu items with Screen, Title, Icon columns
- CurrentScreenName: Text    // Passed from screen, e.g., "DashboardScreen"
- SelectedFill: Color        // Highlight color for active item
- HoverFill: Color           // Hover state color

Output Properties:
- Selected: Record           // Currently selected menu item
```

**Usage on each screen:**

```powerfx
// Insert cmpNavMenu on screen
cmpNavMenu.CurrentScreenName:   "DashboardScreen"  // Hard-coded per screen
cmpNavMenu.Items:               colNavItems        // Global collection or App.Formulas
```

Source: [Matthew Devaney - Power Apps Navigation Menu Component](https://www.matthewdevaney.com/power-apps-navigation-menu-component/)

### Pattern 4: Global Menu Data via App.Formulas

**What:** Define navigation items once, use everywhere
**When to use:** To avoid duplicating menu configuration
**Example:**

```powerfx
// In App.Formulas (select App object, then Formulas property)
NavItems = Table(
    { Title: "Dashboard",   Screen: DashboardScreen,    Icon: Icon.Home },
    { Title: "Workers",     Screen: WorkersScreen,      Icon: Icon.People },
    { Title: "Warehouses",  Screen: WarehousesScreen,   Icon: Icon.Building },
    { Title: "Shifts",      Screen: ShiftsScreen,       Icon: Icon.Clock }
);
```

Source: [Microsoft Power Platform Blog - App.StartScreen](https://www.microsoft.com/en-us/power-platform/blog/power-apps/app-startscreen-a-new-declarative-alternative-to-navigate-in-app-onstart/)

### Pattern 5: Screen Size Breakpoints

**What:** Adapt layout based on device/window size
**When to use:** When UI needs to differ between tablet and desktop
**Default breakpoints:**

| Width Range | Size Value | ScreenSize Enum | Device |
|-------------|------------|-----------------|--------|
| < 600       | 1          | ScreenSize.Small | Phone |
| 600-899     | 2          | ScreenSize.Medium | Tablet vertical |
| 900-1199    | 3          | ScreenSize.Large | Tablet horizontal |
| >= 1200     | 4          | ScreenSize.ExtraLarge | Desktop |

**Example formula:**

```powerfx
// Adjust sidebar width based on screen size
If(
    Parent.Size >= ScreenSize.ExtraLarge,
    300,    // Wider sidebar on desktop
    200     // Narrower on tablet
)

// Show/hide elements based on size
Visible: Parent.Size >= ScreenSize.Large
```

Source: [Microsoft Learn - Create Responsive Layouts](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/create-responsive-layout)

### Anti-Patterns to Avoid

- **Using App.OnStart for Navigate:** Navigate in OnStart is retired. Use StartScreen property instead.
- **Manual X/Y positioning in containers:** Container children don't need X/Y; let the container position them.
- **Using UpdateContext in components:** Not supported. Use Set() function instead (component-scoped).
- **Hardcoding screen names in component:** Pass CurrentScreenName as input property to enable highlighting.
- **Scale to fit ON:** Prevents true responsive behavior; turn it OFF.

## Don't Hand-Roll

Problems that have existing Power Apps solutions:

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Responsive layout | Manual X/Y formulas for every control | Horizontal/Vertical Containers | Containers handle positioning automatically |
| Navigation highlighting | If/Then logic duplicated on each screen | Component with CurrentScreenName input | Single component, consistent behavior |
| Menu data | Hardcoded values on each screen | App.Formulas (NavItems) | Define once, use everywhere |
| Screen transitions | Custom animations | Navigate() with ScreenTransition | Built-in, optimized animations |
| Theming | Manual color codes | Modern themes + App.Theme | Centralized styling, automatic updates |

**Key insight:** Power Apps containers and components eliminate most of the manual layout work. Don't fight the platform by manually positioning controls.

## Common Pitfalls

### Pitfall 1: Scale to Fit Left Enabled

**What goes wrong:** App scales uniformly instead of responding to screen size; layouts don't adapt
**Why it happens:** Default setting is ON; makers forget to disable it
**How to avoid:** First step in any responsive app: Settings > Display > Scale to fit: OFF
**Warning signs:** App looks the same size on all devices; content is tiny on large screens or huge on small screens

### Pitfall 2: Navigate in App.OnStart

**What goes wrong:** App loads slowly or shows wrong first screen
**Why it happens:** Using retired pattern; Navigate forces OnStart to complete before displaying
**How to avoid:** Use App.StartScreen property to set initial screen declaratively
**Warning signs:** Slow app load, brief flash of wrong screen

### Pitfall 3: Component Can't Access App.ActiveScreen

**What goes wrong:** Navigation component doesn't know current screen for highlighting
**Why it happens:** Components can't use App.ActiveScreen.Name directly
**How to avoid:** Create CurrentScreenName input property; set it on each screen instance
**Warning signs:** Active screen never highlighted, or all screens appear active

### Pitfall 4: Container Child Controls Invisible

**What goes wrong:** Controls added to container don't appear
**Why it happens:** Child controls default to 0 size; need to set Flexible width/height or explicit size
**How to avoid:** Set Flexible width: true and Align: Stretch for auto-sizing children
**Warning signs:** Container visible but appears empty; controls exist in tree but not on canvas

### Pitfall 5: Using UpdateContext in Components

**What goes wrong:** Formula error "UpdateContext is not supported in components"
**Why it happens:** Components have different variable scope than screens
**How to avoid:** Use Set() function instead; variables are component-instance scoped
**Warning signs:** Red error on formula bar, component doesn't function

### Pitfall 6: SharePoint Direct Access Still Possible

**What goes wrong:** Users with Power Apps access can still edit SharePoint list directly
**Why it happens:** Standard Contribute permission includes SharePoint UI access
**How to avoid:** Create custom permission level without "View Application Pages" permission
**Warning signs:** Users can browse to SharePoint site and edit list items directly

## Code Examples

Verified patterns from official sources:

### Navigate Function Syntax

```powerfx
// Basic navigation
Navigate( DashboardScreen )

// With transition effect
Navigate( WorkersScreen, ScreenTransition.Fade )

// With context variables
Navigate( WorkerDetailScreen, ScreenTransition.Cover, { SelectedWorkerID: ThisItem.ID } )

// All transition options:
// ScreenTransition.None (default)
// ScreenTransition.Fade
// ScreenTransition.Cover
// ScreenTransition.CoverRight
// ScreenTransition.UnCover
// ScreenTransition.UnCoverRight
```

Source: [Microsoft Learn - Back and Navigate Functions](https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-navigate)

### Navigation Gallery OnSelect

```powerfx
// In navigation component gallery OnSelect:
Navigate(
    ThisItem.Screen,
    ScreenTransition.Fade
)
```

### Current Screen Highlighting

```powerfx
// In navigation gallery item template, TemplateFill property:
If(
    ThisItem.Title = cmpNavMenu.CurrentScreenName,
    cmpNavMenu.SelectedFill,
    If(
        ThisItem.IsHovered,
        cmpNavMenu.HoverFill,
        Transparent
    )
)
```

### Responsive Container Setup

```powerfx
// Root horizontal container (fills screen)
conMainLayout:
    X:              0
    Y:              0
    Width:          Parent.Width
    Height:         Parent.Height
    Direction:      Horizontal
    Gap:            0

// Fixed sidebar
conSidebar:
    Flexible width: false
    Width:          If(Parent.Size >= ScreenSize.ExtraLarge, 280, 220)
    Align (vertical): Stretch
    Gap:            16
    PaddingTop:     24
    PaddingLeft:    16
    PaddingRight:   16
    PaddingBottom:  24

// Flexible content area
conContent:
    Flexible width:     true
    Fill portions:      1
    Align (vertical):   Stretch
    Gap:                20
    PaddingTop:         24
    PaddingLeft:        24
    PaddingRight:       24
    PaddingBottom:      24
    VerticalOverflow:   Scroll
```

Source: [Microsoft Learn - Horizontal Container Control](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/controls/control-horizontal-container)

### App.Formulas for Navigation Data

```powerfx
// Select App object in tree view, then edit Formulas property:
NavItems = Table(
    { Title: "Dashboard", ScreenName: "DashboardScreen", Icon: Icon.Home },
    { Title: "Workers", ScreenName: "WorkersScreen", Icon: Icon.People },
    { Title: "Warehouses", ScreenName: "WarehousesScreen", Icon: Icon.Building }
);
```

### SharePoint Custom Permission Level

```
Steps to create restricted permission level:
1. Site Settings > Site Permissions > Advanced permissions settings
2. Click "Permission Levels" in ribbon
3. Click on "Contribute" to view it
4. Click "Copy Permission Level"
5. Name: "PowerApps Only"
6. UNCHECK these permissions:
   - View Application Pages
   - Browse Directories
   - Use Remote Interfaces
7. Click Create
8. Create SharePoint group with this permission level
9. Add Power Apps users to this group
10. Remove users from Members/other groups with broader access
```

Source: [Platforms of Power - How to Secure SharePoint Lists](https://platformsofpower.net/how-to-secure-sharepoint-lists-used-for-power-apps/)

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| App.OnStart with Navigate | App.StartScreen property | 2023+ | Faster app load, no timing issues |
| Manual X/Y formulas | Container controls | 2022+ | Automatic responsive layouts |
| Classic controls | Modern controls (Fluent 2) | 2024+ | Better theming, consistent UX |
| Screen-level menu duplication | Canvas Components | 2020+ | Single source of truth for navigation |
| Hardcoded breakpoints | App.SizeBreakpoints | Current | Centralized breakpoint configuration |

**Deprecated/outdated:**
- **Navigate in App.OnStart:** Retired. Use App.StartScreen instead.
- **Classic controls without theming:** Still functional, but modern controls recommended for new apps.
- **Scale to fit for responsive apps:** Should be OFF for true responsiveness.

## Open Questions

Things that need validation during implementation:

1. **SharePoint Permission Level Effectiveness**
   - What we know: Custom permission level can remove "View Application Pages" to block UI
   - What's unclear: Whether school M365 account allows custom permission level creation
   - Recommendation: Test permission level creation first; document workaround if blocked

2. **Modern Controls Availability**
   - What we know: Modern controls are GA as of late 2024
   - What's unclear: Whether school environment has modern controls enabled
   - Recommendation: Check Settings > Updates > Modern controls toggle; proceed with classic controls if unavailable

3. **Component Library vs. In-App Components**
   - What we know: Component libraries allow cross-app reuse; in-app components are simpler
   - What's unclear: Whether this app needs cross-app component sharing
   - Recommendation: Start with in-app component for navigation; extract to library later if needed

## Sources

### Primary (HIGH confidence)
- [Microsoft Learn - Create Responsive Layouts](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/create-responsive-layout) - Container properties, breakpoints, formulas
- [Microsoft Learn - Building Responsive Canvas Apps](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/build-responsive-apps) - Container types, layout patterns
- [Microsoft Learn - Horizontal Container Control](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/controls/control-horizontal-container) - All container properties
- [Microsoft Learn - Back and Navigate Functions](https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-navigate) - Navigate syntax, transitions
- [Microsoft Learn - Create Canvas App Component](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/create-component) - Component creation, properties

### Secondary (MEDIUM confidence)
- [Matthew Devaney - Power Apps Navigation Menu Component](https://www.matthewdevaney.com/power-apps-navigation-menu-component/) - Navigation component tutorial, verified patterns
- [Matthew Devaney - Visual Guide to Power Apps Containers](https://www.matthewdevaney.com/a-visual-guide-to-power-apps-containers/) - Container visual examples
- [Platforms of Power - Securing SharePoint Lists for Power Apps](https://platformsofpower.net/how-to-secure-sharepoint-lists-used-for-power-apps/) - Permission level approach
- [Microsoft Power Platform Blog - App.StartScreen](https://www.microsoft.com/en-us/power-platform/blog/power-apps/app-startscreen-a-new-declarative-alternative-to-navigate-in-app-onstart/) - StartScreen pattern

### Tertiary (LOW confidence)
- Community forum discussions on SharePoint permission workarounds - Specific effectiveness varies by tenant

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - Based on official Microsoft documentation
- Architecture patterns: HIGH - Container and component patterns well-documented
- Responsive formulas: HIGH - Official reference with examples
- Navigation component: MEDIUM - Community patterns verified with official docs
- SharePoint permissions: MEDIUM - Known approach, but tenant-specific validation needed

**Research date:** 2026-01-18
**Valid until:** 2026-04-18 (90 days - Canvas app patterns are stable)
