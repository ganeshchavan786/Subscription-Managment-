// Expiry Report JavaScript
// API_BASE is available from app.js (loaded first) via window object

// Get auth token
function getAuthHeaders() {
    const token = window.getToken ? window.getToken() : localStorage.getItem('access_token');
    if (!token) {
        return { 'Content-Type': 'application/json' };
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
        const res = await fetch(`${window.API_BASE || '/api'}/reports/advanced/billing/financial-years`, { headers });
        if (res.ok) {
            const data = await res.json();
            const select = document.getElementById('financialYear');
            
            if (!select) return;
            
            // Clear existing options except first two (Select and Current FY)
            while (select.children.length > 2) {
                select.removeChild(select.lastChild);
            }
            
            // Add financial years
            data.financial_years.forEach(fy => {
                const option = document.createElement('option');
                option.value = fy;
                option.textContent = `FY ${fy}`;
                select.appendChild(option);
            });
        }
    } catch (error) {
        console.error('Error loading financial years:', error);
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
        const res = await fetch(url, { headers });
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
    // Update summary cards
    document.getElementById('totalCustomers').textContent = data.total_customers || 0;
    document.getElementById('totalRevenue').textContent = formatCurrency(data.total_revenue_lost || 0);
    document.getElementById('financialYearDisplay').textContent = data.financial_year || '-';
    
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
    
    // Scroll to details
    container.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Hide month details
function hideMonthDetails() {
    document.getElementById('monthDetailsContainer').innerHTML = '';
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

