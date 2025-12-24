// Expiry Report JavaScript
// API_BASE is available from app.js (loaded first) via window object

// Get auth token
function getAuthHeaders() {
    // Try to get token from localStorage first (set by login)
    let token = window.getToken ? window.getToken() : localStorage.getItem('access_token');
    
    // If token not in localStorage, try to get from cookie (for server-side auth)
    // Note: JavaScript can't read httponly cookies, so we rely on localStorage
    // If token is missing, the request will still send cookies via credentials: 'include'
    // and server should handle it, but oauth2_scheme expects Authorization header
    
    // For now, return headers with or without token
    // Server's oauth2_scheme will check Authorization header first
    // If that fails, we need to ensure token is in localStorage after login
    if (!token) {
        // Token not found - this might cause 401, but cookies will still be sent
        return { 
            'Content-Type': 'application/json'
        };
    }
    return {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
    };
}

// Format currency
function formatCurrency(amount) {
    return `₹${parseFloat(amount || 0).toFixed(2)}`;
}

// Format date
function formatDate(dateString) {
    if (!dateString) return '-';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-IN', { year: 'numeric', month: 'short', day: 'numeric' });
}

// Load financial years
async function loadFinancialYears() {
    const headers = getAuthHeaders();
    
    try {
        const res = await fetch(`${window.API_BASE || '/api'}/reports/advanced/billing/financial-years`, { 
            headers,
            credentials: 'include'  // Include cookies for authentication
        });
        if (res.ok) {
            const data = await res.json();
            const select = document.getElementById('financialYear');
            
            if (!select) return;
            
            // Clear existing options except first one (Select Financial Year)
            while (select.children.length > 1) {
                select.removeChild(select.lastChild);
            }
            
            // Add "Current FY" option
            const currentOption = document.createElement('option');
            currentOption.value = 'current';
            currentOption.textContent = 'Current FY';
            select.appendChild(currentOption);
            
            // Add financial years from API (includes past 3, current, future 3)
            data.financial_years.forEach(fy => {
                const option = document.createElement('option');
                option.value = fy;
                option.textContent = `FY ${fy}`;
                select.appendChild(option);
            });
            
            // Return promise for chaining
            return Promise.resolve();
        }
    } catch (error) {
        console.error('Error loading financial years:', error);
        // Fallback: Generate years manually if API fails
        generateFinancialYearsFallback();
        return Promise.resolve();
    }
}

// Fallback function to generate financial years if API fails
function generateFinancialYearsFallback() {
    const select = document.getElementById('financialYear');
    if (!select) return;
    
    const today = new Date();
    const currentYear = today.getFullYear();
    const currentMonth = today.getMonth() + 1; // JavaScript months are 0-indexed
    
    // Determine current financial year start
    const currentFyStart = currentMonth >= 4 ? currentYear : currentYear - 1;
    
    // Generate past 3, current, and future 3 years (total 7 years)
    for (let i = -3; i <= 3; i++) {
        const fyStart = currentFyStart + i;
        const fyEnd = fyStart + 1;
        const fy = `${fyStart}-${String(fyEnd).slice(-2)}`;
        
        const option = document.createElement('option');
        option.value = fy;
        option.textContent = `FY ${fy}`;
        select.appendChild(option);
    }
}

// Load expiry report
async function loadReport() {
    const headers = getAuthHeaders();
    const financialYear = document.getElementById('financialYear').value;
    const startDate = document.getElementById('startDate').value;
    const endDate = document.getElementById('endDate').value;
    
    // Build URL
    let url = `${window.API_BASE || '/api'}/reports/advanced/billing/monthwise-expiry?`;
    const params = [];
    
    if (financialYear && financialYear !== '') {
        params.push(`financial_year=${financialYear}`);
    }
    if (startDate) {
        params.push(`start_date=${startDate}`);
    }
    if (endDate) {
        params.push(`end_date=${endDate}`);
    }
    
    if (params.length === 0) {
        if (typeof showAlert === 'function') {
            showAlert('Please select a financial year or date range', 'error');
        }
        return;
    }
    
    url += params.join('&');
    
    try {
        const res = await fetch(url, { 
            headers,
            credentials: 'include'  // Include cookies for authentication
        });
        if (res.ok) {
            const data = await res.json();
            displayReport(data);
        } else {
            const error = await res.json();
            if (typeof showAlert === 'function') {
                showAlert('Error loading report: ' + (error.detail || 'Unknown error'), 'error');
            }
        }
    } catch (error) {
        console.error('Error loading report:', error);
        if (typeof showAlert === 'function') {
            showAlert('Error loading report: ' + error.message, 'error');
        }
    }
}

// Display report
function displayReport(data) {
    // Show period info section
    const periodInfo = document.getElementById('reportPeriodInfo');
    if (periodInfo) {
        periodInfo.style.display = 'block';
    }
    
    // Format and display period
    let periodText = '-';
    if (data.start_date && data.end_date) {
        const startDate = new Date(data.start_date);
        const endDate = new Date(data.end_date);
        const startFormatted = startDate.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
        const endFormatted = endDate.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
        periodText = `${startFormatted} to ${endFormatted}`;
    } else if (data.financial_year) {
        // If financial year, show FY range
        if (data.financial_year === 'current') {
            const today = new Date();
            const currentYear = today.getFullYear();
            const currentMonth = today.getMonth() + 1;
            const fyStart = currentMonth >= 4 ? currentYear : currentYear - 1;
            periodText = `FY ${fyStart}-${String(fyStart + 1).slice(-2)} (1 Apr ${fyStart} to 31 Mar ${fyStart + 1})`;
        } else {
            const fyParts = data.financial_year.split('-');
            if (fyParts.length === 2) {
                const fyStart = parseInt(fyParts[0]);
                periodText = `FY ${data.financial_year} (1 Apr ${fyStart} to 31 Mar ${fyStart + 1})`;
            } else {
                periodText = `FY ${data.financial_year}`;
            }
        }
    }
    
    const periodDisplay = document.getElementById('periodDisplay');
    if (periodDisplay) {
        periodDisplay.textContent = periodText;
    }
    
    // Update summary cards
    document.getElementById('totalCustomers').textContent = data.total_customers || 0;
    document.getElementById('totalRevenue').textContent = formatCurrency(data.total_revenue_lost || 0);
    
    const fyDisplay = document.getElementById('financialYearDisplay');
    if (fyDisplay) {
        if (data.financial_year === 'current') {
            const today = new Date();
            const currentYear = today.getFullYear();
            const currentMonth = today.getMonth() + 1;
            const fyStart = currentMonth >= 4 ? currentYear : currentYear - 1;
            fyDisplay.textContent = `FY ${fyStart}-${String(fyStart + 1).slice(-2)}`;
        } else {
            fyDisplay.textContent = data.financial_year ? `FY ${data.financial_year}` : '-';
        }
    }
    
    // Calculate total subscriptions
    let totalSubs = 0;
    if (data.monthwise_data) {
        data.monthwise_data.forEach(month => {
            totalSubs += month.customer_count || 0;
        });
    }
    const totalSubsEl = document.getElementById('totalSubscriptions');
    if (totalSubsEl) {
        totalSubsEl.textContent = totalSubs;
    }
    
    // Build month-wise table
    let tableHTML = `
        <table class="expiry-table">
            <thead>
                <tr>
                    <th style="text-align: left; width: 120px;">Month</th>
                    <th>Jan</th>
                    <th>Feb</th>
                    <th>Mar</th>
                    <th>Apr</th>
                    <th>May</th>
                    <th>Jun</th>
                    <th>Jul</th>
                    <th>Aug</th>
                    <th>Sep</th>
                    <th>Oct</th>
                    <th>Nov</th>
                    <th>Dec</th>
                    <th style="background: #667eea; color: white;">Total</th>
                </tr>
            </thead>
            <tbody>
                <tr class="month-header">
                    <td style="text-align: left; font-weight: 600;">Customer Count</td>
    `;
    
    let total = 0;
    data.monthwise_data.forEach(month => {
        const count = month.customer_count || 0;
        total += count;
        const monthName = month.month_name_english;
        tableHTML += `
            <td class="clickable-month" onclick="showMonthDetails(${month.month_number}, '${monthName}')" title="Click to view details">
                ${count}
            </td>
        `;
    });
    
    tableHTML += `
                    <td class="total-row">${total}</td>
                </tr>
            </tbody>
        </table>
    `;
    
    document.getElementById('reportTableContainer').innerHTML = tableHTML;
    
    // Store data globally for month details
    window.expiryReportData = data;
}

// Show month details
function showMonthDetails(monthNumber, monthName) {
    if (!window.expiryReportData) return;
    
    const monthData = window.expiryReportData.monthwise_data.find(m => m.month_number === monthNumber);
    if (!monthData || !monthData.subscriptions || monthData.subscriptions.length === 0) {
        if (typeof showAlert === 'function') {
            showAlert(`No expired subscriptions found for ${monthName}`, 'info');
        }
        return;
    }
    
    let detailsHTML = `
        <div class="month-details active">
            <h4>${monthName} (${monthData.month_name_english}) - Expired Subscriptions Details</h4>
            <p><strong>Total Customers:</strong> ${monthData.customer_count}</p>
            <table class="details-table">
                <thead>
                    <tr>
                        <th>Subscription ID</th>
                        <th>Customer Name</th>
                        <th>Email</th>
                        <th>Product</th>
                        <th>Amount</th>
                        <th>Expiry Date</th>
                    </tr>
                </thead>
                <tbody>
    `;
    
    monthData.subscriptions.forEach(sub => {
        detailsHTML += `
            <tr>
                <td>${sub.subscription_id}</td>
                <td>${sub.customer_name}</td>
                <td>${sub.customer_email}</td>
                <td>${sub.product_name}</td>
                <td>${formatCurrency(sub.amount)}</td>
                <td>${formatDate(sub.expiry_date)}</td>
            </tr>
        `;
    });
    
    detailsHTML += `
                </tbody>
            </table>
            <button class="btn btn-secondary" onclick="hideMonthDetails()" style="margin-top: 10px;">Close Details</button>
        </div>
    `;
    
    // Remove existing details
    const container = document.getElementById('monthDetailsContainer');
    container.innerHTML = detailsHTML;
    
    // Initialize DataTable for details table if available
    if (typeof DataTable !== 'undefined' && monthData.subscriptions.length > 0) {
        // Convert table data to array format for DataTable
        const tableData = monthData.subscriptions.map(sub => ({
            id: sub.subscription_id,
            customer_name: sub.customer_name,
            customer_email: sub.customer_email,
            product_name: sub.product_name,
            amount: parseFloat(sub.amount || 0),
            expiry_date: sub.expiry_date
        }));
        
        // Create DataTable container
        const dtContainer = document.createElement('div');
        dtContainer.id = 'expiryDetailsDataTable';
        dtContainer.style.marginTop = '15px';
        
        // Replace the table with DataTable
        const oldTable = container.querySelector('.details-table');
        if (oldTable) {
            oldTable.style.display = 'none';
        }
        container.appendChild(dtContainer);
        
        // Initialize DataTable
        try {
            const table = new DataTable('expiryDetailsDataTable', {
                data: tableData,
                columns: [
                    { key: 'id', label: 'Subscription ID', sortable: true, width: '120px' },
                    { key: 'customer_name', label: 'Customer Name', sortable: true, filterable: true },
                    { key: 'customer_email', label: 'Email', sortable: true, filterable: true },
                    { key: 'product_name', label: 'Product', sortable: true, filterable: true },
                    { 
                        key: 'amount', 
                        label: 'Amount', 
                        sortable: true, 
                        type: 'currency',
                        align: 'right',
                        render: (value) => `₹${parseFloat(value || 0).toFixed(2)}`
                    },
                    { key: 'expiry_date', label: 'Expiry Date', sortable: true, type: 'date' }
                ],
                pagination: { enabled: true, pageSize: 25, pageSizeOptions: [10, 25, 50, 100] },
                sorting: { enabled: true },
                filtering: { enabled: true, global: true },
                export: { enabled: true, formats: ['csv', 'excel', 'print'] },
                showSearch: true,
                showColumnToggle: true,
                showExport: true
            });
            
            window.expiryDetailsTable = table;
        } catch (error) {
            console.error('Error initializing DataTable for expiry details:', error);
            // Fallback: show original table
            if (oldTable) {
                oldTable.style.display = 'table';
            }
        }
    }
    
    // Scroll to details
    container.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Hide month details
function hideMonthDetails() {
    const container = document.getElementById('monthDetailsContainer');
    if (window.expiryDetailsTable) {
        window.expiryDetailsTable = null;
    }
    container.innerHTML = '';
}

// Reset filters
function resetFilters() {
    document.getElementById('financialYear').value = '';
    document.getElementById('startDate').value = '';
    document.getElementById('endDate').value = '';
    document.getElementById('reportTableContainer').innerHTML = '';
    document.getElementById('monthDetailsContainer').innerHTML = '';
    document.getElementById('totalCustomers').textContent = '-';
    document.getElementById('totalRevenue').textContent = '-';
    document.getElementById('financialYearDisplay').textContent = '-';
}

// Refresh report
function refreshReport() {
    loadReport();
    if (typeof showAlert === 'function') {
        showAlert('Report refreshed!', 'success');
    }
}

// Export to CSV
function exportToCSV() {
    if (!window.expiryReportData) {
        if (typeof showAlert === 'function') {
            showAlert('Please load a report first', 'error');
        }
        return;
    }
    
    // Create CSV content
    let csv = 'Month,Jan,Feb,Mar,Apr,May,Jun,Jul,Aug,Sep,Oct,Nov,Dec,Total\n';
    csv += 'Customer Count,';
    
    let total = 0;
    window.expiryReportData.monthwise_data.forEach(month => {
        csv += `${month.customer_count},`;
        total += month.customer_count || 0;
    });
    csv += `${total}\n`;
    
    // Create download link
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    link.setAttribute('href', url);
    link.setAttribute('download', `expiry_report_${window.expiryReportData.financial_year || 'report'}.csv`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    if (typeof showAlert === 'function') {
        showAlert('CSV exported successfully!', 'success');
    }
}

// Make functions globally accessible
window.loadFinancialYears = loadFinancialYears;
window.loadReport = loadReport;
window.showMonthDetails = showMonthDetails;
window.hideMonthDetails = hideMonthDetails;
window.resetFilters = resetFilters;
window.refreshReport = refreshReport;
window.exportToCSV = exportToCSV;

