# Customer Form - Additional Fields Priority List

## Current Fields (Already Implemented)
- ✅ Name (required)
- ✅ Email (required, unique)
- ✅ Phone (optional)
- ✅ Address (optional, textarea)
- ✅ Active Status (checkbox)

---

## 🔴 HIGH PRIORITY (Business Critical)

### 1. **Company/Organization Name** ⭐⭐⭐
- **Field Name**: `company_name`
- **Type**: String(100)
- **Required**: No (for B2B customers)
- **Why Important**: 
  - Essential for B2B subscription management
  - Separate from contact person name
  - Used in invoices and reports
- **Example**: "Katara Dental Clinic"

### 2. **Contact Person Name** ⭐⭐⭐
- **Field Name**: `contact_person`
- **Type**: String(100)
- **Required**: No
- **Why Important**: 
  - Different from company name
  - For B2B: company name + contact person
  - For B2C: can be same as name
- **Example**: "Dr. Pramit Katara"

### 3. **City** ⭐⭐⭐
- **Field Name**: `city`
- **Type**: String(50)
- **Required**: No
- **Why Important**: 
  - Better address management
  - Location-based reports
  - Tax calculations (GST)
- **Example**: "Mumbai"

### 4. **State** ⭐⭐⭐
- **Field Name**: `state`
- **Type**: String(50)
- **Required**: No
- **Why Important**: 
  - GST calculations (IGST/CGST/SGST)
  - Regional reporting
  - Compliance requirements
- **Example**: "Maharashtra"

### 5. **Pincode/ZIP Code** ⭐⭐⭐
- **Field Name**: `pincode`
- **Type**: String(10)
- **Required**: No
- **Why Important**: 
  - Address validation
  - Delivery/shipping
  - Tax zone identification
- **Example**: "400001"

### 6. **Customer Type** ⭐⭐⭐
- **Field Name**: `customer_type`
- **Type**: Enum/String(20)
- **Options**: `B2B`, `B2C`, `Individual`
- **Required**: No (default: Individual)
- **Why Important**: 
  - Different pricing strategies
  - Different workflows
  - Reporting segmentation
- **Example**: "B2B"

### 7. **GST Number** ⭐⭐⭐
- **Field Name**: `gst_number`
- **Type**: String(15)
- **Required**: No
- **Validation**: GST format (15 chars: 2 state + 10 PAN + 1 check + 1 Z + 1 A)
- **Why Important**: 
  - Mandatory for B2B invoices in India
  - Tax compliance
  - Invoice generation
- **Example**: "27AABCU9603R1ZX"

### 8. **Alternative Email** ⭐⭐
- **Field Name**: `alternate_email`
- **Type**: EmailStr
- **Required**: No
- **Why Important**: 
  - Backup contact method
  - Multiple stakeholders
  - Email delivery redundancy
- **Example**: "billing@company.com"

### 9. **Alternative Phone** ⭐⭐
- **Field Name**: `alternate_phone`
- **Type**: String(20)
- **Required**: No
- **Why Important**: 
  - Mobile + Landline
  - Multiple contact numbers
  - Emergency contact
- **Example**: "+91 98765 43210"

### 10. **Customer Category/Tier** ⭐⭐
- **Field Name**: `customer_tier`
- **Type**: Enum/String(20)
- **Options**: `Premium`, `Standard`, `Basic`, `Enterprise`
- **Required**: No (default: Standard)
- **Why Important**: 
  - Pricing tiers
  - Feature access
  - Support levels
- **Example**: "Premium"

---

## 🟡 MEDIUM PRIORITY (Useful Features)

### 11. **PAN Number** ⭐⭐
- **Field Name**: `pan_number`
- **Type**: String(10)
- **Required**: No
- **Validation**: PAN format (5 letters + 4 digits + 1 letter)
- **Why Important**: 
  - Tax compliance (India)
  - GST validation
  - Financial reporting
- **Example**: "AABCU9603R"

### 12. **Website URL** ⭐
- **Field Name**: `website`
- **Type**: String(255)
- **Required**: No
- **Validation**: URL format
- **Why Important**: 
  - Business verification
  - Marketing insights
  - Reference information
- **Example**: "https://www.kataradental.com"

### 13. **Notes/Remarks** ⭐⭐
- **Field Name**: `notes`
- **Type**: Text
- **Required**: No
- **Why Important**: 
  - Internal notes
  - Customer history
  - Special instructions
- **Example**: "Prefers email communication, VIP customer"

### 14. **Tags** ⭐⭐
- **Field Name**: `tags`
- **Type**: JSON/Array or Comma-separated
- **Required**: No
- **Why Important**: 
  - Categorization
  - Filtering
  - Marketing segmentation
- **Example**: ["VIP", "Dental", "Mumbai", "Premium"]

### 15. **Referral Source** ⭐
- **Field Name**: `referral_source`
- **Type**: String(50)
- **Required**: No
- **Why Important**: 
  - Marketing tracking
  - ROI analysis
  - Campaign effectiveness
- **Example**: "Google Ads", "Referral", "Social Media"

### 16. **Preferred Contact Method** ⭐
- **Field Name**: `preferred_contact`
- **Type**: Enum/String(20)
- **Options**: `Email`, `Phone`, `SMS`, `WhatsApp`
- **Required**: No (default: Email)
- **Why Important**: 
  - Communication preferences
  - Better customer experience
  - Compliance (opt-in)
- **Example**: "Email"

### 17. **Language Preference** ⭐
- **Field Name**: `language`
- **Type**: String(10)
- **Required**: No (default: en)
- **Why Important**: 
  - Localization
  - Email templates
  - Customer communication
- **Example**: "en", "hi", "mr"

### 18. **Timezone** ⭐
- **Field Name**: `timezone`
- **Type**: String(50)
- **Required**: No (default: Asia/Kolkata)
- **Why Important**: 
  - Scheduling
  - Email timing
  - Reports
- **Example**: "Asia/Kolkata"

### 19. **Credit Limit** ⭐
- **Field Name**: `credit_limit`
- **Type**: Decimal(10,2)
- **Required**: No
- **Why Important**: 
  - Financial management
  - Risk assessment
  - Payment terms
- **Example**: 50000.00

### 20. **Payment Terms** ⭐
- **Field Name**: `payment_terms`
- **Type**: String(50)
- **Required**: No
- **Why Important**: 
  - Invoice terms
  - Payment expectations
  - Cash flow management
- **Example**: "Net 30", "Due on Receipt", "Advance"

---

## 🟢 LOW PRIORITY (Nice to Have)

### 21. **Date of Birth** 
- **Field Name**: `date_of_birth`
- **Type**: Date
- **Required**: No
- **Why Important**: 
  - Individual customers
  - Birthday campaigns
  - Age verification

### 22. **Gender**
- **Field Name**: `gender`
- **Type**: Enum/String(10)
- **Options**: `Male`, `Female`, `Other`, `Prefer not to say`
- **Required**: No
- **Why Important**: 
  - Demographic data
  - Marketing segmentation

### 23. **Industry Type**
- **Field Name**: `industry`
- **Type**: String(50)
- **Required**: No
- **Why Important**: 
  - Business categorization
  - Industry-specific features
- **Example**: "Healthcare", "Retail", "IT Services"

### 24. **Customer Since Date**
- **Field Name**: `customer_since`
- **Type**: Date
- **Required**: No
- **Why Important**: 
  - Different from created_at
  - Historical data migration
  - Anniversary tracking

### 25. **Last Contact Date**
- **Field Name**: `last_contact_date`
- **Type**: DateTime
- **Required**: No
- **Why Important**: 
  - Follow-up tracking
  - Customer engagement
  - Sales pipeline

### 26. **Next Follow-up Date**
- **Field Name**: `next_followup_date`
- **Type**: Date
- **Required**: No
- **Why Important**: 
  - Task management
  - Sales pipeline
  - Customer retention

### 27. **Customer Rating/Score**
- **Field Name**: `customer_score`
- **Type**: Integer (1-10)
- **Required**: No
- **Why Important**: 
  - Customer value assessment
  - Priority management
  - Risk scoring

### 28. **Discount Percentage**
- **Field Name**: `discount_percentage`
- **Type**: Decimal(5,2)
- **Required**: No
- **Why Important**: 
  - Custom pricing
  - Loyalty programs
  - Negotiated rates

### 29. **Credit Days**
- **Field Name**: `credit_days`
- **Type**: Integer
- **Required**: No
- **Why Important**: 
  - Payment terms
  - Cash flow
- **Example**: 30 (Net 30 days)

### 30. **Billing Address** (Separate from Address)
- **Field Name**: `billing_address`
- **Type**: Text
- **Required**: No
- **Why Important**: 
  - Different from shipping
  - Invoice generation
  - Tax compliance

### 31. **Shipping Address** (Separate from Address)
- **Field Name**: `shipping_address`
- **Type**: Text
- **Required**: No
- **Why Important**: 
  - Product delivery
  - Physical goods
  - Logistics

### 32. **Social Media Links**
- **Field Name**: `social_media`
- **Type**: JSON
- **Required**: No
- **Why Important**: 
  - Marketing
  - Verification
  - Engagement
- **Example**: `{"facebook": "...", "linkedin": "...", "twitter": "..."}`

---

## 📊 Implementation Priority Summary

### Phase 1 (Immediate - High Business Value)
1. Company Name
2. Contact Person
3. City, State, Pincode
4. Customer Type
5. GST Number
6. Customer Tier

### Phase 2 (Short Term - Enhanced Features)
7. Alternative Email/Phone
8. PAN Number
9. Notes/Remarks
10. Tags
11. Preferred Contact Method

### Phase 3 (Medium Term - Advanced Features)
12. Website URL
13. Referral Source
14. Language/Timezone
15. Credit Limit
16. Payment Terms

### Phase 4 (Long Term - Nice to Have)
17. Date of Birth
18. Industry Type
19. Follow-up Dates
20. Customer Score
21. Billing/Shipping Addresses

---

## 💡 Recommendations

### For Indian Market (GST Compliance):
- **Must Have**: GST Number, PAN Number, State, Pincode
- **Should Have**: Company Name, Customer Type

### For B2B Focus:
- **Must Have**: Company Name, Contact Person, GST Number, Customer Tier
- **Should Have**: Payment Terms, Credit Limit, Notes

### For B2C Focus:
- **Must Have**: Date of Birth, Gender, Preferred Contact
- **Should Have**: Tags, Referral Source, Language

---

## 📝 Notes

- All new fields should be **optional** (except business-critical ones)
- Add proper **validation** (GST format, PAN format, email, URL)
- Consider **database migration** for existing customers
- Update **CSV import** to support new fields
- Add **search/filter** capabilities for new fields
- Update **reports** to include new fields

---

## 🔄 Next Steps

1. Review this list with stakeholders
2. Select fields based on business needs
3. Create database migration
4. Update models, schemas, and controllers
5. Update frontend form
6. Update CSV import/export
7. Update reports and filters
8. Test thoroughly

