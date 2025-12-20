# 👥 User & Customer Management System - Implementation Plan

## 📋 Overview
Customer आणि User Management system जे authentication, authorization, आणि user roles manage करेल.

---

## 🎯 Requirements

### 1. **User Types/Roles:**
   - **Admin** - Full system access
   - **Customer** - Own subscription access
   - **Staff** - Limited admin access (optional)

### 2. **Features:**
   - User registration
   - User login/logout
   - Password hashing (bcrypt)
   - Session management
   - User profile management
   - Customer-User linking
   - Role-based access control

---

## 📁 Files to Create

### Models:
1. `app/models/user.py` - User model (id, email, password_hash, role, customer_id, etc.)
2. `app/models/session.py` - Session management (optional, can use JWT)

### Schemas:
1. `app/schemas/user.py` - UserCreate, UserUpdate, UserResponse, LoginRequest

### Controllers:
1. `app/controllers/auth_controller.py` - Login, logout, register
2. `app/controllers/user_controller.py` - User CRUD operations

### Services:
1. `app/services/auth_service.py` - Authentication logic
2. `app/services/password_service.py` - Password hashing/verification

### Templates:
1. `templates/login.html` - Login page
2. `templates/register.html` - Registration page
3. `templates/profile.html` - User profile page
4. `templates/users.html` - User management page (admin)

### Middleware:
1. `app/middleware/auth_middleware.py` - Authentication middleware

---

## 🔄 Flow

### Registration Flow:
```
User fills registration form
    ↓
Validate email (unique)
    ↓
Hash password (bcrypt)
    ↓
Create user in database
    ↓
Link to customer (if customer_id provided)
    ↓
Auto login or redirect to login
```

### Login Flow:
```
User enters email/password
    ↓
Find user by email
    ↓
Verify password hash
    ↓
Create session/JWT token
    ↓
Store in session/cookie
    ↓
Redirect to dashboard
```

### Customer-User Linking:
```
Customer created
    ↓
User can register with customer email
    ↓
Link user to customer automatically
    ↓
OR Admin can link user to customer manually
```

---

## 🗄️ Database Schema

### Users Table:
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    role VARCHAR(20) DEFAULT 'customer',  -- admin, customer, staff
    customer_id INTEGER,  -- Foreign key to customers
    is_active BOOLEAN DEFAULT TRUE,
    last_login DATETIME,
    created_at DATETIME,
    updated_at DATETIME,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);
```

### Sessions Table (Optional):
```sql
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    session_token VARCHAR(255) UNIQUE,
    expires_at DATETIME,
    created_at DATETIME,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

---

## 🔐 Security Features

1. **Password Hashing**: bcrypt (salt rounds: 12)
2. **Session Management**: JWT tokens or session cookies
3. **Password Requirements**: Min 8 characters
4. **Email Validation**: Unique email addresses
5. **Role-based Access**: Different permissions per role

---

## 📝 Implementation Steps

### Phase 1: Core User Model
- [ ] Create User model
- [ ] Create password hashing service
- [ ] Create user schemas
- [ ] Database migration

### Phase 2: Authentication
- [ ] Create login endpoint
- [ ] Create registration endpoint
- [ ] Create logout endpoint
- [ ] Session/JWT token management

### Phase 3: Frontend
- [ ] Login page
- [ ] Registration page
- [ ] User profile page
- [ ] Navigation updates (show user info)

### Phase 4: User Management
- [ ] User CRUD operations
- [ ] User list page (admin)
- [ ] Link user to customer
- [ ] Role management

### Phase 5: Authorization
- [ ] Middleware for protected routes
- [ ] Role-based access control
- [ ] Customer can only see own data

---

## 🔗 Customer-User Relationship

### Option 1: One-to-One
- One customer = One user account
- User email matches customer email

### Option 2: One-to-Many
- One customer can have multiple users
- Admin can assign users to customers

**Recommended: Option 1 (simpler, better for SaaS)**

---

## 🎨 UI Pages Needed

1. **Login Page** (`/login`)
   - Email/password form
   - "Forgot Password" link (future)
   - "Register" link

2. **Registration Page** (`/register`)
   - Email, password, full name
   - Customer email (optional, for linking)

3. **User Profile** (`/profile`)
   - View/edit own profile
   - Change password
   - View linked customer

4. **User Management** (`/users`) - Admin only
   - List all users
   - Create/edit users
   - Assign roles
   - Link to customers

---

## 🔧 Dependencies to Add

```python
# Password hashing
bcrypt==4.1.2
python-jose[cryptography]==3.3.0  # For JWT tokens
passlib[bcrypt]==1.7.4  # Password hashing utilities
```

---

## 📊 User Roles & Permissions

### Admin:
- ✅ Full access to all features
- ✅ User management
- ✅ Email settings
- ✅ All customers/subscriptions

### Customer:
- ✅ View own profile
- ✅ View own subscriptions
- ✅ Update own profile
- ❌ Cannot access admin features
- ❌ Cannot see other customers

---

## 🔄 Session Management Options

### Option 1: JWT Tokens
- Stateless
- Stored in localStorage/cookie
- Expires after X hours

### Option 2: Server Sessions
- Stored in database
- More secure
- Can revoke sessions

**Recommended: JWT Tokens (simpler for now)**

---

## ✅ Next Steps

1. Review this plan
2. Decide on session management (JWT vs Sessions)
3. Start with Phase 1: User Model
4. Implement authentication
5. Add frontend pages
6. Test login/logout flow

---

**Ready to start implementation!** 🚀

