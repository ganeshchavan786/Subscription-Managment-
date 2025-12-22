// Advanced Reports JavaScript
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

// Format percentage
function formatPercentage(value) {
    return `${parseFloat(value || 0).toFixed(2)}%`;
}

// Format date
function formatDate(dateString) {
    if (!dateString) return '-';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-IN', { year: 'numeric', month: 'short', day: 'numeric' });
}

// Show report tab
function showReportTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.report-tab').forEach(tab => {
        tab.classList.remove('active');
    });
    document.querySelectorAll('.report-content').forEach(content => {
        content.classList.remove('active');
    });
    
    // Show selected tab
    if (event && event.target) {
        event.target.classList.add('active');
    } else {
        // Find tab button by onclick attribute
        const tabButton = document.querySelector(`.report-tab[onclick*="${tabName}"]`);
        if (tabButton) {
            tabButton.classList.add('active');
        }
    }
    document.getElementById(tabName).classList.add('active');
    
    // Load reports for this tab
    loadTabReports(tabName);
}

// Load reports for specific tab
function loadTabReports(tabName) {
    switch(tabName) {
        case 'financial':
            loadFinancialReports();
            break;
        case 'retention':
            loadRetentionReports();
            break;
        case 'billing':
            loadBillingReports();
            break;
        case 'growth':
            loadGrowthReports();
            break;
        case 'usage':
            loadUsageReports();
            break;
    }
}

// ==================== Financial Reports ====================

async function loadFinancialReports() {
    const headers = getAuthHeaders();
    
    try {
        // Helper function to safely set text content
        const setText = (id, text) => {
            const el = document.getElementById(id);
            if (el) el.textContent = text;
        };
        
        const setHTML = (id, html) => {
            const el = document.getElementById(id);
            if (el) el.innerHTML = html;
        };
        
        // Load MRR
        const mrrRes = await fetch(`${window.API_BASE || '/api'}/reports/advanced/financial/mrr`, { headers });
        if (mrrRes.ok) {
            const mrr = await mrrRes.json();
            setText('mrrValue', formatCurrency(mrr.mrr));
            setText('mrrSubValue', `${mrr.subscription_count} active subscriptions`);
        }
        
        // Load ARR
        const arrRes = await fetch(`${window.API_BASE || '/api'}/reports/advanced/financial/arr`, { headers });
        if (arrRes.ok) {
            const arr = await arrRes.json();
            setText('arrValue', formatCurrency(arr.arr));
            setText('arrSubValue', `Based on MRR: ${formatCurrency(arr.mrr)}`);
        }
        
        // Load NRR
        const startDateEl = document.getElementById('startDate');
        const endDateEl = document.getElementById('endDate');
        const startDate = startDateEl ? startDateEl.value : null;
        const endDate = endDateEl ? endDateEl.value : null;
        
        if (startDate && endDate) {
            const nrrRes = await fetch(
                `${window.API_BASE || '/api'}/reports/advanced/financial/nrr?start_date=${startDate}&end_date=${endDate}`,
                { headers }
            );
            if (nrrRes.ok) {
                const nrr = await nrrRes.json();
                setText('nrrValue', formatPercentage(nrr.nrr_percentage));
                setText('nrrSubValue', 
                    `Starting MRR: ${formatCurrency(nrr.starting_mrr)} | Ending MRR: ${formatCurrency(nrr.ending_mrr)}`);
                
                // Show details
                const details = `
                    <div style="background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%); padding: 20px; border-radius: 12px; margin-top: 20px; border: 1px solid #e9ecef; box-shadow: 0 2px 8px rgba(0,0,0,0.05);">
                        <h4 style="margin-top: 0; font-size: 16px; color: #333; font-weight: 600;">NRR Breakdown</h4>
                        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-top: 15px;">
                            <div><strong>Starting MRR:</strong> ${formatCurrency(nrr.starting_mrr)}</div>
                            <div><strong>Ending MRR:</strong> ${formatCurrency(nrr.ending_mrr)}</div>
                            <div><strong>Churned Revenue:</strong> ${formatCurrency(nrr.churned_revenue)}</div>
                            <div><strong>Net Revenue:</strong> ${formatCurrency(nrr.net_revenue)}</div>
                            <div><strong>NRR:</strong> ${formatPercentage(nrr.nrr_percentage)}</div>
                        </div>
                    </div>
                `;
                setHTML('financialDetails', details);
            }
        }
    } catch (error) {
        console.error('Error loading financial reports:', error);
        if (typeof showAlert === 'function') {
            showAlert('Error loading financial reports: ' + error.message, 'error');
        }
    }
}

// ==================== Retention Reports ====================

async function loadRetentionReports() {
    const headers = getAuthHeaders();
    
    // Helper function to safely set text content
    const setText = (id, text) => {
        const el = document.getElementById(id);
        if (el) el.textContent = text;
    };
    
    const setHTML = (id, html) => {
        const el = document.getElementById(id);
        if (el) el.innerHTML = html;
    };
    
    const startDateEl = document.getElementById('startDate');
    const endDateEl = document.getElementById('endDate');
    const startDate = startDateEl ? startDateEl.value : null;
    const endDate = endDateEl ? endDateEl.value : null;
    
    if (!startDate || !endDate) {
        if (typeof showAlert === 'function') {
            showAlert('Please select start and end dates', 'error');
        }
        return;
    }
    
    try {
        // Load Churn Rate
        const churnRes = await fetch(
            `${window.API_BASE || '/api'}/reports/advanced/retention/churn-rate?start_date=${startDate}&end_date=${endDate}`,
            { headers }
        );
        if (churnRes.ok) {
            const churn = await churnRes.json();
            setText('churnRateValue', formatPercentage(churn.churn_rate));
            setText('churnRateSubValue', 
                `${churn.churned_customers} of ${churn.total_customers_start} customers`);
        }
        
        // Load Retention Rate
        const retentionRes = await fetch(
            `${window.API_BASE || '/api'}/reports/advanced/retention/retention-rate?start_date=${startDate}&end_date=${endDate}`,
            { headers }
        );
        if (retentionRes.ok) {
            const retention = await retentionRes.json();
            setText('retentionRateValue', formatPercentage(retention.retention_rate));
            setText('retentionRateSubValue', 
                `${retention.retained_customers} retained out of ${retention.customers_start} customers`);
        }
        
        // Load CLV
        const clvRes = await fetch(`${window.API_BASE || '/api'}/reports/advanced/retention/clv`, { headers });
        if (clvRes.ok) {
            const clv = await clvRes.json();
            setText('clvValue', formatCurrency(clv.clv));
            setText('clvSubValue', 
                `Avg monthly: ${formatCurrency(clv.avg_monthly_value)} | Lifespan: ${clv.avg_lifespan_months.toFixed(1)} months`);
        }
        
        // Load details
        await loadRetentionDetails(startDate, endDate);
    } catch (error) {
        console.error('Error loading retention reports:', error);
        if (typeof showAlert === 'function') {
            showAlert('Error loading retention reports: ' + error.message, 'error');
        }
    }
}

async function loadRetentionDetails(startDate, endDate) {
    const headers = getAuthHeaders();
    
    try {
        const churnRes = await fetch(
            `${window.API_BASE || '/api'}/reports/advanced/retention/churn-rate?start_date=${startDate}&end_date=${endDate}`,
            { headers }
        );
        if (churnRes.ok) {
            const churn = await churnRes.json();
            
            let churnedTable = '';
            if (churn.churned_customers_list && churn.churned_customers_list.length > 0) {
                churnedTable = `
                    <table class="report-table">
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Customer Name</th>
                                <th>Email</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${churn.churned_customers_list.map(c => `
                                <tr>
                                    <td>${c.id}</td>
                                    <td>${c.name}</td>
                                    <td>${c.email}</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                `;
            } else {
                churnedTable = '<p style="color: #6c757d; padding: 15px;">No churned customers in this period.</p>';
            }
            
            const details = `
                <div style="background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%); padding: 20px; border-radius: 12px; margin-top: 20px; border: 1px solid #e9ecef; box-shadow: 0 2px 8px rgba(0,0,0,0.05);">
                    <h4 style="margin-top: 0; font-size: 16px; color: #333; font-weight: 600;">Churned Customers</h4>
                    ${churnedTable}
                </div>
            `;
            const el = document.getElementById('retentionDetails');
            if (el) el.innerHTML = details;
        }
    } catch (error) {
        console.error('Error loading retention details:', error);
    }
}

// ==================== Billing Reports ====================

async function loadBillingReports() {
    const headers = getAuthHeaders();
    
    // Helper function to safely set text content
    const setText = (id, text) => {
        const el = document.getElementById(id);
        if (el) el.textContent = text;
    };
    
    const setHTML = (id, html) => {
        const el = document.getElementById(id);
        if (el) el.innerHTML = html;
    };
    
    try {
        // Load financial years for dropdown
        await loadFinancialYears();
        
        // Load Renewals (30 days default)
        await loadRenewalReport(30);
        
        // Load Dunning Report
        const dunningRes = await fetch(`${window.API_BASE || '/api'}/reports/advanced/billing/dunning`, { headers });
        if (dunningRes.ok) {
            const dunning = await dunningRes.json();
            setText('dunningCount', dunning.failed_payments_count);
            setText('dunningAmount', `Amount at risk: ${formatCurrency(dunning.total_amount_at_risk)}`);
            
            // Show dunning details
            let dunningTable = '';
            if (dunning.failed_payments && dunning.failed_payments.length > 0) {
                dunningTable = `
                    <table class="report-table">
                        <thead>
                            <tr>
                                <th>Customer</th>
                                <th>Product</th>
                                <th>Amount</th>
                                <th>Days Overdue</th>
                                <th>Next Billing Date</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${dunning.failed_payments.map(p => `
                                <tr>
                                    <td>${p.customer_name} (${p.customer_email})</td>
                                    <td>${p.product_name}</td>
                                    <td>${formatCurrency(p.amount)}</td>
                                    <td>${p.days_overdue} days</td>
                                    <td>${formatDate(p.next_billing_date)}</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                `;
            } else {
                dunningTable = '<p style="color: #6c757d; padding: 15px;">No failed payments or overdue subscriptions.</p>';
            }
            
            const dunningDetails = `
                <div style="background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%); padding: 20px; border-radius: 12px; margin-top: 20px; border: 1px solid #e9ecef; box-shadow: 0 2px 8px rgba(0,0,0,0.05);">
                    <h4 style="margin-top: 0; font-size: 16px; color: #333; font-weight: 600;">Failed Payments / Overdue Subscriptions</h4>
                    ${dunningTable}
                </div>
            `;
            
            const billingDetails = document.getElementById('billingDetails');
            if (billingDetails) {
                billingDetails.innerHTML = (billingDetails.innerHTML || '') + dunningDetails;
            }
        }
        
        // Load Tax Compliance
        const taxRes = await fetch(`${window.API_BASE || '/api'}/reports/advanced/billing/tax-compliance?gst_rate=18.0`, { headers });
        if (taxRes.ok) {
            const tax = await taxRes.json();
            setText('gstAmount', formatCurrency(tax.gst_amount));
            setText('gstSubValue', 
                `Taxable: ${formatCurrency(tax.taxable_amount)} | GST Rate: ${tax.gst_rate}%`);
            
            const taxDetails = `
                <div style="background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%); padding: 20px; border-radius: 12px; margin-top: 20px; border: 1px solid #e9ecef; box-shadow: 0 2px 8px rgba(0,0,0,0.05);">
                    <h4 style="margin-top: 0; font-size: 16px; color: #333; font-weight: 600;">Tax Compliance Details</h4>
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-top: 15px;">
                        <div><strong>Taxable Amount:</strong> ${formatCurrency(tax.taxable_amount)}</div>
                        <div><strong>GST Rate:</strong> ${tax.gst_rate}%</div>
                        <div><strong>GST Amount:</strong> ${formatCurrency(tax.gst_amount)}</div>
                        <div><strong>Total with GST:</strong> ${formatCurrency(tax.total_with_gst)}</div>
                    </div>
                </div>
            `;
            
            const billingDetails = document.getElementById('billingDetails');
            if (billingDetails) {
                billingDetails.innerHTML = (billingDetails.innerHTML || '') + taxDetails;
            }
        }
        
        // Initialize expired count (will be updated when expiry report is loaded)
        setText('expiredCount', '-');
        setText('expiredRevenue', 'Select FY to load');
    } catch (error) {
        console.error('Error loading billing reports:', error);
        if (typeof showAlert === 'function') {
            showAlert('Error loading billing reports: ' + error.message, 'error');
        }
    }
}

async function loadRenewalReport(days) {
    const headers = getAuthHeaders();
    
    try {
        const res = await fetch(
            `${window.API_BASE || '/api'}/reports/advanced/billing/renewals?days=${days}`,
            { headers }
        );
        if (res.ok) {
            const data = await res.json();
            const setText = (id, text) => {
                const el = document.getElementById(id);
                if (el) el.textContent = text;
            };
            setText('renewalsCount', data.renewals_count);
            setText('renewalsRevenue', `Revenue: ${formatCurrency(data.total_revenue)}`);
            
            // Show renewals table
            let renewalsTable = '';
            if (data.renewals && data.renewals.length > 0) {
                renewalsTable = `
                    <table class="report-table">
                        <thead>
                            <tr>
                                <th>Customer</th>
                                <th>Product</th>
                                <th>Amount</th>
                                <th>Renewal Date</th>
                                <th>Days Until</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${data.renewals.map(r => `
                                <tr>
                                    <td>${r.customer_name} (${r.customer_email})</td>
                                    <td>${r.product_name}</td>
                                    <td>${formatCurrency(r.amount)}</td>
                                    <td>${formatDate(r.next_billing_date)}</td>
                                    <td>${r.days_until_renewal} days</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                `;
            } else {
                renewalsTable = `<p style="color: #6c757d; padding: 15px;">No renewals in the next ${days} days.</p>`;
            }
            
            const renewalsDetails = `
                <div style="background: #f8f9fa; padding: 15px; border-radius: 6px; margin-top: 15px;">
                    <h4 style="margin-top: 0; font-size: 14px;">Upcoming Renewals (Next ${days} Days)</h4>
                    ${renewalsTable}
                </div>
            `;
            
            // Remove existing renewals details if any
            const billingDetails = document.getElementById('billingDetails');
            const existingRenewals = billingDetails.querySelector('.renewals-section');
            if (existingRenewals) {
                existingRenewals.remove();
            }
            
            const renewalsDiv = document.createElement('div');
            renewalsDiv.className = 'renewals-section';
            renewalsDiv.innerHTML = renewalsDetails;
            billingDetails.insertBefore(renewalsDiv, billingDetails.firstChild);
        }
    } catch (error) {
        console.error('Error loading renewal report:', error);
        if (typeof showAlert === 'function') {
            showAlert('Error loading renewal report: ' + error.message, 'error');
        }
    }
}

// ==================== Growth Reports ====================

async function loadGrowthReports() {
    const headers = getAuthHeaders();
    
    try {
        // Load Product Performance
        const res = await fetch(`${window.API_BASE || '/api'}/reports/advanced/growth/product-performance`, { headers });
        if (res.ok) {
            const data = await res.json();
            
            let performanceTable = '';
            if (data.products && data.products.length > 0) {
                performanceTable = `
                    <table class="report-table">
                        <thead>
                            <tr>
                                <th>Product Name</th>
                                <th>Price</th>
                                <th>Billing Cycle</th>
                                <th>Total Subscriptions</th>
                                <th>Active</th>
                                <th>Cancelled</th>
                                <th>Total Revenue</th>
                                <th>Active Revenue</th>
                                <th>Avg Value</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${data.products.map(p => `
                                <tr>
                                    <td><strong>${p.product_name}</strong></td>
                                    <td>${formatCurrency(p.price)}</td>
                                    <td>${p.billing_cycle}</td>
                                    <td>${p.total_subscriptions}</td>
                                    <td><span class="status-badge status-active">${p.active_subscriptions}</span></td>
                                    <td><span class="status-badge status-cancelled">${p.cancelled_subscriptions}</span></td>
                                    <td>${formatCurrency(p.total_revenue)}</td>
                                    <td><strong>${formatCurrency(p.active_revenue)}</strong></td>
                                    <td>${formatCurrency(p.avg_subscription_value)}</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                `;
            } else {
                performanceTable = '<p style="color: #6c757d; padding: 15px;">No products found.</p>';
            }
            
            const details = `
                <div style="background: #f8f9fa; padding: 15px; border-radius: 6px; margin-top: 15px;">
                    <h4 style="margin-top: 0; font-size: 14px;">Product/Plan Performance</h4>
                    <p><strong>Total Products:</strong> ${data.total_products}</p>
                    ${performanceTable}
                </div>
            `;
            const el = document.getElementById('growthDetails');
            if (el) el.innerHTML = details;
        }
    } catch (error) {
        console.error('Error loading growth reports:', error);
        if (typeof showAlert === 'function') {
            showAlert('Error loading growth reports: ' + error.message, 'error');
        }
    }
}

// ==================== Usage Reports ====================

async function loadUsageReports() {
    // For now, show product performance as usage report
    // In future, can add usage-based billing tracking
    const details = `
        <div class="info-box">
            <strong>Note:</strong> Usage-based billing reports require usage tracking data. 
            This feature will be available when usage tracking is implemented.
        </div>
        <div style="background: #f8f9fa; padding: 15px; border-radius: 6px; margin-top: 15px;">
            <h4 style="margin-top: 0; font-size: 14px;">Product Usage Overview</h4>
            <p>Currently showing product performance data. Detailed usage metrics coming soon.</p>
        </div>
    `;
    const el = document.getElementById('usageDetails');
    if (el) el.innerHTML = details;
}

// ==================== Utility Functions ====================

function updateDateFilters() {
    // Auto-update when dates change (optional)
}

function applyDateFilters() {
    // Reload all reports with new date filters
    const activeTab = document.querySelector('.report-tab.active');
    if (activeTab) {
        const tabName = activeTab.getAttribute('onclick').match(/'(\w+)'/)[1];
        loadTabReports(tabName);
    }
}

function resetDateFilters() {
    const endDate = new Date();
    const startDate = new Date();
    startDate.setDate(startDate.getDate() - 30);
    
    document.getElementById('endDate').value = endDate.toISOString().split('T')[0];
    document.getElementById('startDate').value = startDate.toISOString().split('T')[0];
    
    applyDateFilters();
}

function loadAllReports() {
    // Load reports for active tab
    const activeTab = document.querySelector('.report-tab.active');
    if (activeTab) {
        const onclickAttr = activeTab.getAttribute('onclick');
        if (onclickAttr) {
            const match = onclickAttr.match(/'(\w+)'/);
            if (match) {
                loadTabReports(match[1]);
            }
        }
    } else {
        // Default to financial tab
        loadTabReports('financial');
    }
}

function refreshAllReports() {
    loadAllReports();
    if (typeof showAlert === 'function') {
        showAlert('Reports refreshed successfully!', 'success');
    }
}

function exportToCSV() {
    // TODO: Implement CSV export
    if (typeof showAlert === 'function') {
        showAlert('CSV export feature coming soon!', 'info');
    }
}

// ==================== Expiry Report ====================

async function loadFinancialYears() {
    const headers = getAuthHeaders();
    
    try {
        const res = await fetch(`${window.API_BASE || '/api'}/reports/advanced/billing/financial-years`, { headers });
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
        }
    } catch (error) {
        console.error('Error loading financial years:', error);
        // Fallback: Generate years manually if API fails
        generateFinancialYearsFallback();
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

async function loadExpiryReport(silent = false) {
    const headers = getAuthHeaders();
    const financialYearEl = document.getElementById('financialYear');
    
    if (!financialYearEl) return;
    
    const financialYear = financialYearEl.value;
    
    if (!financialYear || financialYear === '') {
        // Only show error if not silent (i.e., user explicitly clicked the button)
        if (!silent && typeof showAlert === 'function') {
            showAlert('Please select a financial year', 'error');
        }
        return;
    }
    
    try {
        let url = `${window.API_BASE || '/api'}/reports/advanced/billing/expiry`;
        
        if (financialYear === 'current') {
            // Use current financial year
            url += '?financial_year=current';
        } else {
            url += `?financial_year=${financialYear}`;
        }
        
        const res = await fetch(url, { headers });
        if (res.ok) {
            const data = await res.json();
            
            const setText = (id, text) => {
                const el = document.getElementById(id);
                if (el) el.textContent = text;
            };
            setText('expiredCount', data.expired_count);
            setText('expiredRevenue', `Revenue Lost: ${formatCurrency(data.total_revenue_lost)}`);
            
            // Show expiry details table
            let expiryTable = '';
            if (data.expired_subscriptions && data.expired_subscriptions.length > 0) {
                expiryTable = `
                    <table class="report-table">
                        <thead>
                            <tr>
                                <th>Subscription ID</th>
                                <th>Customer</th>
                                <th>Product</th>
                                <th>Amount</th>
                                <th>Start Date</th>
                                <th>Expiry Date</th>
                                <th>Days Since Expiry</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${data.expired_subscriptions.map(s => `
                                <tr>
                                    <td>${s.subscription_id}</td>
                                    <td>${s.customer_name}<br><small style="color: #6c757d;">${s.customer_email}</small></td>
                                    <td>${s.product_name}</td>
                                    <td>${formatCurrency(s.amount)}</td>
                                    <td>${formatDate(s.start_date)}</td>
                                    <td>${formatDate(s.end_date)}</td>
                                    <td>${s.days_since_expiry !== null ? s.days_since_expiry + ' days' : '-'}</td>
                                    <td><span class="status-badge status-expired">${s.status}</span></td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                `;
            } else {
                expiryTable = `<p style="color: #6c757d; padding: 15px;">No expired subscriptions found for Financial Year ${data.financial_year}.</p>`;
            }
            
            const expiryDetails = `
                <div style="background: #f8f9fa; padding: 15px; border-radius: 6px; margin-top: 15px;">
                    <h4 style="margin-top: 0; font-size: 14px;">Expired Subscriptions - Financial Year ${data.financial_year}</h4>
                    <p><strong>Period:</strong> ${formatDate(data.start_date)} to ${formatDate(data.end_date)}</p>
                    <p><strong>Total Expired:</strong> ${data.expired_count} subscriptions</p>
                    <p><strong>Total Revenue Lost:</strong> ${formatCurrency(data.total_revenue_lost)}</p>
                    ${expiryTable}
                </div>
            `;
            
            // Remove existing expiry details if any
            const billingDetails = document.getElementById('billingDetails');
            const existingExpiry = billingDetails.querySelector('.expiry-section');
            if (existingExpiry) {
                existingExpiry.remove();
            }
            
            const expiryDiv = document.createElement('div');
            expiryDiv.className = 'expiry-section';
            expiryDiv.innerHTML = expiryDetails;
            billingDetails.appendChild(expiryDiv);
        }
    } catch (error) {
        console.error('Error loading expiry report:', error);
        if (typeof showAlert === 'function') {
            showAlert('Error loading expiry report: ' + error.message, 'error');
        }
    }
}

async function loadExpiryReportByDate() {
    const startDate = document.getElementById('startDate').value;
    const endDate = document.getElementById('endDate').value;
    
    if (!startDate || !endDate) {
        if (typeof showAlert === 'function') {
            showAlert('Please select start and end dates', 'error');
        }
        return;
    }
    
    const headers = getAuthHeaders();
    
    try {
        const url = `${window.API_BASE || '/api'}/reports/advanced/billing/expiry?start_date=${startDate}&end_date=${endDate}`;
        const res = await fetch(url, { headers });
        if (res.ok) {
            const data = await res.json();
            
            const setText = (id, text) => {
                const el = document.getElementById(id);
                if (el) el.textContent = text;
            };
            setText('expiredCount', data.expired_count);
            setText('expiredRevenue', `Revenue Lost: ${formatCurrency(data.total_revenue_lost)}`);
            
            // Show expiry details (same as above)
            let expiryTable = '';
            if (data.expired_subscriptions && data.expired_subscriptions.length > 0) {
                expiryTable = `
                    <table class="report-table">
                        <thead>
                            <tr>
                                <th>Subscription ID</th>
                                <th>Customer</th>
                                <th>Product</th>
                                <th>Amount</th>
                                <th>Start Date</th>
                                <th>Expiry Date</th>
                                <th>Days Since Expiry</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${data.expired_subscriptions.map(s => `
                                <tr>
                                    <td>${s.subscription_id}</td>
                                    <td>${s.customer_name}<br><small style="color: #6c757d;">${s.customer_email}</small></td>
                                    <td>${s.product_name}</td>
                                    <td>${formatCurrency(s.amount)}</td>
                                    <td>${formatDate(s.start_date)}</td>
                                    <td>${formatDate(s.end_date)}</td>
                                    <td>${s.days_since_expiry !== null ? s.days_since_expiry + ' days' : '-'}</td>
                                    <td><span class="status-badge status-expired">${s.status}</span></td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                `;
            } else {
                expiryTable = `<p style="color: #6c757d; padding: 15px;">No expired subscriptions found for the selected date range.</p>`;
            }
            
            const expiryDetails = `
                <div style="background: #f8f9fa; padding: 15px; border-radius: 6px; margin-top: 15px;">
                    <h4 style="margin-top: 0; font-size: 14px;">Expired Subscriptions - Custom Date Range</h4>
                    <p><strong>Period:</strong> ${formatDate(data.start_date)} to ${formatDate(data.end_date)}</p>
                    <p><strong>Total Expired:</strong> ${data.expired_count} subscriptions</p>
                    <p><strong>Total Revenue Lost:</strong> ${formatCurrency(data.total_revenue_lost)}</p>
                    ${expiryTable}
                </div>
            `;
            
            const billingDetails = document.getElementById('billingDetails');
            const existingExpiry = billingDetails.querySelector('.expiry-section');
            if (existingExpiry) {
                existingExpiry.remove();
            }
            
            const expiryDiv = document.createElement('div');
            expiryDiv.className = 'expiry-section';
            expiryDiv.innerHTML = expiryDetails;
            billingDetails.appendChild(expiryDiv);
        }
    } catch (error) {
        console.error('Error loading expiry report:', error);
        if (typeof showAlert === 'function') {
            showAlert('Error loading expiry report: ' + error.message, 'error');
        }
    }
}

// Make functions globally accessible
window.showReportTab = showReportTab;
window.loadRenewalReport = loadRenewalReport;
window.loadExpiryReport = loadExpiryReport;
window.loadExpiryReportByDate = loadExpiryReportByDate;
window.loadFinancialYears = loadFinancialYears;
window.updateDateFilters = updateDateFilters;
window.applyDateFilters = applyDateFilters;
window.resetDateFilters = resetDateFilters;
window.refreshAllReports = refreshAllReports;
window.exportToCSV = exportToCSV;

