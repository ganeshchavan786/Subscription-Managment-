# Background Jobs UI - Location Guide

## 📍 Where to Find the UI

### **Admin Dashboard → Background Jobs Tab**

1. **Login** to the application: `http://127.0.0.1:8008/login`
2. **Go to Admin Dashboard**: Click on your profile → "Admin Dashboard" OR go to `/admin`
3. **Click on "⚡ Background Jobs" tab** (in the admin tabs section)

---

## 🎯 UI Features

### **Statistics Cards:**
- **Total Jobs**: Total number of jobs in queue
- **Queued**: Jobs waiting to be processed
- **Completed**: Successfully finished jobs
- **Failed**: Jobs that failed

### **Actions:**
- **🔄 Refresh**: Reload jobs list
- **🗑️ Clear Completed**: Clear completed jobs (coming soon)
- **⚠️ Clear All**: Clear all jobs from queue

### **Jobs Table:**
Shows all background jobs with:
- **Job ID**: Unique identifier (first 12 chars)
- **Function**: Task function name (e.g., `send_email_task`)
- **Status**: 
  - 🔵 **Queued** - Waiting to be processed
  - 🟡 **Processing** - Currently running
  - 🟢 **Completed** - Successfully finished
  - 🔴 **Failed** - Error occurred
- **Created**: When job was created
- **Result**: Job result/output (if completed)
- **Error**: Error message (if failed)

---

## 🔗 Direct URL

**Admin Dashboard**: `http://127.0.0.1:8008/admin`

Then click on **"⚡ Background Jobs"** tab

---

## 📸 What You'll See

```
┌─────────────────────────────────────────────────┐
│  ⚡ Background Jobs                             │
│  Monitor and manage background job queue        │
├─────────────────────────────────────────────────┤
│  [Total Jobs: 5] [Queued: 2] [Completed: 2]    │
│  [Failed: 1]                                    │
├─────────────────────────────────────────────────┤
│  [🔄 Refresh] [🗑️ Clear Completed] [⚠️ Clear All]│
├─────────────────────────────────────────────────┤
│  Job ID    │ Function        │ Status    │ ...  │
│  48095477  │ send_email_task │ Queued    │ ...  │
│  4fc187f6  │ process_csv...  │ Completed │ ...  │
└─────────────────────────────────────────────────┘
```

---

## 🧪 Testing the UI

1. **Start Services:**
   - Redis: `redis-server`
   - Worker: `start_worker.bat`
   - App: `python -m uvicorn app.main:app --reload`

2. **Create a Subscription:**
   - This will queue an email job
   - Go to Admin → Background Jobs tab
   - You should see the email job in the queue

3. **Import CSV:**
   - Upload a CSV file
   - Go to Admin → Background Jobs tab
   - You should see the import job

---

## 🔧 API Endpoints

- **GET** `/api/admin/jobs` - Get all jobs (Admin only)
- **DELETE** `/api/admin/jobs` - Clear all jobs (Admin only)

---

## ✅ Success Indicators

- Jobs appear in the table immediately after creation
- Status updates from "Queued" → "Processing" → "Completed"
- Statistics cards update automatically
- Failed jobs show error messages

---

**Happy Monitoring!** 🎉

