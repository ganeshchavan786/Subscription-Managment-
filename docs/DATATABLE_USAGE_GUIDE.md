# 📊 DataTable Framework - Usage Guide

## Quick Start

### 1. Include Files

```html
<!-- CSS -->
<link rel="stylesheet" href="/static/css/datatable.css">

<!-- JavaScript -->
<script src="/static/js/datatable.js"></script>
```

### 2. Create Container

```html
<div id="myTable"></div>
```

### 3. Initialize

```javascript
const table = new DataTable('myTable', {
    data: myDataArray,
    columns: [
        { key: 'id', label: 'ID', sortable: true },
        { key: 'name', label: 'Name', filterable: true },
        { key: 'email', label: 'Email' }
    ]
});
```

---

## Column Configuration

### Basic Column
```javascript
{
    key: 'id',
    label: 'ID'
}
```

### Sortable Column
```javascript
{
    key: 'name',
    label: 'Name',
    sortable: true
}
```

### Filterable Column
```javascript
{
    key: 'email',
    label: 'Email',
    filterable: true
}
```

### Custom Render
```javascript
{
    key: 'customer.name',
    label: 'Customer',
    render: (value, row) => {
        return row.customer?.name || 'N/A';
    }
}
```

### Column Types
```javascript
// Currency
{
    key: 'amount',
    label: 'Amount',
    type: 'currency',
    format: 'INR' // or 'USD'
}

// Date
{
    key: 'created_at',
    label: 'Created',
    type: 'date'
}

// Badge (for status)
{
    key: 'status',
    label: 'Status',
    type: 'badge'
}

// Number
{
    key: 'count',
    label: 'Count',
    type: 'number'
}
```

---

## Features

### Sorting
```javascript
{
    sorting: true,  // Enable sorting
    // Click column header to sort
}
```

### Filtering
```javascript
{
    filtering: true,  // Enable filtering
    showSearch: true  // Show global search box
}
```

### Pagination
```javascript
{
    pagination: {
        enabled: true,
        pageSize: 25,
        pageSizeOptions: [10, 25, 50, 100]
    }
}
```

### Export
```javascript
{
    export: {
        enabled: true,
        formats: ['csv', 'excel', 'pdf', 'print']
    }
}
```

### Row Selection
```javascript
{
    selection: {
        enabled: true,
        multiple: true
    },
    onSelect: (selectedRows) => {
        console.log('Selected:', selectedRows);
    }
}
```

---

## Callbacks

### Row Click
```javascript
{
    onRowClick: (row, index) => {
        console.log('Row clicked:', row);
        // Open edit modal, navigate, etc.
    }
}
```

### Sort
```javascript
{
    onSort: (columnKey, direction) => {
        console.log('Sorted by:', columnKey, direction);
    }
}
```

### Filter
```javascript
{
    onFilter: (filters) => {
        console.log('Filters:', filters);
    }
}
```

---

## Methods

### Refresh Data
```javascript
table.refresh();
```

### Update Data
```javascript
table.updateData(newDataArray);
```

### Get Selected Rows
```javascript
const selected = table.getSelectedRows();
```

---

## Integration Example: Subscriptions

See `static/js/datatable-subscriptions-example.js` for complete example.

### HTML
```html
<div id="subscriptionsDataTable"></div>
```

### JavaScript
```javascript
// Initialize
initSubscriptionsDataTable();

// Refresh after create/update/delete
refreshSubscriptionsTable();
```

---

## Styling

### Custom Class
```javascript
{
    className: 'my-custom-table'
}
```

### Custom CSS
```css
.my-custom-table .datatable-table {
    /* Custom styles */
}
```

---

## Advanced: Server-Side Processing

For large datasets, use server-side processing:

```javascript
const table = new DataTable('myTable', {
    data: async () => {
        const response = await fetch('/api/data/');
        return await response.json();
    },
    columns: [...]
});
```

---

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)

---

## Dependencies

### Required
- None (Vanilla JavaScript)

### Optional (for Excel/PDF export)
```html
<!-- Excel Export -->
<script src="https://cdn.sheetjs.com/xlsx-0.20.0/package/dist/xlsx.full.min.js"></script>

<!-- PDF Export -->
<script src="https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js"></script>
```

---

## Troubleshooting

### Table not showing
- Check container ID matches
- Check data is array
- Check columns are defined

### Sorting not working
- Ensure `sortable: true` on column
- Check data type is sortable

### Export not working
- Check if library is loaded (for Excel/PDF)
- Check browser console for errors

---

## Next Steps

1. Integrate with existing tables
2. Add custom features
3. Customize styling
4. Add server-side processing if needed

