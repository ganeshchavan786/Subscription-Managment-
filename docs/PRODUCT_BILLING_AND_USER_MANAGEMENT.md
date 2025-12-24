# Product Billing Cycles & User/Seat Management Implementation

## Overview
This document describes the implementation of:
1. **Extended Billing Cycles**: Monthly, Quarterly, Semi-Annual (6-month), Yearly
2. **User/Seat Management**: Single user vs Multi-user products with flexible pricing models

## Implementation Date
**Date**: 2024-12-23

## 1. Billing Cycles

### Supported Cycles
- **Monthly**: 30 days billing cycle
- **Quarterly**: 90 days (3 months) billing cycle
- **Semi-Annual**: 180 days (6 months) billing cycle ⭐ NEW
- **Yearly**: 365 days (12 months) billing cycle
- **One-Time**: Single payment, no recurring billing

### Changes Made

#### Backend
- **Model** (`app/models/product.py`): `billing_cycle` field already supports all cycles
- **Schema** (`app/schemas/product.py`): Updated validator to accept `'semi-annual'`
- **Service** (`app/services/subscription_service.py`): Added 6-month calculation (180 days)
- **Reports** (`app/services/reports_service.py`): Added MRR conversion for semi-annual (amount / 6)

#### Frontend
- **Form** (`templates/products.html`): Added "Semi-Annual (6 Months)" option to billing cycle dropdown

### Usage Example
```python
# Product with 6-month billing
product = Product(
    name="Professional Plan",
    price=10000.0,
    billing_cycle="semi-annual"  # 6-month billing
)
```

## 2. User/Seat Management

### New Fields Added

#### 1. **max_users** (Integer, nullable)
- **Purpose**: Maximum number of users/seats allowed
- **Default**: `null` (unlimited)
- **Example**: `10` = maximum 10 users, `null` = unlimited users

#### 2. **pricing_model** (String, default='fixed')
- **Purpose**: How pricing is calculated
- **Options**:
  - `fixed`: Single price for all users (default)
  - `per_user`: Price per user/seat
  - `tiered`: Tiered pricing (future implementation)
- **Example**: `"per_user"` = charge per user

#### 3. **price_per_user** (Float, nullable)
- **Purpose**: Price per additional user (for `per_user` model)
- **Default**: `null`
- **Example**: `500.0` = ₹500 per additional user

#### 4. **base_users** (Integer, default=1)
- **Purpose**: Base number of users included in fixed price
- **Default**: `1`
- **Example**: `5` = first 5 users included, additional users charged separately

### Pricing Models Explained

#### Fixed Price Model
- Single price for all users
- `max_users` limits total users
- `base_users` = 1 (all users included)
- **Example**: ₹10,000/month for up to 10 users

```python
product = Product(
    name="Team Plan",
    price=10000.0,
    pricing_model="fixed",
    max_users=10,
    base_users=1
)
```

#### Per User Model
- Base price includes `base_users` users
- Additional users charged at `price_per_user`
- **Example**: ₹5,000 base + ₹500 per additional user

```python
product = Product(
    name="Per User Plan",
    price=5000.0,  # Base price for base_users
    pricing_model="per_user",
    base_users=5,  # First 5 users included
    price_per_user=500.0,  # ₹500 per additional user
    max_users=50  # Maximum 50 users
)
```

#### Calculation Logic
```python
def calculate_total_price(product, num_users):
    if product.pricing_model == 'fixed':
        return product.price  # Fixed price regardless of users
    
    elif product.pricing_model == 'per_user':
        base_price = product.price
        base_users = product.base_users or 1
        
        if num_users <= base_users:
            return base_price
        else:
            additional_users = num_users - base_users
            return base_price + (additional_users * product.price_per_user)
    
    elif product.pricing_model == 'tiered':
        # Future implementation
        return product.price
```

## Files Modified

### Backend
1. **`app/models/product.py`**
   - Added 4 new columns: `max_users`, `pricing_model`, `price_per_user`, `base_users`

2. **`app/schemas/product.py`**
   - Added fields to `ProductBase`, `ProductCreate`, `ProductUpdate`, `ProductResponse`
   - Added validators for `pricing_model`, `max_users`, `base_users`
   - Updated `billing_cycle` validator to include `'semi-annual'`

3. **`app/services/subscription_service.py`**
   - Updated `calculate_next_billing_date()` to handle `'semi-annual'` (180 days)

4. **`app/services/reports_service.py`**
   - Updated MRR calculation to handle `'semi-annual'` (divide by 6)

### Frontend
1. **`templates/products.html`**
   - Added "Semi-Annual (6 Months)" to billing cycle dropdown
   - Added User/Seat Management section in Subscription tab:
     - Pricing Model dropdown (fixed/per_user/tiered)
     - Base Users Included field
     - Price Per Additional User field (shown only for per_user model)
     - Maximum Users/Seats field
   - Added `updatePricingModelFields()` JavaScript function

2. **`static/js/app.js`**
   - Updated `createProduct()` to include user fields
   - Updated `editProduct()` to populate user fields
   - Updated `updateProduct()` to include user fields

## Database Migration

### Migration Script
- **File**: `scripts/migrate_product_user_fields.py`
- **Purpose**: Adds 4 new columns to `products` table
- **Usage**: `python scripts/migrate_product_user_fields.py`

### Migration Steps
1. Check if `products` table exists
2. Add `max_users` (INTEGER, nullable)
3. Add `pricing_model` (VARCHAR(20), default='fixed')
4. Add `price_per_user` (FLOAT, nullable)
5. Add `base_users` (INTEGER, default=1)
6. Verify all columns were added

## Usage Examples

### Example 1: Single User Product
```python
product = Product(
    name="Individual Plan",
    price=1000.0,
    billing_cycle="monthly",
    pricing_model="fixed",
    max_users=1,  # Single user only
    base_users=1
)
```

### Example 2: Multi-User Fixed Price
```python
product = Product(
    name="Team Plan",
    price=10000.0,
    billing_cycle="quarterly",
    pricing_model="fixed",
    max_users=10,  # Up to 10 users
    base_users=1
)
```

### Example 3: Per-User Pricing
```python
product = Product(
    name="Enterprise Plan",
    price=5000.0,  # Base price for 5 users
    billing_cycle="yearly",
    pricing_model="per_user",
    base_users=5,  # First 5 users included
    price_per_user=1000.0,  # ₹1000 per additional user
    max_users=100  # Maximum 100 users
)
```

### Example 4: Unlimited Users
```python
product = Product(
    name="Unlimited Plan",
    price=20000.0,
    billing_cycle="semi-annual",  # 6-month billing
    pricing_model="fixed",
    max_users=None,  # Unlimited users
    base_users=1
)
```

## Frontend Form Behavior

### Pricing Model Selection
- **Fixed**: Shows base price field only
- **Per User**: Shows base price + price per user field
- **Tiered**: Reserved for future implementation

### Dynamic Field Display
- When "Per User" is selected, "Price Per Additional User" field appears
- When "Fixed" is selected, per-user field is hidden
- Maximum users field is always visible (optional)

## Next Steps

1. **Run Migration**
   ```bash
   python scripts/migrate_product_user_fields.py
   ```

2. **Test Billing Cycles**
   - Create products with different billing cycles
   - Verify subscription creation calculates correct next billing date
   - Test MRR calculation for semi-annual products

3. **Test User Management**
   - Create fixed-price products with user limits
   - Create per-user pricing products
   - Test subscription creation with user count

4. **Future Enhancements**
   - Implement tiered pricing model
   - Add user count tracking in subscriptions
   - Add user management UI in subscription details
   - Implement seat-based access control

## Related Documentation
- `docs/PRODUCT_FIELDS_IMPLEMENTATION.md` - Product fields implementation
- `docs/PRODUCT_FIELDS_PRIORITY.md` - Field priority list

## Status
✅ **All implementation tasks completed!**

Ready for:
- Database migration
- Testing
- Production deployment

