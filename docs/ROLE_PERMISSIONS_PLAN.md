# Role-Based Permissions System

## Overview
This document describes the role-based access control (RBAC) system for the Subscription SaaS application. Different user roles will have access to different menus, pages, and features.

## User Roles

### 1. **Admin**
- **Full Access**: Can access all features and pages
- **Responsibilities**: 
  - Manage all users
  - Configure system settings
  - View all reports and logs
  - Manage customers, products, subscriptions
  - Configure email settings

### 2. **Staff**
- **Limited Access**: Can manage day-to-day operations
- **Responsibilities**:
  - View and manage customers
  - View and manage products
  - View and manage subscriptions
  - View reports (read-only)
  - Cannot access admin features

### 3. **Customer**
- **Restricted Access**: Can only view their own data
- **Responsibilities**:
  - View own profile
  - View own subscriptions
  - Update own profile
  - Cannot access admin/staff features

## Permission Matrix

| Feature/Page | Admin | Staff | Customer |
|--------------|-------|-------|----------|
| Dashboard | ✅ | ✅ | ✅ |
| Customers | ✅ (Full) | ✅ (Full) | ❌ |
| Products | ✅ (Full) | ✅ (Full) | ❌ |
| Subscriptions | ✅ (Full) | ✅ (Full) | ✅ (Own only) |
| Reports | ✅ (All) | ✅ (View only) | ❌ |
| Advanced Reports | ✅ (All) | ✅ (View only) | ❌ |
| Expiry Report | ✅ | ✅ (View only) | ❌ |
| User Management | ✅ | ❌ | ❌ |
| Admin Panel | ✅ | ❌ | ❌ |
| Email Settings | ✅ | ❌ | ❌ |
| System Settings | ✅ | ❌ | ❌ |
| Activity Logs | ✅ | ❌ | ❌ |
| Profile | ✅ (Own) | ✅ (Own) | ✅ (Own) |
| Settings | ✅ | ✅ | ✅ |

## Navigation Menu Visibility

### Admin Navigation
```
- Dashboard
- Customers
- Products
- Subscriptions
- Reports
- Advanced Reports
- Expiry Report
- Users Management
- Admin Panel
- Profile (Dropdown)
  - Your Profile
  - Settings
  - Admin Dashboard
  - Sign Out
```

### Staff Navigation
```
- Dashboard
- Customers
- Products
- Subscriptions
- Reports
- Advanced Reports
- Expiry Report
- Profile (Dropdown)
  - Your Profile
  - Settings
  - Sign Out
```

### Customer Navigation
```
- Dashboard
- My Subscriptions
- Profile (Dropdown)
  - Your Profile
  - Settings
  - Sign Out
```

## Page Access Control Flow

### 1. **Server-Side Protection (FastAPI Routes)**
```
User requests page → Check authentication → Check user role → Allow/Deny access
```

**Implementation:**
- Create permission decorators/dependencies
- Check role before rendering page
- Redirect unauthorized users to appropriate page

### 2. **Client-Side Protection (JavaScript)**
```
Page loads → Check user role from localStorage/window → Show/hide menu items → Redirect if unauthorized
```

**Implementation:**
- Hide menu items based on role
- Check permissions before API calls
- Show error messages for unauthorized actions

## API Endpoint Permissions

| Endpoint | Admin | Staff | Customer |
|----------|-------|-------|----------|
| GET /api/customers/ | ✅ | ✅ | ❌ |
| POST /api/customers/ | ✅ | ✅ | ❌ |
| PUT /api/customers/{id} | ✅ | ✅ | ❌ |
| DELETE /api/customers/{id} | ✅ | ✅ | ❌ |
| GET /api/products/ | ✅ | ✅ | ❌ |
| POST /api/products/ | ✅ | ✅ | ❌ |
| PUT /api/products/{id} | ✅ | ✅ | ❌ |
| DELETE /api/products/{id} | ✅ | ✅ | ❌ |
| GET /api/subscriptions/ | ✅ | ✅ | ✅ (Own only) |
| POST /api/subscriptions/ | ✅ | ✅ | ❌ |
| PUT /api/subscriptions/{id} | ✅ | ✅ | ❌ |
| DELETE /api/subscriptions/{id} | ✅ | ✅ | ❌ |
| GET /api/users/ | ✅ | ❌ | ❌ |
| POST /api/users/ | ✅ | ❌ | ❌ |
| GET /api/reports/ | ✅ | ✅ (View) | ❌ |
| GET /api/admin/* | ✅ | ❌ | ❌ |
| GET /api/logs/ | ✅ | ❌ | ❌ |

## UI Implementation Details

### 1. **Navigation Bar (navbar.html)**
- Conditionally show/hide menu items based on `user_role`
- Use Jinja2 `{% if user_role == 'admin' %}` blocks
- Update JavaScript to handle role-based visibility

### 2. **Page-Level Protection**
- Each page route checks user role
- Redirect to `/dashboard` or `/profile` if unauthorized
- Show appropriate error messages

### 3. **Button/Action Visibility**
- Hide "Add", "Edit", "Delete" buttons for unauthorized roles
- Disable actions in JavaScript based on role
- Show tooltips explaining why action is disabled

### 4. **Data Filtering**
- Customer role: Filter subscriptions to show only their own
- Staff role: Can view all but cannot delete critical data
- Admin role: Full access to all data

## Implementation Steps

### Phase 1: Backend Permission System
1. Create permission decorators/dependencies
2. Update all API endpoints with role checks
3. Add role-based data filtering
4. Update HTML route handlers

### Phase 2: Frontend UI Updates
1. Update navigation bar with role-based menu items
2. Add role checks in JavaScript
3. Hide/show buttons based on role
4. Add permission error messages

### Phase 3: Testing
1. Test each role's access
2. Verify unauthorized access is blocked
3. Test navigation visibility
4. Test API endpoint permissions

## Security Considerations

1. **Never trust client-side checks alone** - Always verify on server
2. **JWT tokens should include role** - Verify role from token
3. **Database queries should filter by role** - Customer can only see own data
4. **Log unauthorized access attempts** - For security monitoring
5. **Rate limiting** - Prevent brute force on protected endpoints

## Example Flow: Customer Viewing Subscriptions

```
1. Customer logs in → Role: "customer" stored in JWT
2. Customer clicks "My Subscriptions" → 
   - Server checks role → ✅ Customer allowed
   - Server filters subscriptions WHERE customer_id = user.customer_id
   - Returns only customer's subscriptions
3. Customer tries to access "/admin" →
   - Server checks role → ❌ Customer not allowed
   - Redirects to "/dashboard" with error message
4. Customer tries to DELETE subscription via API →
   - Server checks role → ❌ Customer not allowed
   - Returns 403 Forbidden error
```

## Example Flow: Staff Managing Customers

```
1. Staff logs in → Role: "staff" stored in JWT
2. Staff clicks "Customers" →
   - Server checks role → ✅ Staff allowed
   - Shows all customers with full CRUD buttons
3. Staff clicks "Add Customer" →
   - Server checks role → ✅ Staff allowed
   - Shows customer form
4. Staff tries to access "/admin" →
   - Server checks role → ❌ Staff not allowed
   - Redirects to "/dashboard" with error message
5. Staff tries to access "/users" →
   - Server checks role → ❌ Staff not allowed
   - Redirects to "/dashboard" with error message
```

## Example Flow: Admin Full Access

```
1. Admin logs in → Role: "admin" stored in JWT
2. Admin sees full navigation menu →
   - All menu items visible
   - Admin Panel, Users Management visible
3. Admin accesses any page →
   - Server checks role → ✅ Admin allowed
   - Full access granted
4. Admin performs any action →
   - Server checks role → ✅ Admin allowed
   - Action executed successfully
```

## Database Schema Updates

No changes needed - `users` table already has `role` column:
- `role` VARCHAR: 'admin', 'staff', 'customer'

## Configuration

Roles are defined in:
- `app/models/user.py` - User model
- `app/schemas/user.py` - User schemas
- JWT token payload includes `role`

## Error Messages

### Unauthorized Page Access
- **Message**: "You don't have permission to access this page."
- **Action**: Redirect to appropriate page (Dashboard for customers/staff, Profile for others)

### Unauthorized API Access
- **Status**: 403 Forbidden
- **Message**: "You don't have permission to perform this action."

### Unauthorized Menu Item
- **Action**: Menu item not visible in navigation

## Future Enhancements

1. **Granular Permissions**: Instead of roles, use permission-based system
2. **Role Hierarchy**: Define role inheritance (e.g., admin > staff > customer)
3. **Custom Roles**: Allow admins to create custom roles with specific permissions
4. **Permission Groups**: Group permissions for easier management
5. **Audit Trail**: Log all permission checks and access attempts

