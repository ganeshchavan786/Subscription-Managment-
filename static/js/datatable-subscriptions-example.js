/**
 * Example: Using DataTable Framework for Subscriptions
 * This shows how to integrate the DataTable framework with existing subscriptions
 */

// Initialize DataTable for Subscriptions
async function initSubscriptionsDataTable() {
    try {
        // Fetch data
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : {
            'Authorization': `Bearer ${window.getToken ? window.getToken() : localStorage.getItem('access_token')}`
        };
        
        const response = await fetch(`${window.API_BASE || '/api'}/subscriptions/`, {
            headers: headers,
            credentials: 'include'
        });
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }
        
        const subscriptions = await response.json();
        
        // Initialize DataTable
        const table = new DataTable('subscriptionsDataTable', {
            data: subscriptions,
            columns: [
                {
                    key: 'id',
                    label: 'ID',
                    sortable: true,
                    width: '80px',
                    align: 'center'
                },
                {
                    key: 'start_date',
                    label: 'Date',
                    sortable: true,
                    type: 'date',
                    width: '120px'
                },
                {
                    key: 'customer.name',
                    label: 'Customer',
                    sortable: true,
                    filterable: true,
                    render: (value, row) => {
                        return row.customer?.name || 'N/A';
                    }
                },
                {
                    key: 'product.name',
                    label: 'Product',
                    sortable: true,
                    filterable: true,
                    render: (value, row) => {
                        return row.product?.name || 'N/A';
                    }
                },
                {
                    key: 'status',
                    label: 'Status',
                    sortable: true,
                    filterable: true,
                    type: 'badge',
                    width: '100px'
                },
                {
                    key: 'num_users',
                    label: 'Users',
                    sortable: true,
                    type: 'number',
                    align: 'center',
                    width: '80px'
                },
                {
                    key: 'billing_cycle',
                    label: 'Billing',
                    sortable: true,
                    filterable: true,
                    width: '100px'
                },
                {
                    key: 'currency',
                    label: 'Currency',
                    width: '80px',
                    align: 'center'
                },
                {
                    key: 'base_amount',
                    label: 'Base',
                    sortable: true,
                    type: 'currency',
                    align: 'right',
                    width: '120px',
                    render: (value, row) => {
                        const amount = row.base_amount || row.amount || 0;
                        return `₹${parseFloat(amount).toFixed(2)}`;
                    }
                },
                {
                    key: 'tax_amount',
                    label: 'Tax',
                    sortable: true,
                    type: 'currency',
                    align: 'right',
                    width: '120px',
                    render: (value) => {
                        return `₹${parseFloat(value || 0).toFixed(2)}`;
                    }
                },
                {
                    key: 'amount',
                    label: 'Total',
                    sortable: true,
                    type: 'currency',
                    align: 'right',
                    width: '120px',
                    render: (value) => {
                        return `₹${parseFloat(value || 0).toFixed(2)}`;
                    }
                },
                {
                    key: 'end_date',
                    label: 'End Date',
                    sortable: true,
                    type: 'date',
                    width: '120px'
                },
                {
                    key: 'next_billing_date',
                    label: 'Next Billing',
                    sortable: true,
                    type: 'date',
                    width: '120px'
                },
                {
                    key: 'renewal_count',
                    label: 'Renewals',
                    sortable: true,
                    type: 'number',
                    align: 'center',
                    width: '100px'
                },
                {
                    key: 'actions',
                    label: 'Actions',
                    sortable: false,
                    width: '150px',
                    align: 'center',
                    render: (value, row) => {
                        const canEdit = window.userRole === 'admin' || window.userRole === 'staff';
                        if (!canEdit) return '-';
                        
                        return `
                            <button class="btn btn-secondary" onclick="editSubscription(${row.id})" style="padding: 4px 8px; font-size: 12px;">Edit</button>
                            <button class="btn btn-danger" onclick="deleteSubscription(${row.id})" style="padding: 4px 8px; font-size: 12px;">Delete</button>
                        `;
                    }
                }
            ],
            pagination: {
                enabled: true,
                pageSize: 25,
                pageSizeOptions: [10, 25, 50, 100]
            },
            sorting: {
                enabled: true,
                multiColumn: false
            },
            filtering: {
                enabled: true,
                global: true
            },
            export: {
                enabled: true,
                formats: ['csv', 'excel', 'pdf', 'print']
            },
            selection: false, // Enable if needed for bulk actions
            showSearch: true,
            showColumnToggle: true,
            showExport: true,
            onRowClick: (row, index) => {
                // Optional: Handle row click
                console.log('Row clicked:', row);
            }
        });
        
        // Store table instance globally for refresh
        window.subscriptionsTable = table;
        
    } catch (error) {
        console.error('Error initializing subscriptions table:', error);
        showAlert('Error loading subscriptions: ' + error.message, 'error');
    }
}

// Refresh table function
function refreshSubscriptionsTable() {
    if (window.subscriptionsTable) {
        window.subscriptionsTable.refresh();
    } else {
        initSubscriptionsDataTable();
    }
}

// Make available globally
window.initSubscriptionsDataTable = initSubscriptionsDataTable;
window.refreshSubscriptionsTable = refreshSubscriptionsTable;

