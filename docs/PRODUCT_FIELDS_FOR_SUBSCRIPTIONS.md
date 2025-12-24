# Product Fields for Different Subscription Types

## 🎯 Overview

Different subscription types need different product fields to work effectively. This document explains which fields are needed for each subscription type.

---

## 📋 Subscription Types & Required Product Fields

### 1. **Monthly Recurring Subscription** 💳

**Use Case**: Customer pays monthly (e.g., ₹1000/month)

**Required Fields:**
- ✅ `billing_cycle` = "monthly" (already exists)
- ✅ `price` = Monthly price (already exists)
- ⭐ `product_type` = "Subscription"
- ⭐ `auto_renewal` = True
- ⭐ `tax_rate` = GST rate (18%, 12%, etc.)
- ⭐ `currency` = "INR"

**Recommended Fields:**
- `trial_period_days` = 7 or 14 (free trial)
- `min_subscription_period` = 1 (minimum 1 month)
- `setup_fee` = 0 or one-time charge

**Example:**
```
Name: "Dental Software - Monthly"
Price: 1000.00
Billing Cycle: monthly
Product Type: Subscription
Auto Renewal: True
Tax Rate: 18.00
Trial Period: 7 days
```

---

### 2. **Quarterly Recurring Subscription** 📅

**Use Case**: Customer pays every 3 months (e.g., ₹2700/quarter = ₹900/month)

**Required Fields:**
- ✅ `billing_cycle` = "quarterly" (already exists)
- ✅ `price` = Quarterly price (already exists)
- ⭐ `product_type` = "Subscription"
- ⭐ `auto_renewal` = True
- ⭐ `tax_rate` = GST rate
- ⭐ `currency` = "INR"

**Recommended Fields:**
- `min_subscription_period` = 3 (minimum 3 months = 1 quarter)
- `trial_period_days` = 14
- `discount_allowed` = True (quarterly discount)

**Example:**
```
Name: "Dental Software - Quarterly"
Price: 2700.00 (₹900/month × 3)
Billing Cycle: quarterly
Product Type: Subscription
Auto Renewal: True
Tax Rate: 18.00
Min Period: 3 months
```

---

### 3. **Yearly/Annual Subscription** 📆

**Use Case**: Customer pays once per year (e.g., ₹10,000/year = ₹833/month)

**Required Fields:**
- ✅ `billing_cycle` = "yearly" (already exists)
- ✅ `price` = Annual price (already exists)
- ⭐ `product_type` = "Subscription"
- ⭐ `auto_renewal` = True
- ⭐ `tax_rate` = GST rate
- ⭐ `currency` = "INR"

**Recommended Fields:**
- `min_subscription_period` = 12 (minimum 1 year)
- `max_discount_percentage` = 20 (annual discount)
- `trial_period_days` = 30 (longer trial for annual)

**Example:**
```
Name: "Dental Software - Annual"
Price: 10000.00 (₹833/month × 12)
Billing Cycle: yearly
Product Type: Subscription
Auto Renewal: True
Tax Rate: 18.00
Min Period: 12 months
Max Discount: 20%
```

---

### 4. **One-Time Purchase** 💰

**Use Case**: Customer pays once, no recurring (e.g., ₹5000 one-time)

**Required Fields:**
- ⭐ `product_type` = "One-Time"
- ✅ `price` = One-time price (already exists)
- ⭐ `tax_rate` = GST rate
- ⭐ `currency` = "INR"

**Recommended Fields:**
- `billing_cycle` = NULL or "one-time"
- `auto_renewal` = False
- `stock_quantity` = If limited availability
- `setup_fee` = 0 (included in price)

**Example:**
```
Name: "Dental Software - Lifetime License"
Price: 50000.00
Product Type: One-Time
Billing Cycle: (none)
Auto Renewal: False
Tax Rate: 18.00
Stock: 100 units
```

---

### 5. **Trial Subscription** 🆓

**Use Case**: Free trial, then converts to paid (e.g., 14 days free, then ₹1000/month)

**Required Fields:**
- ⭐ `product_type` = "Trial"
- ⭐ `trial_period_days` = 14 or 30
- ✅ `price` = Price after trial (already exists)
- ✅ `billing_cycle` = After trial period (already exists)
- ⭐ `auto_renewal` = True

**Recommended Fields:**
- `setup_fee` = 0 (no charge during trial)
- `min_subscription_period` = 1 (after trial)

**Example:**
```
Name: "Dental Software - 14 Day Trial"
Price: 1000.00 (after trial)
Billing Cycle: monthly
Product Type: Trial
Trial Period: 14 days
Auto Renewal: True
Setup Fee: 0
```

---

### 6. **Add-on Product** ➕

**Use Case**: Additional feature/product added to existing subscription (e.g., ₹500/month add-on)

**Required Fields:**
- ⭐ `product_type` = "Add-on"
- ✅ `price` = Add-on price (already exists)
- ✅ `billing_cycle` = Same as base subscription (already exists)
- ⭐ `currency` = Same as base product

**Recommended Fields:**
- `category` = "Add-ons"
- `features` = List of add-on features
- `min_subscription_period` = Same as base product

**Example:**
```
Name: "Advanced Reporting Add-on"
Price: 500.00
Billing Cycle: monthly
Product Type: Add-on
Category: Add-ons
Features: ["Advanced Reports", "Custom Dashboards"]
```

---

### 7. **Free Subscription** 🎁

**Use Case**: Free forever product (e.g., Free tier with limitations)

**Required Fields:**
- ⭐ `product_type` = "Free"
- ✅ `price` = 0.00 (already exists)
- ✅ `billing_cycle` = "monthly" or "yearly" (already exists)
- ⭐ `auto_renewal` = True

**Recommended Fields:**
- `product_tier` = "Free" or "Basic"
- `features` = Limited features list
- `max_subscription_period` = Unlimited or specific

**Example:**
```
Name: "Dental Software - Free Tier"
Price: 0.00
Billing Cycle: monthly
Product Type: Free
Product Tier: Basic
Auto Renewal: True
Features: ["Basic Features", "Limited Storage"]
```

---

### 8. **Enterprise/Custom Subscription** 🏢

**Use Case**: Custom pricing for enterprise customers (e.g., Negotiated ₹50,000/year)

**Required Fields:**
- ⭐ `product_type` = "Subscription"
- ⭐ `product_tier` = "Enterprise"
- ✅ `price` = Base price (already exists)
- ⭐ `discount_allowed` = True
- ⭐ `max_discount_percentage` = Higher limit

**Recommended Fields:**
- `min_subscription_period` = 12 (annual commitment)
- `setup_fee` = Implementation charge
- `features` = Enterprise features list
- `support_level` = "Premium" or "24/7"

**Example:**
```
Name: "Dental Software - Enterprise"
Price: 50000.00 (base, negotiable)
Billing Cycle: yearly
Product Type: Subscription
Product Tier: Enterprise
Discount Allowed: True
Max Discount: 30%
Min Period: 12 months
Support Level: 24/7
```

---

## 🔄 Subscription Workflow by Product Type

### Subscription Type → Workflow:

1. **Subscription** (Monthly/Quarterly/Yearly):
   - Create subscription with start_date
   - Calculate next_billing_date based on billing_cycle
   - Auto-renewal on next_billing_date
   - Send renewal reminders

2. **One-Time**:
   - Create subscription with start_date
   - No next_billing_date
   - No auto-renewal
   - Status = "active" (no renewal)

3. **Trial**:
   - Create subscription with start_date
   - Calculate end_date = start_date + trial_period_days
   - After trial, convert to paid subscription
   - Send trial expiration reminders

4. **Add-on**:
   - Link to base subscription
   - Billing cycle matches base subscription
   - Can be added/removed anytime
   - Prorated billing

5. **Free**:
   - Create subscription with start_date
   - Price = 0
   - Auto-renewal (but no charge)
   - Can upgrade to paid anytime

---

## 📊 Field Priority by Subscription Type

### For Monthly/Quarterly/Yearly Subscriptions:
**Must Have:**
1. Product Type
2. Billing Cycle ✅ (exists)
3. Price ✅ (exists)
4. Tax Rate
5. Currency
6. Auto-Renewal

**Should Have:**
7. Trial Period
8. Setup Fee
9. Min/Max Subscription Period

### For One-Time Products:
**Must Have:**
1. Product Type = "One-Time"
2. Price ✅ (exists)
3. Tax Rate
4. Currency

**Should Have:**
5. Stock Quantity
6. Setup Fee

### For Trial Products:
**Must Have:**
1. Product Type = "Trial"
2. Trial Period Days
3. Price (after trial) ✅ (exists)
4. Billing Cycle (after trial) ✅ (exists)

**Should Have:**
5. Auto-Renewal
6. Conversion Tracking

### For Add-on Products:
**Must Have:**
1. Product Type = "Add-on"
2. Price ✅ (exists)
3. Category = "Add-ons"

**Should Have:**
4. Features List
5. Base Product Link

---

## 💡 Implementation Recommendations

### Phase 1 (Critical for Basic Subscriptions):
1. **Product Type** - Differentiate subscription types
2. **Tax Rate/GST Rate** - Invoice generation
3. **Currency** - Multi-currency support
4. **Auto-Renewal** - Subscription management
5. **Trial Period** - Free trials

### Phase 2 (Enhanced Subscription Management):
6. **Setup Fee** - One-time charges
7. **Min/Max Subscription Period** - Contract terms
8. **Product Tier** - Pricing tiers
9. **Product Category** - Organization

### Phase 3 (Advanced Features):
10. **Discount Allowed/Max Discount** - Pricing flexibility
11. **Features List** - Product differentiation
12. **Tags** - Search and filtering
13. **Product Status** - Lifecycle management

---

## 🎯 Quick Reference

| Subscription Type | Product Type | Billing Cycle | Auto-Renewal | Trial Period | Setup Fee |
|-------------------|--------------|---------------|--------------|--------------|-----------|
| Monthly | Subscription | monthly | Yes | Optional | Optional |
| Quarterly | Subscription | quarterly | Yes | Optional | Optional |
| Yearly | Subscription | yearly | Yes | Optional | Optional |
| One-Time | One-Time | (none) | No | No | Optional |
| Trial | Trial | monthly/yearly | Yes | Required | No |
| Add-on | Add-on | (matches base) | Yes | No | Optional |
| Free | Free | monthly/yearly | Yes | No | No |

---

**Status**: 📋 **RECOMMENDATIONS READY**  
**Last Updated**: 2025-01-22

