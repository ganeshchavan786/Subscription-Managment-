# 💾 Database Storage Explanation - Marathi/Hindi

## 📧 Email Settings Database मध्ये कसे Save होतात

### Step-by-Step Flow:

1. **Admin Page मध्ये Settings Fill करा:**
   ```
   Admin → /admin → Email Settings Tab
   → Provider select करा (Gmail/Yahoo/Outlook)
   → SMTP credentials fill करा
   → "Save Settings" click करा
   ```

2. **Backend Processing:**
   ```
   admin_controller.create_email_settings()
   → Password encrypt करा (encryption_service.encrypt_password())
   → Database मध्ये save करा (email_settings table)
   → Email service reload करा
   ```

3. **Database Storage:**
   ```
   Table: email_settings
   - smtp_password: ENCRYPTED (Fernet encryption)
   - सर्व settings encrypted format मध्ये
   - is_active: true (only one active at a time)
   ```

4. **Reading Settings:**
   ```
   email_config.get_email_config()
   → Database मधून read करा
   → Password decrypt करा
   → Email service initialize करा
   ```

### 🔐 Encryption Process:

**Save करताना:**
- User enters: `my-password-123`
- Encryption: `gAAAAABh...` (encrypted string)
- Database मध्ये: `gAAAAABh...` (encrypted)

**Read करताना:**
- Database मधून: `gAAAAABh...` (encrypted)
- Decryption: `my-password-123` (original)
- Email service use करते

---

## 👥 User Management Database मध्ये कसे Save होतात

### User Registration Flow:

1. **User Registration:**
   ```
   User → /register → Form fill करा
   → Email, Password, Name enter करा
   → "Register" click करा
   ```

2. **Backend Processing:**
   ```
   auth_controller.register()
   → Email unique check करा
   → Password strength validate करा
   → Password hash करा (bcrypt)
   → Customer link करा (if email matches)
   → Database मध्ये save करा
   ```

3. **Database Storage:**
   ```
   Table: users
   - email: "user@example.com" (plain text)
   - password_hash: "$2b$12$..." (bcrypt hash)
   - full_name: "John Doe" (plain text)
   - role: "customer" or "admin"
   - customer_id: 123 (links to customers table)
   ```

### Password Hashing:

**Registration:**
- User enters: `MyPassword123`
- bcrypt hash: `$2b$12$abcdefghijklmnopqrstuvwxyz...`
- Database मध्ये: `$2b$12$abcdefghijklmnopqrstuvwxyz...`

**Login:**
- User enters: `MyPassword123`
- System finds hash from database
- bcrypt verify: `verify_password("MyPassword123", "$2b$12$...")`
- Match → Login successful

---

## 🔗 Customer-User Linking

### Automatic Linking:
```
Customer email: "john@example.com"
User registers with: "john@example.com"
→ System automatically links user to customer
→ customer_id = customer.id (stored in users table)
```

### Manual Linking (Admin):
```
Admin → /users → Edit User
→ Select customer from dropdown
→ Save
→ customer_id updated in database
```

### Database Relationship:
```
customers table (id=1, email="john@example.com")
    ↓
users table (customer_id=1, email="john@example.com")
    ↓
Foreign Key relationship
```

---

## 📊 Database Tables

### 1. **email_settings Table:**
```sql
CREATE TABLE email_settings (
    id INTEGER PRIMARY KEY,
    provider VARCHAR(50),           -- gmail, yahoo, outlook, custom
    smtp_host VARCHAR(100),          -- smtp.gmail.com
    smtp_port INTEGER,               -- 587
    smtp_username VARCHAR(100),      -- email@gmail.com
    smtp_password VARCHAR(500),      -- ENCRYPTED password
    smtp_from_email VARCHAR(100),    -- from@email.com
    smtp_from_name VARCHAR(100),    -- Subscription SaaS
    smtp_use_tls BOOLEAN,           -- true/false
    is_active BOOLEAN,               -- only one active
    created_at DATETIME,
    updated_at DATETIME
);
```

### 2. **users Table:**
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    email VARCHAR(100) UNIQUE,       -- user@example.com
    password_hash VARCHAR(255),       -- bcrypt hash
    full_name VARCHAR(100),         -- John Doe
    role VARCHAR(20),                -- admin, customer, staff
    customer_id INTEGER,             -- Foreign key to customers
    is_active BOOLEAN,               -- true/false
    last_login DATETIME,            -- last login time
    created_at DATETIME,
    updated_at DATETIME,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);
```

---

## 🔐 Security Features

### Email Password Encryption:
- **Algorithm**: Fernet (AES-128)
- **Key Storage**: `.encryption_key` file (local)
- **Encryption**: Automatic on save
- **Decryption**: Automatic on read

### User Password Hashing:
- **Algorithm**: bcrypt
- **Salt Rounds**: 12 (automatic)
- **Hashing**: Automatic on registration
- **Verification**: Automatic on login

---

## 📝 Example Data Flow

### Email Settings Save:
```
Admin enters:
  SMTP Password: "mypassword123"
  
Backend:
  encrypt_password("mypassword123")
  → "gAAAAABhXYZ123..."
  
Database:
  smtp_password = "gAAAAABhXYZ123..."
  
When reading:
  decrypt_password("gAAAAABhXYZ123...")
  → "mypassword123"
```

### User Registration:
```
User enters:
  Password: "MyPass123"
  
Backend:
  hash_password("MyPass123")
  → "$2b$12$abcdefghijklmnop..."
  
Database:
  password_hash = "$2b$12$abcdefghijklmnop..."
  
When login:
  verify_password("MyPass123", "$2b$12$...")
  → True (if match)
```

---

## ✅ Summary

### Email Settings:
- ✅ Database मध्ये save होतात
- ✅ Password encrypted format मध्ये
- ✅ `.encryption_key` file साठी encryption key
- ✅ Automatic encryption/decryption

### User Management:
- ✅ Database मध्ये save होतात
- ✅ Password bcrypt hash मध्ये
- ✅ Customer सोबत automatic/manual linking
- ✅ Role-based access control

### Security:
- ✅ Passwords कधीही plain text मध्ये store होत नाहीत
- ✅ Encryption/Hashing automatic
- ✅ Secure token management (JWT)

---

**सर्व data database मध्ये securely store होत आहे!** 🔒

