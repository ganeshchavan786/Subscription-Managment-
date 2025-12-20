# Role-Based Permissions - UI Flow

## Visual Navigation Structure

### 🔴 ADMIN ROLE - Full Navigation

```
┌─────────────────────────────────────────────────────────────────┐
│  📦 Subscription SaaS                                          │
│                                                                 │
│  [Home] [Dashboard] [Customers] [Products] [Subscriptions]    │
│  [Reports] [Advanced Reports] [Expiry Report]                  │
│  [Admin] [Users] [👤 Avatar ▼]                                 │
│                                                                 │
│  Avatar Dropdown:                                               │
│  ┌────────────────────────────┐                                 │
│  │ Your profile              │                                 │
│  │ Admin Dashboard           │                                 │
│  │ Users Management          │                                 │
│  │ Settings                  │                                 │
│  │ ────────────────────────  │                                 │
│  │ Sign out                  │                                 │
│  └────────────────────────────┘                                 │
└─────────────────────────────────────────────────────────────────┘
```

**Pages Accessible:**
- ✅ Dashboard
- ✅ Customers (Full CRUD)
- ✅ Products (Full CRUD)
- ✅ Subscriptions (Full CRUD)
- ✅ Reports (All)
- ✅ Advanced Reports (All)
- ✅ Expiry Report
- ✅ Admin Panel (Email Settings, System Settings, Activity Logs)
- ✅ Users Management
- ✅ Profile

---

### 🟡 STAFF ROLE - Limited Navigation

```
┌─────────────────────────────────────────────────────────────────┐
│  📦 Subscription SaaS                                          │
│                                                                 │
│  [Home] [Dashboard] [Customers] [Products] [Subscriptions]    │
│  [Reports] [Advanced Reports] [Expiry Report]                  │
│  [👤 Avatar ▼]                                                 │
│                                                                 │
│  Avatar Dropdown:                                               │
│  ┌────────────────────────────┐                                 │
│  │ Your profile              │                                 │
│  │ Settings                  │                                 │
│  │ ────────────────────────  │                                 │
│  │ Sign out                  │                                 │
│  └────────────────────────────┘                                 │
└─────────────────────────────────────────────────────────────────┘
```

**Pages Accessible:**
- ✅ Dashboard
- ✅ Customers (Full CRUD - can add/edit/delete)
- ✅ Products (Full CRUD - can add/edit/delete)
- ✅ Subscriptions (Full CRUD - can add/edit/delete)
- ✅ Reports (View only - cannot export/delete)
- ✅ Advanced Reports (View only)
- ✅ Expiry Report (View only)
- ❌ Admin Panel (Hidden)
- ❌ Users Management (Hidden)
- ✅ Profile

**Restrictions:**
- Cannot access `/admin` page
- Cannot access `/users` page
- Cannot see "Admin" or "Users" in navigation
- Cannot see "Admin Dashboard" or "Users Management" in dropdown

---

### 🟢 CUSTOMER ROLE - Minimal Navigation

```
┌─────────────────────────────────────────────────────────────────┐
│  📦 Subscription SaaS                                          │
│                                                                 │
│  [Home] [Dashboard] [My Subscriptions] [👤 Avatar ▼]          │
│                                                                 │
│  Avatar Dropdown:                                               │
│  ┌────────────────────────────┐                                 │
│  │ Your profile              │                                 │
│  │ Settings                  │                                 │
│  │ ────────────────────────  │                                 │
│  │ Sign out                  │                                 │
│  └────────────────────────────┘                                 │
└─────────────────────────────────────────────────────────────────┘
```

**Pages Accessible:**
- ✅ Dashboard (Limited stats - only own data)
- ✅ My Subscriptions (Only own subscriptions - View only)
- ✅ Profile (Own profile only)
- ❌ Customers (Hidden)
- ❌ Products (Hidden)
- ❌ Subscriptions Management (Hidden)
- ❌ Reports (Hidden)
- ❌ Advanced Reports (Hidden)
- ❌ Expiry Report (Hidden)
- ❌ Admin Panel (Hidden)
- ❌ Users Management (Hidden)

**Restrictions:**
- Can only view own subscriptions
- Cannot add/edit/delete subscriptions
- Cannot view other customers
- Cannot view products list
- Cannot access any reports
- Cannot access admin features

---

## Page-Level Access Control

### Dashboard Page

**Admin View:**
```
┌─────────────────────────────────────────────────────────┐
│  Dashboard                                              │
├─────────────────────────────────────────────────────────┤
│  Total Customers: 150                                  │
│  Total Products: 25                                     │
│  Active Subscriptions: 320                             │
│  Total Revenue: ₹2,50,000                              │
│                                                         │
│  [View Customers] [View Products] [View Subscriptions] │
│  [View Reports] [Admin Panel]                          │
└─────────────────────────────────────────────────────────┘
```

**Staff View:**
```
┌─────────────────────────────────────────────────────────┐
│  Dashboard                                              │
├─────────────────────────────────────────────────────────┤
│  Total Customers: 150                                  │
│  Total Products: 25                                     │
│  Active Subscriptions: 320                             │
│  Total Revenue: ₹2,50,000                              │
│                                                         │
│  [View Customers] [View Products] [View Subscriptions] │
│  [View Reports]                                        │
└─────────────────────────────────────────────────────────┘
```

**Customer View:**
```
┌─────────────────────────────────────────────────────────┐
│  Dashboard                                              │
├─────────────────────────────────────────────────────────┤
│  My Active Subscriptions: 2                             │
│  Total Spent: ₹5,000                                    │
│  Next Renewal: 15 Jan 2025                              │
│                                                         │
│  [View My Subscriptions] [Update Profile]              │
└─────────────────────────────────────────────────────────┘
```

---

### Customers Page

**Admin/Staff View:**
```
┌─────────────────────────────────────────────────────────┐
│  Customer Management                                    │
│  [+ Add Customer] [📥 Import CSV]                      │
├─────────────────────────────────────────────────────────┤
│  ID | Name      | Email           | Phone    | Actions  │
│  1  | John Doe  | john@email.com | 123456   | [Edit][Delete] │
│  2  | Jane Doe  | jane@email.com | 789012   | [Edit][Delete] │
└─────────────────────────────────────────────────────────┘
```

**Customer View:**
```
❌ Page Not Accessible
Redirected to: /dashboard
Message: "You don't have permission to access this page."
```

---

### Subscriptions Page

**Admin/Staff View:**
```
┌─────────────────────────────────────────────────────────┐
│  Subscription Management                                │
│  [+ Add Subscription] [📥 Import CSV]                   │
├─────────────────────────────────────────────────────────┤
│  All subscriptions visible                              │
│  Full CRUD operations available                         │
└─────────────────────────────────────────────────────────┘
```

**Customer View (My Subscriptions):**
```
┌─────────────────────────────────────────────────────────┐
│  My Subscriptions                                       │
│  (View Only)                                            │
├─────────────────────────────────────────────────────────┤
│  Only own subscriptions visible                         │
│  No Add/Edit/Delete buttons                            │
│  Can view subscription details                          │
└─────────────────────────────────────────────────────────┘
```

---

### Reports Page

**Admin View:**
```
┌─────────────────────────────────────────────────────────┐
│  Reports                                                │
│  [Generate Report] [Export] [Delete]                   │
├─────────────────────────────────────────────────────────┤
│  Full access to all reports                            │
│  Can export, delete, modify                            │
└─────────────────────────────────────────────────────────┘
```

**Staff View:**
```
┌─────────────────────────────────────────────────────────┐
│  Reports                                                │
│  [View Report] (Read Only)                              │
├─────────────────────────────────────────────────────────┤
│  Can view reports but cannot export/delete             │
│  No modification buttons visible                       │
└─────────────────────────────────────────────────────────┘
```

**Customer View:**
```
❌ Page Not Accessible
Redirected to: /dashboard
Message: "You don't have permission to access this page."
```

---

### Admin Panel

**Admin View:**
```
┌─────────────────────────────────────────────────────────┐
│  Admin Panel                                            │
│  [📧 Email Settings] [⚙️ System Settings] [📋 Activity Logs] │
├─────────────────────────────────────────────────────────┤
│  Full access to all admin features                      │
└─────────────────────────────────────────────────────────┘
```

**Staff/Customer View:**
```
❌ Page Not Accessible
Redirected to: /dashboard
Message: "You don't have permission to access this page."
```

---

## Button/Action Visibility Rules

### Customers Page Buttons

| Button | Admin | Staff | Customer |
|--------|-------|-------|----------|
| + Add Customer | ✅ | ✅ | ❌ (Page hidden) |
| Edit | ✅ | ✅ | ❌ (Page hidden) |
| Delete | ✅ | ✅ | ❌ (Page hidden) |
| Import CSV | ✅ | ✅ | ❌ (Page hidden) |

### Products Page Buttons

| Button | Admin | Staff | Customer |
|--------|-------|-------|----------|
| + Add Product | ✅ | ✅ | ❌ (Page hidden) |
| Edit | ✅ | ✅ | ❌ (Page hidden) |
| Delete | ✅ | ✅ | ❌ (Page hidden) |
| Import CSV | ✅ | ✅ | ❌ (Page hidden) |

### Subscriptions Page Buttons

| Button | Admin | Staff | Customer |
|--------|-------|-------|----------|
| + Add Subscription | ✅ | ✅ | ❌ |
| Edit | ✅ | ✅ | ❌ |
| Delete | ✅ | ✅ | ❌ |
| Import CSV | ✅ | ✅ | ❌ |
| View (Own only) | ✅ | ✅ | ✅ |

### Reports Page Buttons

| Button | Admin | Staff | Customer |
|--------|-------|-------|----------|
| Generate Report | ✅ | ❌ | ❌ (Page hidden) |
| Export | ✅ | ❌ | ❌ (Page hidden) |
| Delete | ✅ | ❌ | ❌ (Page hidden) |
| View | ✅ | ✅ | ❌ (Page hidden) |

---

## Access Denied Messages

### Page Access Denied

**UI Display:**
```
┌─────────────────────────────────────────────────────────┐
│  ⚠️ Access Denied                                       │
├─────────────────────────────────────────────────────────┤
│  You don't have permission to access this page.         │
│                                                         │
│  [Go to Dashboard]                                      │
└─────────────────────────────────────────────────────────┘
```

**Behavior:**
- Auto-redirect after 3 seconds
- Show error message
- Log unauthorized access attempt

### Action Denied

**UI Display:**
```
┌─────────────────────────────────────────────────────────┐
│  ❌ Action Not Allowed                                  │
├─────────────────────────────────────────────────────────┤
│  You don't have permission to perform this action.      │
│                                                         │
│  [OK]                                                    │
└─────────────────────────────────────────────────────────┘
```

**Behavior:**
- Show sweet alert
- Button remains disabled
- Log unauthorized action attempt

---

## API Response Examples

### Successful Access (Admin)
```json
{
  "status": "success",
  "data": [...],
  "role": "admin"
}
```

### Unauthorized Access (Customer trying to access /api/customers)
```json
{
  "detail": "You don't have permission to access this resource.",
  "status_code": 403,
  "required_role": "admin or staff"
}
```

### Filtered Data (Customer accessing /api/subscriptions)
```json
{
  "status": "success",
  "data": [
    // Only customer's own subscriptions
  ],
  "filtered": true,
  "message": "Showing only your subscriptions"
}
```

---

## Navigation Menu Implementation Logic

### JavaScript Role Check
```javascript
// Check role and show/hide menu items
function updateNavigationByRole() {
    const role = window.userRole;
    
    // Hide all role-specific items first
    document.querySelectorAll('[data-role="admin"]').forEach(el => {
        el.style.display = role === 'admin' ? 'block' : 'none';
    });
    
    document.querySelectorAll('[data-role="staff"]').forEach(el => {
        el.style.display = (role === 'admin' || role === 'staff') ? 'block' : 'none';
    });
    
    document.querySelectorAll('[data-role="customer"]').forEach(el => {
        el.style.display = 'block'; // Always visible
    });
}
```

### Jinja2 Template Logic
```jinja2
{% if user_role == 'admin' %}
    <!-- Admin-only menu items -->
{% elif user_role == 'staff' %}
    <!-- Staff menu items -->
{% elif user_role == 'customer' %}
    <!-- Customer menu items -->
{% endif %}
```

---

## User Flow Diagrams

### Admin Login Flow
```
Login → Verify Credentials → Check Role (admin) → 
Generate JWT with role → Redirect to /dashboard → 
Show Full Navigation → Access All Pages
```

### Staff Login Flow
```
Login → Verify Credentials → Check Role (staff) → 
Generate JWT with role → Redirect to /dashboard → 
Show Limited Navigation → Access Staff Pages Only
```

### Customer Login Flow
```
Login → Verify Credentials → Check Role (customer) → 
Generate JWT with role → Redirect to /dashboard → 
Show Minimal Navigation → Access Own Data Only
```

### Unauthorized Access Flow
```
User tries to access /admin → 
Server checks role → Role is 'customer' → 
Return 403 or Redirect to /dashboard → 
Show error message → Log attempt
```

---

## Implementation Checklist

- [ ] Update navbar.html with role-based menu items
- [ ] Create permission decorators for API endpoints
- [ ] Update all HTML route handlers with role checks
- [ ] Add role-based data filtering in API endpoints
- [ ] Update JavaScript to hide/show buttons based on role
- [ ] Add error messages for unauthorized access
- [ ] Test each role's navigation visibility
- [ ] Test page access for each role
- [ ] Test API endpoint permissions
- [ ] Add logging for unauthorized access attempts
- [ ] Update customer subscriptions page to show only own data
- [ ] Update dashboard to show role-specific stats

