# Role-Based Page Access Summary

## Quick Reference: Which Pages Each Role Can Access

### 🔴 ADMIN ROLE
**Full Access - Can Access All Pages**

| Page | URL | Access | Notes |
|------|-----|--------|-------|
| Home | `/` | ✅ Public | Everyone can access |
| Dashboard | `/dashboard` | ✅ Yes | Full statistics |
| Customers | `/customers` | ✅ Yes | Full CRUD access |
| Products | `/products` | ✅ Yes | Full CRUD access |
| Subscriptions | `/subscriptions` | ✅ Yes | Full CRUD access |
| Reports | `/reports` | ✅ Yes | All reports |
| Advanced Reports | `/advanced-reports` | ✅ Yes | All advanced reports |
| Expiry Report | `/expiry-report` | ✅ Yes | Full access |
| Users Management | `/users` | ✅ Yes | Admin only |
| Admin Panel | `/admin` | ✅ Yes | Admin only |
| Profile | `/profile` | ✅ Yes | Own profile |
| Login | `/login` | ✅ Public | Redirects if logged in |
| Register | `/register` | ✅ Public | Redirects if logged in |

**Navigation Menu:**
- Home, Dashboard, Customers, Products, Subscriptions
- Reports, Advanced Reports, Expiry Report
- Admin, Users
- Avatar Dropdown: Profile, Admin Dashboard, Users Management, Settings, Sign Out

---

### 🟡 STAFF ROLE
**Limited Access - Can Manage Operations but Not Admin Features**

| Page | URL | Access | Notes |
|------|-----|--------|-------|
| Home | `/` | ✅ Public | Everyone can access |
| Dashboard | `/dashboard` | ✅ Yes | Full statistics |
| Customers | `/customers` | ✅ Yes | Full CRUD access |
| Products | `/products` | ✅ Yes | Full CRUD access |
| Subscriptions | `/subscriptions` | ✅ Yes | Full CRUD access |
| Reports | `/reports` | ✅ Yes | View only (read-only) |
| Advanced Reports | `/advanced-reports` | ✅ Yes | View only (read-only) |
| Expiry Report | `/expiry-report` | ✅ Yes | View only (read-only) |
| Users Management | `/users` | ❌ No | Redirects to Dashboard |
| Admin Panel | `/admin` | ❌ No | Redirects to Dashboard |
| Profile | `/profile` | ✅ Yes | Own profile |
| Login | `/login` | ✅ Public | Redirects if logged in |
| Register | `/register` | ✅ Public | Redirects if logged in |

**Navigation Menu:**
- Home, Dashboard, Customers, Products, Subscriptions
- Reports, Advanced Reports, Expiry Report
- Avatar Dropdown: Profile, Settings, Sign Out

**Restrictions:**
- Cannot access `/admin` page
- Cannot access `/users` page
- Cannot see "Admin" or "Users" in navigation
- Cannot see "Admin Dashboard" or "Users Management" in dropdown

---

### 🟢 CUSTOMER ROLE
**Restricted Access - Can Only View Own Data**

| Page | URL | Access | Notes |
|------|-----|--------|-------|
| Home | `/` | ✅ Public | Everyone can access |
| Dashboard | `/dashboard` | ✅ Yes | Limited stats (own data only) |
| Customers | `/customers` | ❌ No | Redirects to Dashboard |
| Products | `/products` | ❌ No | Redirects to Dashboard |
| Subscriptions | `/subscriptions` | ✅ Yes | **Only own subscriptions** (View only) |
| Reports | `/reports` | ❌ No | Redirects to Dashboard |
| Advanced Reports | `/advanced-reports` | ❌ No | Redirects to Dashboard |
| Expiry Report | `/expiry-report` | ❌ No | Redirects to Dashboard |
| Users Management | `/users` | ❌ No | Redirects to Dashboard |
| Admin Panel | `/admin` | ❌ No | Redirects to Dashboard |
| Profile | `/profile` | ✅ Yes | Own profile only |
| Login | `/login` | ✅ Public | Redirects if logged in |
| Register | `/register` | ✅ Public | Redirects if logged in |

**Navigation Menu:**
- Home, Dashboard, My Subscriptions
- Avatar Dropdown: Profile, Settings, Sign Out

**Restrictions:**
- Can only view own subscriptions (filtered by `customer_id`)
- Cannot add/edit/delete subscriptions
- Cannot view other customers
- Cannot view products list
- Cannot access any reports
- Cannot access admin features
- All action buttons (Add, Edit, Delete, Import) are hidden

---

## Page Access Matrix

| Page | Admin | Staff | Customer |
|------|-------|-------|----------|
| `/` (Home) | ✅ | ✅ | ✅ |
| `/dashboard` | ✅ | ✅ | ✅ |
| `/customers` | ✅ | ✅ | ❌ |
| `/products` | ✅ | ✅ | ❌ |
| `/subscriptions` | ✅ (All) | ✅ (All) | ✅ (Own only) |
| `/reports` | ✅ | ✅ (View) | ❌ |
| `/advanced-reports` | ✅ | ✅ (View) | ❌ |
| `/expiry-report` | ✅ | ✅ (View) | ❌ |
| `/users` | ✅ | ❌ | ❌ |
| `/admin` | ✅ | ❌ | ❌ |
| `/profile` | ✅ | ✅ | ✅ |

---

## Button/Action Visibility

### Customers Page
| Action | Admin | Staff | Customer |
|--------|-------|-------|----------|
| View Page | ✅ | ✅ | ❌ (Page hidden) |
| Add Customer | ✅ | ✅ | ❌ |
| Edit Customer | ✅ | ✅ | ❌ |
| Delete Customer | ✅ | ✅ | ❌ |
| Import CSV | ✅ | ✅ | ❌ |

### Products Page
| Action | Admin | Staff | Customer |
|--------|-------|-------|----------|
| View Page | ✅ | ✅ | ❌ (Page hidden) |
| Add Product | ✅ | ✅ | ❌ |
| Edit Product | ✅ | ✅ | ❌ |
| Delete Product | ✅ | ✅ | ❌ |
| Import CSV | ✅ | ✅ | ❌ |

### Subscriptions Page
| Action | Admin | Staff | Customer |
|--------|-------|-------|----------|
| View Page | ✅ | ✅ | ✅ |
| View All Subscriptions | ✅ | ✅ | ❌ |
| View Own Subscriptions | ✅ | ✅ | ✅ |
| Add Subscription | ✅ | ✅ | ❌ |
| Edit Subscription | ✅ | ✅ | ❌ |
| Delete Subscription | ✅ | ✅ | ❌ |
| Import CSV | ✅ | ✅ | ❌ |

### Reports Page
| Action | Admin | Staff | Customer |
|--------|-------|-------|----------|
| View Page | ✅ | ✅ | ❌ (Page hidden) |
| Generate Report | ✅ | ❌ | ❌ |
| Export Report | ✅ | ❌ | ❌ |
| Delete Report | ✅ | ❌ | ❌ |
| View Report | ✅ | ✅ | ❌ |

---

## API Endpoint Access

### Customer Endpoints (`/api/customers/`)
| Endpoint | Admin | Staff | Customer |
|----------|-------|-------|----------|
| GET `/api/customers/` | ✅ | ✅ | ❌ (403 Forbidden) |
| POST `/api/customers/` | ✅ | ✅ | ❌ (403 Forbidden) |
| PUT `/api/customers/{id}` | ✅ | ✅ | ❌ (403 Forbidden) |
| DELETE `/api/customers/{id}` | ✅ | ✅ | ❌ (403 Forbidden) |

### Product Endpoints (`/api/products/`)
| Endpoint | Admin | Staff | Customer |
|----------|-------|-------|----------|
| GET `/api/products/` | ✅ | ✅ | ❌ (403 Forbidden) |
| POST `/api/products/` | ✅ | ✅ | ❌ (403 Forbidden) |
| PUT `/api/products/{id}` | ✅ | ✅ | ❌ (403 Forbidden) |
| DELETE `/api/products/{id}` | ✅ | ✅ | ❌ (403 Forbidden) |

### Subscription Endpoints (`/api/subscriptions/`)
| Endpoint | Admin | Staff | Customer |
|----------|-------|-------|----------|
| GET `/api/subscriptions/` | ✅ (All) | ✅ (All) | ✅ (Own only) |
| POST `/api/subscriptions/` | ✅ | ✅ | ❌ (403 Forbidden) |
| PUT `/api/subscriptions/{id}` | ✅ | ✅ | ❌ (403 Forbidden) |
| DELETE `/api/subscriptions/{id}` | ✅ | ✅ | ❌ (403 Forbidden) |

### User Endpoints (`/api/users/`)
| Endpoint | Admin | Staff | Customer |
|----------|-------|-------|----------|
| GET `/api/users/` | ✅ | ❌ | ❌ |
| POST `/api/users/` | ✅ | ❌ | ❌ |
| PUT `/api/users/{id}` | ✅ | ✅* | ✅* |
| DELETE `/api/users/{id}` | ✅ | ❌ | ❌ |

*Users can only update their own profile

### Admin Endpoints (`/api/admin/`)
| Endpoint | Admin | Staff | Customer |
|----------|-------|-------|----------|
| All `/api/admin/*` | ✅ | ❌ | ❌ |

### Reports Endpoints (`/api/reports/`, `/api/advanced-reports/`)
| Endpoint | Admin | Staff | Customer |
|----------|-------|-------|----------|
| All report endpoints | ✅ | ✅ (View) | ❌ |

---

## What Happens When Unauthorized Access is Attempted?

### Page Access
1. **Server-side check** - Role is verified
2. **Log entry created** - Unauthorized attempt logged with:
   - User email
   - User role
   - Requested page
   - IP address
   - Timestamp
3. **Redirect** - User redirected to `/dashboard`
4. **No error message shown** - Silent redirect (security best practice)

### API Access
1. **Server-side check** - Role is verified
2. **Log entry created** - Unauthorized attempt logged
3. **HTTP 403 Forbidden** - Error response returned
4. **Client-side error** - JavaScript shows error message

---

## Data Filtering

### Subscriptions Data
- **Admin/Staff**: See all subscriptions from all customers
- **Customer**: See only subscriptions where `subscription.customer_id == user.customer_id`

### Dashboard Data
- **Admin/Staff**: See all statistics (total customers, products, subscriptions, revenue)
- **Customer**: See only own statistics (own subscriptions count, own spending)

---

## Security Features

1. **Server-Side Validation**: All permission checks happen on the server
2. **Client-Side Hiding**: Buttons/menus hidden for better UX, but not for security
3. **Logging**: All access attempts (authorized and unauthorized) are logged
4. **IP Tracking**: IP addresses logged for security monitoring
5. **JWT Token**: Role stored in JWT token and verified on each request

---

## Testing Checklist

### Admin User Test
- [ ] Can access all pages
- [ ] Can see all menu items
- [ ] Can perform all CRUD operations
- [ ] Can access admin panel
- [ ] Can manage users

### Staff User Test
- [ ] Can access customers/products/subscriptions
- [ ] Cannot access admin panel
- [ ] Cannot access users management
- [ ] Can perform CRUD on customers/products/subscriptions
- [ ] Can view reports (read-only)

### Customer User Test
- [ ] Can access dashboard
- [ ] Can view own subscriptions only
- [ ] Cannot see Add/Edit/Delete buttons
- [ ] Cannot access customers/products pages
- [ ] Cannot access reports
- [ ] Cannot access admin features
- [ ] Redirected when trying to access restricted pages

---

## Quick Access Guide

**For Admin:**
- Go to any page - Full access
- Navigation: All menu items visible

**For Staff:**
- Go to: Dashboard, Customers, Products, Subscriptions, Reports
- Cannot go to: Admin Panel, Users Management
- Navigation: Limited menu items

**For Customer:**
- Go to: Dashboard, My Subscriptions, Profile
- Cannot go to: Customers, Products, Reports, Admin, Users
- Navigation: Minimal menu items

---

## Notes

- All unauthorized access attempts are logged in Activity Logs
- Logs can be viewed in Admin Panel → Activity Logs tab
- Filter logs by category "Security" to see permission-related logs
- IP addresses are tracked for security monitoring

