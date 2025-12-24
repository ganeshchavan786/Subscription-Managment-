// Reports functionality
// API_BASE is available from app.js (loaded first) via window object

async function loadCustomersForFilter() {
    try {
        const response = await fetch(`${window.API_BASE}/customers/`);
        const customers = await response.json();
        const select = document.getElementById('filterCustomer');
        customers.forEach(customer => {
            const option = document.createElement('option');
            option.value = customer.id;
            option.textContent = customer.name;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading customers:', error);
    }
}

async function loadProductsForFilter() {
    try {
        const response = await fetch(`${window.API_BASE}/products/`);
        const products = await response.json();
        const select = document.getElementById('filterProduct');
        products.forEach(product => {
            const option = document.createElement('option');
            option.value = product.id;
            option.textContent = product.name;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading products:', error);
    }
}

// Utility functions are available from app.js (loaded first)

async function generateReport() {
    await applyFilters();
}

async function applyFilters() {
    const status = document.getElementById('filterStatus').value;
    const customerId = document.getElementById('filterCustomer').value;
    const productId = document.getElementById('filterProduct').value;
    
    let url = `${window.API_BASE}/subscriptions/reports/summary?`;
    const params = [];
    if (status) params.push(`status=${status}`);
    if (customerId) params.push(`customer_id=${customerId}`);
    if (productId) params.push(`product_id=${productId}`);
    
    url += params.join('&');
    
    try {
        const response = await fetch(url);
        const data = await response.json();
        
        // Update summary cards
        document.getElementById('totalSubscriptions').textContent = data.total_subscriptions;
        document.getElementById('totalRevenue').textContent = formatCurrency(data.total_revenue);
        
        // Update status breakdown
        const statusBreakdown = document.getElementById('statusBreakdown');
        statusBreakdown.innerHTML = '';
        
        for (const [status, count] of Object.entries(data.status_breakdown)) {
            const statusItem = document.createElement('div');
            statusItem.className = 'status-item';
            statusItem.innerHTML = `
                <div class="label">${status.charAt(0).toUpperCase() + status.slice(1)}</div>
                <div class="count">${count}</div>
            `;
            statusBreakdown.appendChild(statusItem);
        }
        
        // Update detailed table
        // Check if DataTable is available
        if (window.reportsTable && typeof window.reportsTable.updateData === 'function') {
            window.reportsTable.updateData(data.subscriptions);
            return;
        }
        
        // Try to initialize DataTable if container exists
        const dataTableContainer = document.getElementById('reportsDataTable');
        if (dataTableContainer && typeof DataTable !== 'undefined') {
            if (typeof initReportsDataTable === 'function') {
                initReportsDataTable();
                return;
            }
        }
        
        // Fallback to old table body method (only if it exists)
        const tbody = document.getElementById('reportsTableBody');
        if (!tbody) {
            console.warn('reportsTableBody not found and DataTable not initialized. Data may not display.');
            return;
        }
        tbody.innerHTML = '';
        
        if (data.subscriptions.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" style="text-align: center;">No subscriptions found</td></tr>';
        } else {
            data.subscriptions.forEach(sub => {
                const row = tbody.insertRow();
                row.innerHTML = `
                    <td>${sub.id}</td>
                    <td>${sub.customer ? sub.customer.name : 'N/A'}</td>
                    <td>${sub.product ? sub.product.name : 'N/A'}</td>
                    <td><span class="status-badge status-${sub.status}">${sub.status}</span></td>
                    <td>${formatDate(sub.start_date)}</td>
                    <td>${formatDate(sub.end_date)}</td>
                    <td>${formatDate(sub.next_billing_date)}</td>
                    <td>${formatCurrency(sub.amount)}</td>
                `;
            });
        }
        
    } catch (error) {
        showAlert('Error loading report: ' + error.message, 'error');
    }
}

function clearFilters() {
    document.getElementById('filterStatus').value = '';
    document.getElementById('filterCustomer').value = '';
    document.getElementById('filterProduct').value = '';
    applyFilters();
}

// Make functions globally accessible for inline handlers (if needed)
window.generateReport = generateReport;
window.applyFilters = applyFilters;
window.clearFilters = clearFilters;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    loadCustomersForFilter();
    loadProductsForFilter();
    generateReport();
    
    // Attach event listeners
    const refreshBtn = document.getElementById('refreshReportBtn');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', generateReport);
    }
    
    const applyBtn = document.getElementById('applyFiltersBtn');
    if (applyBtn) {
        applyBtn.addEventListener('click', applyFilters);
    }
    
    const clearBtn = document.getElementById('clearFiltersBtn');
    if (clearBtn) {
        clearBtn.addEventListener('click', clearFilters);
    }
});

