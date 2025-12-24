# Product Form - Additional Fields Priority List

## Current Fields (Already Implemented)
- ✅ Name (required)
- ✅ Description (optional, textarea)
- ✅ Price (required, float)
- ✅ Billing Cycle (required: monthly, quarterly, yearly)
- ✅ Active Status (checkbox)

---

## 🔴 HIGH PRIORITY (Business Critical for Subscriptions)

### 1. **Product Code/SKU** ⭐⭐⭐
- **Field Name**: `product_code` or `sku`
- **Type**: String(50)
- **Required**: No (but recommended)
- **Why Important**: 
  - Unique product identification
  - Invoice generation
  - Inventory tracking
  - Barcode/QR code support
- **Example**: "PROD-001", "DENTAL-BASIC-MONTHLY"

### 2. **Product Category** ⭐⭐⭐
- **Field Name**: `category`
- **Type**: String(50)
- **Required**: No
- **Why Important**: 
  - Product grouping
  - Filtering and search
  - Reporting by category
  - Subscription type management
- **Example**: "Dental Software", "CRM", "Accounting", "Marketing"

### 3. **Product Type** ⭐⭐⭐
- **Field Name**: `product_type`
- **Type**: Enum/String(30)
- **Options**: `Subscription`, `One-Time`, `Add-on`, `Trial`, `Free`
- **Required**: No (default: Subscription)
- **Why Important**: 
  - Different subscription workflows
  - Pricing strategies
  - Billing logic
- **Example**: "Subscription" for recurring, "One-Time" for single payment

### 4. **Trial Period (Days)** ⭐⭐⭐
- **Field Name**: `trial_period_days`
- **Type**: Integer
- **Required**: No (default: 0)
- **Why Important**: 
  - Free trial subscriptions
  - Customer acquisition
  - Conversion tracking
- **Example**: 7, 14, 30 days

### 5. **Setup Fee** ⭐⭐⭐
- **Field Name**: `setup_fee`
- **Type**: Float/Decimal(10,2)
- **Required**: No (default: 0)
- **Why Important**: 
  - One-time charges
  - Implementation costs
  - Revenue optimization
- **Example**: 5000.00 (one-time setup charge)

### 6. **Currency** ⭐⭐⭐
- **Field Name**: `currency`
- **Type**: String(3)
- **Required**: No (default: INR)
- **Why Important**: 
  - Multi-currency support
  - International customers
  - Exchange rate handling
- **Example**: "INR", "USD", "EUR"

### 7. **Tax Rate/GST Rate** ⭐⭐⭐
- **Field Name**: `tax_rate` or `gst_rate`
- **Type**: Float/Decimal(5,2)
- **Required**: No (default: 0)
- **Why Important**: 
  - Tax calculations (India: 5%, 12%, 18%, 28%)
  - Invoice generation
  - Compliance
- **Example**: 18.00 (for 18% GST)

### 8. **Minimum Subscription Period** ⭐⭐
- **Field Name**: `min_subscription_period`
- **Type**: Integer (months)
- **Required**: No (default: 1)
- **Why Important**: 
  - Contract terms
  - Minimum commitment
  - Revenue assurance
- **Example**: 3 (minimum 3 months subscription)

### 9. **Maximum Subscription Period** ⭐⭐
- **Field Name**: `max_subscription_period`
- **Type**: Integer (months)
- **Required**: No
- **Why Important**: 
  - Contract limitations
  - Pricing tiers
  - Renewal management
- **Example**: 12 (maximum 1 year)

### 10. **Auto-Renewal** ⭐⭐
- **Field Name**: `auto_renewal`
- **Type**: Boolean
- **Required**: No (default: True)
- **Why Important**: 
  - Subscription continuity
  - Revenue retention
  - Customer convenience
- **Example**: True/False

---

## 🟡 MEDIUM PRIORITY (Enhanced Features)

### 11. **Product Tier/Plan Level** ⭐⭐
- **Field Name**: `product_tier`
- **Type**: Enum/String(20)
- **Options**: `Basic`, `Standard`, `Premium`, `Enterprise`, `Custom`
- **Required**: No
- **Why Important**: 
  - Pricing tiers
  - Feature differentiation
  - Upselling opportunities
- **Example**: "Premium"

### 12. **Features List** ⭐⭐
- **Field Name**: `features`
- **Type**: JSON/Text
- **Required**: No
- **Why Important**: 
  - Feature comparison
  - Product marketing
  - Customer communication
- **Example**: `["Feature 1", "Feature 2", "Feature 3"]` or JSON

### 13. **Product Image/Icon** ⭐
- **Field Name**: `image_url` or `icon_url`
- **Type**: String(255)
- **Required**: No
- **Why Important**: 
  - Visual identification
  - UI/UX improvement
  - Marketing materials
- **Example**: "/static/images/products/dental-software.png"

### 14. **Tags** ⭐⭐
- **Field Name**: `tags`
- **Type**: JSON/Comma-separated
- **Required**: No
- **Why Important**: 
  - Product categorization
  - Search and filtering
  - Marketing segmentation
- **Example**: ["Dental", "Cloud", "SaaS", "Monthly"]

### 15. **Discount Allowed** ⭐
- **Field Name**: `discount_allowed`
- **Type**: Boolean
- **Required**: No (default: False)
- **Why Important**: 
  - Pricing flexibility
  - Promotional offers
  - Negotiated rates
- **Example**: True/False

### 16. **Maximum Discount %** ⭐
- **Field Name**: `max_discount_percentage`
- **Type**: Float/Decimal(5,2)
- **Required**: No
- **Why Important**: 
  - Discount limits
  - Revenue protection
  - Sales guidelines
- **Example**: 20.00 (max 20% discount)

### 17. **Stock/Inventory Management** ⭐
- **Field Name**: `stock_quantity` or `inventory_enabled`
- **Type**: Integer/Boolean
- **Required**: No
- **Why Important**: 
  - Physical products
  - Limited availability
  - Inventory tracking
- **Example**: 100 units or True/False

### 18. **Product Status** ⭐⭐
- **Field Name**: `product_status`
- **Type**: Enum/String(20)
- **Options**: `Active`, `Inactive`, `Coming Soon`, `Discontinued`, `Archived`
- **Required**: No (default: Active)
- **Why Important**: 
  - Product lifecycle
  - Availability management
  - Better than just is_active
- **Example**: "Active"

### 19. **Sort Order** ⭐
- **Field Name**: `sort_order`
- **Type**: Integer
- **Required**: No (default: 0)
- **Why Important**: 
  - Display order
  - Featured products
  - UI organization
- **Example**: 1, 2, 3 (display order)

### 20. **Notes/Internal Notes** ⭐
- **Field Name**: `internal_notes`
- **Type**: Text
- **Required**: No
- **Why Important**: 
  - Internal documentation
  - Special instructions
  - Product history
- **Example**: "Special pricing for enterprise customers"

---

## 🟢 LOW PRIORITY (Nice to Have)

### 21. **Support Level**
- **Field Name**: `support_level`
- **Type**: Enum/String(20)
- **Options**: `Basic`, `Standard`, `Premium`, `24/7`
- **Why Important**: Support tier differentiation

### 22. **SLA (Service Level Agreement)**
- **Field Name**: `sla_uptime`
- **Type**: Float
- **Why Important**: Uptime guarantee (e.g., 99.9%)

### 23. **Product URL/Slug**
- **Field Name**: `product_slug` or `url_slug`
- **Type**: String(100)
- **Why Important**: SEO-friendly URLs, public product pages

### 24. **Related Products**
- **Field Name**: `related_products`
- **Type**: JSON (Array of product IDs)
- **Why Important**: Upselling, cross-selling

### 25. **Product Documentation URL**
- **Field Name**: `documentation_url`
- **Type**: String(255)
- **Why Important**: Customer support, self-service

### 26. **API Access Level**
- **Field Name**: `api_access_level`
- **Type**: Enum/String(20)
- **Options**: `None`, `Basic`, `Standard`, `Premium`
- **Why Important**: API usage limits, feature access

### 27. **Storage/Usage Limits**
- **Field Name**: `storage_limit` or `usage_limit`
- **Type**: JSON
- **Why Important**: Feature limits (e.g., storage, API calls)

### 28. **Integration Support**
- **Field Name**: `integrations`
- **Type**: JSON (Array)
- **Why Important**: Available integrations list

### 29. **Product Launch Date**
- **Field Name**: `launch_date`
- **Type**: Date
- **Why Important**: Product lifecycle tracking

### 30. **Product End Date**
- **Field Name**: `end_date` or `discontinuation_date`
- **Type**: Date
- **Why Important**: Product sunset planning

---

## 📊 Implementation Priority Summary

### Phase 1 (Immediate - Critical for Subscriptions)
1. Product Code/SKU
2. Product Category
3. Product Type (Subscription/One-Time/Add-on)
4. Trial Period
5. Setup Fee
6. Currency
7. Tax Rate/GST Rate

### Phase 2 (Short Term - Enhanced Features)
8. Minimum/Maximum Subscription Period
9. Auto-Renewal
10. Product Tier
11. Features List
12. Tags
13. Product Status

### Phase 3 (Medium Term - Advanced Features)
14. Discount Allowed/Max Discount
15. Stock/Inventory
16. Sort Order
17. Notes
18. Image/Icon

### Phase 4 (Long Term - Nice to Have)
19. Support Level
20. SLA
21. Related Products
22. API Access
23. Integration Support

---

## 💡 Recommendations for Different Subscription Types

### For Monthly/Recurring Subscriptions:
- **Must Have**: Product Type, Billing Cycle, Auto-Renewal, Tax Rate
- **Should Have**: Trial Period, Setup Fee, Min/Max Period

### For One-Time Products:
- **Must Have**: Product Type, Price, Tax Rate
- **Should Have**: Setup Fee, Stock Quantity

### For Add-on Products:
- **Must Have**: Product Type, Base Product Link
- **Should Have**: Features, Pricing Model

### For Trial Products:
- **Must Have**: Trial Period, Product Type
- **Should Have**: Conversion tracking, Trial limits

### For Enterprise/Custom Products:
- **Must Have**: Product Tier, Custom Pricing
- **Should Have**: Features List, Support Level, SLA

---

## 🔄 Next Steps

1. Review this list with stakeholders
2. Select fields based on subscription types needed
3. Create database migration
4. Update models, schemas, and controllers
5. Update frontend form (advanced UI like Customer)
6. Update CSV import/export
7. Update subscription creation logic
8. Test thoroughly (25 add, 25 update, 5 delete + audit logs)

---

**Status**: 📋 **PRIORITY LIST CREATED**  
**Last Updated**: 2025-01-22

