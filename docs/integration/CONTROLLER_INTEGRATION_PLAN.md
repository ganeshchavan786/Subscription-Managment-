# Controller Integration Plan - Background Jobs

## 📋 Integration Checklist

### Priority 1: High Impact (Start Here)

#### 1. ✅ Subscription Controller (`app/controllers/subscription_controller.py`)
**Changes Needed:**
- [x] `create_subscription_endpoint` - Queue welcome email (Line ~115)
- [ ] `update_subscription` - Queue status change emails (if status changes)
- [ ] `cancel_subscription` - Queue cancellation email
- [ ] `delete_subscription` - Queue expiry email (if needed)

**Current Code:**
```python
# Line 115 - BLOCKING
await send_subscription_created_email(customer, db_subscription, product)
```

**New Code:**
```python
# NON-BLOCKING
from app.services.job_queue_service import enqueue_email_task
job_id = enqueue_email_task(
    customer_id=customer.id,
    email_type='subscription_created',
    subscription_id=db_subscription.id
)
```

---

#### 2. ✅ Import Controller (`app/controllers/import_controller.py`)
**Changes Needed:**
- [ ] `import_customers_endpoint` - Queue CSV processing
- [ ] `import_products_endpoint` - Queue CSV processing
- [ ] `import_subscriptions_endpoint` - Queue CSV processing

**Current Code:**
```python
# BLOCKING - Large files cause timeout
result = import_customers(db=db, rows=rows, ...)
```

**New Code:**
```python
# NON-BLOCKING
from app.services.job_queue_service import enqueue_csv_import_task
# Save file first, then queue
job_id = enqueue_csv_import_task(
    file_path=saved_file_path,
    import_type='customers',
    user_id=user.id
)
```

---

### Priority 2: Medium Impact

#### 3. Reports Controller (`app/controllers/report_controller.py`)
**Changes Needed:**
- [ ] Large report generation - Queue report tasks
- [ ] Expiry report - Queue if large dataset

---

### Priority 3: Nice to Have

#### 4. Scheduler Service (`app/services/scheduler_service.py`)
**Changes Needed:**
- [ ] Scheduled email reminders - Use delayed jobs
- [ ] Daily cleanup tasks - Use recurring jobs

---

## 🎯 Integration Order

1. **First:** Subscription Controller - Email sending
2. **Second:** Import Controller - CSV processing
3. **Third:** Reports Controller - Large reports
4. **Fourth:** Scheduler - Scheduled tasks

---

## 📝 Files to Modify

1. `app/controllers/subscription_controller.py` ⭐ START HERE
2. `app/controllers/import_controller.py`
3. `app/controllers/report_controller.py` (if exists)
4. `app/services/scheduler_service.py`

---

## ✅ Benefits After Integration

- **Faster Response Times** - No blocking operations
- **Better User Experience** - Instant feedback
- **Scalability** - Handle large operations
- **Reliability** - Failed jobs can retry
- **Monitoring** - Track job status

---

**Ready to start integration!** 🚀

