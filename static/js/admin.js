// Admin page functionality
// API_BASE is available from app.js (loaded first) via window object

// Check authentication and admin role
// Server handles authentication - this is just for client-side role check
function checkAdminAccess() {
    // Server will redirect if not authenticated
    // Check if user role is admin (from template)
    const userRole = window.userRole;
    if (userRole !== 'admin') {
        // Server will handle redirect if not admin
        return false;
    }
    return true;
}

let emailProviders = {};

// Load email providers
async function loadEmailProviders() {
    try {
        const response = await fetch(`${window.API_BASE || '/api'}/admin/email-providers`, {
            credentials: 'include'  // Include cookies for authentication
        });
        emailProviders = await response.json();
        
        const selector = document.getElementById('providerSelector');
        selector.innerHTML = '';
        
        for (const [key, provider] of Object.entries(emailProviders)) {
            const card = document.createElement('div');
            card.className = 'provider-card';
            card.dataset.provider = key;
            card.innerHTML = `
                <h4>${provider.name}</h4>
                <p>${provider.smtp_host}</p>
            `;
            card.onclick = () => selectProvider(key);
            selector.appendChild(card);
        }
    } catch (error) {
        console.error('Error loading providers:', error);
    }
}

// Select email provider
function selectProvider(providerKey) {
    // Update active state
    document.querySelectorAll('.provider-card').forEach(card => {
        card.classList.remove('active');
    });
    document.querySelector(`[data-provider="${providerKey}"]`).classList.add('active');
    
    // Fill form with provider settings
    const provider = emailProviders[providerKey];
    document.getElementById('provider').value = providerKey;
    document.getElementById('smtpHost').value = provider.smtp_host;
    document.getElementById('smtpPort').value = provider.smtp_port;
    document.getElementById('smtpUseTls').checked = provider.smtp_use_tls;
    
    // Show instructions
    const instructionsBox = document.getElementById('providerInstructions');
    if (provider.instructions) {
        instructionsBox.textContent = provider.instructions;
        instructionsBox.style.display = 'block';
    } else {
        instructionsBox.style.display = 'none';
    }
}

// Load current email settings
async function loadEmailSettings() {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        const response = await fetch(`${window.API_BASE || '/api'}/admin/email-settings`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (!response.ok) {
            if (response.status === 401) {
                console.warn('Unauthorized - user may need to login');
            }
            return; // Settings not found or error
        }
        
        const settings = await response.json();
        
        // Check if settings is null (no settings configured)
        if (!settings) {
            return; // No settings found, use defaults
        }
        
        // Fill form
        document.getElementById('settingsId').value = settings.id || '';
        document.getElementById('provider').value = settings.provider || 'custom';
        document.getElementById('smtpHost').value = settings.smtp_host || '';
        document.getElementById('smtpPort').value = settings.smtp_port || 587;
        document.getElementById('smtpUsername').value = settings.smtp_username || '';
        document.getElementById('smtpPassword').value = settings.smtp_password || '';
        document.getElementById('smtpFromEmail').value = settings.smtp_from_email || '';
        document.getElementById('smtpFromName').value = settings.smtp_from_name || 'Subscription SaaS';
        document.getElementById('smtpUseTls').checked = settings.smtp_use_tls !== false;
        
        // Select provider
        if (settings.provider) {
            selectProvider(settings.provider);
        }
    } catch (error) {
        // Silently handle errors - no need to log expected cases
        return;
    }
}

// Save email settings
async function saveEmailSettings(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const settings = {
        provider: document.getElementById('provider').value,
        smtp_host: formData.get('smtp_host'),
        smtp_port: parseInt(formData.get('smtp_port')),
        smtp_username: formData.get('smtp_username'),
        smtp_password: formData.get('smtp_password'),
        smtp_from_email: formData.get('smtp_from_email'),
        smtp_from_name: formData.get('smtp_from_name') || 'Subscription SaaS',
        smtp_use_tls: formData.get('smtp_use_tls') === 'on',
        is_active: true
    };
    
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        const response = await fetch(`${window.API_BASE || '/api'}/admin/email-settings`, {
            method: 'POST',
            headers: headers,
            credentials: 'include',  // Include cookies for authentication
            body: JSON.stringify(settings)
        });
        
        if (response.ok) {
            showAlert('Email settings saved successfully! Settings are encrypted and stored securely.', 'success');
            // Reload settings
            setTimeout(() => loadEmailSettings(), 1000);
        } else {
            const error = await response.json();
            showAlert(error.detail || 'Error saving email settings', 'error');
        }
    } catch (error) {
        showAlert('Error saving email settings: ' + error.message, 'error');
    }
}

// Test email connection
async function testEmailConnection() {
    showAlert('Testing connection...', 'success');
    
    const formData = new FormData(document.getElementById('emailSettingsForm'));
    const settings = {
        smtp_host: formData.get('smtp_host'),
        smtp_port: parseInt(formData.get('smtp_port')),
        smtp_username: formData.get('smtp_username'),
        smtp_password: formData.get('smtp_password'),
        smtp_use_tls: formData.get('smtp_use_tls') === 'on'
    };
    
    // This would require a test endpoint
    showAlert('Connection test feature coming soon. Save settings first to test.', 'success');
}

// Send test email
async function sendTestEmail() {
    const testEmail = document.getElementById('testEmail').value;
    if (!testEmail) {
        showAlert('Please enter a test email address', 'error');
        return;
    }
    
    showAlert('Sending test email...', 'success');
    
    // This would require a test email endpoint
    showAlert('Test email feature coming soon. Make sure settings are saved first.', 'success');
}

// Tab functionality
function openTab(evt, tabName) {
    var i, tabcontent, tablinks;
    
    // Hide all tab content
    tabcontent = document.getElementsByClassName("tab-content");
    for (i = 0; i < tabcontent.length; i++) {
        tabcontent[i].classList.remove("active");
    }
    
    // Remove active class from all tab buttons
    tablinks = document.getElementsByClassName("tab-button");
    for (i = 0; i < tablinks.length; i++) {
        tablinks[i].classList.remove("active");
    }
    
    // Show selected tab and mark button as active
    const tabElement = document.getElementById(tabName);
    if (!tabElement) {
        console.error(`Tab element with id "${tabName}" not found`);
        return;
    }
    
    tabElement.classList.add("active");
    if (evt && evt.currentTarget) {
        evt.currentTarget.classList.add("active");
    }
    
    // Load data for specific tabs
    if (tabName === 'dashboardTab') {
        loadDashboardData();
    } else if (tabName === 'emailTab') {
        // Load email settings only when email tab is opened
        loadEmailProviders();
        loadEmailSettings();
    } else if (tabName === 'systemTab') {
        loadSystemData();
    } else if (tabName === 'usersTab') {
        loadUsers();
        loadCustomersForUser();
    } else if (tabName === 'permissionsTab') {
        loadPermissions();
    } else if (tabName === 'reportsTab') {
        loadReports();
    } else if (tabName === 'auditTab') {
        loadAuditTrail();
    } else if (tabName === 'logsTab') {
        loadLogsStatistics();
        loadLogs();
    } else if (tabName === 'jobsTab') {
        loadJobs();
    }
}

// Load dashboard data
async function loadDashboardData() {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        // Load customers count
        const customersRes = await fetch(`${window.API_BASE || '/api'}/customers/`, {
            headers: headers
        });
        if (customersRes.ok) {
            const customers = await customersRes.json();
            document.getElementById('dashboardCustomers').textContent = customers.length || 0;
        }
        
        // Load products count
        const productsRes = await fetch(`${window.API_BASE || '/api'}/products/`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        if (productsRes.ok) {
            const products = await productsRes.json();
            document.getElementById('dashboardProducts').textContent = products.length || 0;
        }
        
        // Load subscriptions
        const subsRes = await fetch(`${window.API_BASE || '/api'}/subscriptions/`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        if (subsRes.ok) {
            const subscriptions = await subsRes.json();
            const activeSubs = subscriptions.filter(s => s.status === 'active').length;
            document.getElementById('dashboardActiveSubs').textContent = activeSubs || 0;
            
            // Calculate total revenue
            const totalRevenue = subscriptions.reduce((sum, sub) => sum + (sub.amount || 0), 0);
            document.getElementById('dashboardRevenue').textContent = `₹${totalRevenue.toFixed(2)}`;
        }
        
    } catch (error) {
        console.error('Error loading dashboard data:', error);
    }
}

// Load system data
async function loadSystemData() {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        // Load statistics
        const customersRes = await fetch(`${window.API_BASE || '/api'}/customers/`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        if (customersRes.ok) {
            const customers = await customersRes.json();
            document.getElementById('totalCustomers').textContent = customers.length || 0;
        }
        
        const productsRes = await fetch(`${window.API_BASE || '/api'}/products/`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        if (productsRes.ok) {
            const products = await productsRes.json();
            document.getElementById('totalProducts').textContent = products.length || 0;
        }
        
        const subsRes = await fetch(`${window.API_BASE || '/api'}/subscriptions/`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        if (subsRes.ok) {
            const subscriptions = await subsRes.json();
            document.getElementById('totalSubscriptions').textContent = subscriptions.length || 0;
            
            const activeSubs = subscriptions.filter(s => s.status === 'active').length;
            document.getElementById('activeSubscriptions').textContent = activeSubs || 0;
        }
        
        // Check scheduler status
        const emailSettingsRes = await fetch(`${window.API_BASE || '/api'}/admin/email-settings`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        if (emailSettingsRes.ok) {
            document.getElementById('schedulerStatus').textContent = 'Active';
            document.getElementById('schedulerStatus').style.color = '#28a745';
        } else {
            document.getElementById('schedulerStatus').textContent = 'Not Configured';
            document.getElementById('schedulerStatus').style.color = '#dc3545';
        }
    } catch (error) {
        document.getElementById('schedulerStatus').textContent = 'Not Configured';
        document.getElementById('schedulerStatus').style.color = '#dc3545';
    }
}

// ==================== Logs Management ====================

let currentLogsPage = 0;
const logsPerPage = 50;

// Use window.getAuthHeaders from app.js for consistent authentication
// This handles both token-based and cookie-based authentication

async function loadLogsStatistics() {
    const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
    
    try {
        const res = await fetch(`${window.API_BASE || '/api'}/logs/statistics?days=7`, { 
            headers,
            credentials: 'include'  // Include cookies for authentication
        });
        if (res.ok) {
            const stats = await res.json();
            document.getElementById('totalLogs').textContent = stats.total_logs || 0;
            document.getElementById('errorLogs').textContent = stats.error_count || 0;
            document.getElementById('warningLogs').textContent = stats.warning_count || 0;
            document.getElementById('failedLogins').textContent = stats.failed_logins || 0;
        }
    } catch (error) {
        console.error('Error loading log statistics:', error);
    }
}

async function loadLogs() {
    const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
    const level = document.getElementById('logLevel')?.value || '';
    const category = document.getElementById('logCategory')?.value || '';
    const startDate = document.getElementById('logStartDate')?.value || '';
    const endDate = document.getElementById('logEndDate')?.value || '';
    const search = document.getElementById('logSearch')?.value || '';
    
    // Build query parameters
    const params = new URLSearchParams({
        skip: currentLogsPage * logsPerPage,
        limit: logsPerPage
    });
    
    if (level) params.append('level', level);
    if (category) params.append('category', category);
    if (startDate) params.append('start_date', startDate);
    if (endDate) params.append('end_date', endDate);
    if (search) params.append('search', search);
    
    try {
        // Load logs
        const logsRes = await fetch(`${window.API_BASE || '/api'}/logs/?${params}`, { 
            headers,
            credentials: 'include'  // Include cookies for authentication
        });
        
        // Load count
        const countParams = new URLSearchParams();
        if (level) countParams.append('level', level);
        if (category) countParams.append('category', category);
        if (startDate) countParams.append('start_date', startDate);
        if (endDate) countParams.append('end_date', endDate);
        if (search) countParams.append('search', search);
        
        const countRes = await fetch(`${window.API_BASE || '/api'}/logs/count?${countParams}`, { 
            headers,
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (logsRes.ok && countRes.ok) {
            const logs = await logsRes.json();
            const countData = await countRes.json();
            const total = countData.count || 0;
            
            displayLogs(logs, total);
        } else {
            if (typeof showAlert === 'function') {
                showAlert('Error loading logs', 'error');
            }
        }
    } catch (error) {
        console.error('Error loading logs:', error);
        if (typeof showAlert === 'function') {
            showAlert('Error loading logs: ' + error.message, 'error');
        }
    }
}

function displayLogs(logs, total) {
    const tbody = document.getElementById('logsTableBody');
    if (!tbody) return;
    
    if (!logs || logs.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="loading">No logs found</td></tr>';
        if (document.getElementById('logsShowing')) {
            document.getElementById('logsShowing').textContent = '0';
            document.getElementById('logsTotal').textContent = '0';
        }
        return;
    }
    
    tbody.innerHTML = logs.map(log => {
        const timestamp = new Date(log.timestamp).toLocaleString();
        const levelClass = log.level.toLowerCase();
        const statusClass = log.status.toLowerCase();
        
        return `
            <tr>
                <td style="font-size: 11px;">${timestamp}</td>
                <td><span class="status-badge status-${levelClass}">${log.level}</span></td>
                <td style="font-size: 11px;">${log.category}</td>
                <td style="font-size: 11px;">${log.action}</td>
                <td style="font-size: 11px;">${log.user_email || '-'}</td>
                <td style="font-size: 11px;">${log.ip_address || '-'}</td>
                <td><span class="status-badge status-${statusClass}">${log.status}</span></td>
                <td style="font-size: 11px; max-width: 300px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="${log.message}">${log.message}</td>
            </tr>
        `;
    }).join('');
    
    // Update pagination
    if (document.getElementById('logsShowing')) {
        const showing = Math.min((currentLogsPage + 1) * logsPerPage, total);
        document.getElementById('logsShowing').textContent = showing;
        document.getElementById('logsTotal').textContent = total;
        
        // Update pagination buttons
        if (document.getElementById('prevLogsBtn')) {
            document.getElementById('prevLogsBtn').disabled = currentLogsPage === 0;
        }
        if (document.getElementById('nextLogsBtn')) {
            document.getElementById('nextLogsBtn').disabled = showing >= total;
        }
    }
}

function loadLogsPage(direction) {
    if (direction === 'prev' && currentLogsPage > 0) {
        currentLogsPage--;
    } else if (direction === 'next') {
        currentLogsPage++;
    }
    loadLogs();
}

function resetLogFilters() {
    if (document.getElementById('logLevel')) {
        document.getElementById('logLevel').value = '';
        document.getElementById('logCategory').value = '';
        document.getElementById('logStartDate').value = '';
        document.getElementById('logEndDate').value = '';
        document.getElementById('logSearch').value = '';
    }
    currentLogsPage = 0;
    loadLogs();
}

// ==================== Users Management ====================

// Load users
async function loadUsers() {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        const response = await fetch(`${window.API_BASE || '/api'}/users/`, { 
            headers,
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            const users = await response.json();
            // Check if DataTable is available
            if (window.usersTable && typeof window.usersTable.refresh === 'function') {
                window.usersTable.updateData(users);
                return;
            }
            
            // Fallback to old table body method
            const tbody = document.getElementById('usersTableBody');
            if (!tbody) {
                console.warn('usersTableBody not found. DataTable may not be initialized.');
                return;
            }
            tbody.innerHTML = '';
            
            users.forEach(user => {
                const row = tbody.insertRow();
                row.innerHTML = `
                    <td>${user.id}</td>
                    <td>${user.full_name || 'N/A'}</td>
                    <td>${user.email}</td>
                    <td><span class="status-badge status-${user.role}">${user.role}</span></td>
                    <td>${user.customer_id ? `Customer #${user.customer_id}` : 'N/A'}</td>
                    <td>${user.is_active ? 'Active' : 'Inactive'}</td>
                    <td>
                        <button class="btn btn-secondary" onclick="editUser(${user.id})">Edit</button>
                        <button class="btn btn-danger" onclick="deleteUser(${user.id})">Delete</button>
                    </td>
                `;
            });
        } else {
            if (response.status === 401) {
                window.location.href = '/login';
            } else {
                if (typeof showAlert === 'function') {
                    showAlert('Error loading users', 'error');
                }
            }
        }
    } catch (error) {
        if (typeof showAlert === 'function') {
            showAlert('Error loading users: ' + error.message, 'error');
        }
    }
}

// Load customers for dropdown
async function loadCustomersForUser() {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        const response = await fetch(`${window.API_BASE || '/api'}/customers/`, { 
            headers,
            credentials: 'include'  // Include cookies for authentication
        });
        const customers = await response.json();
        const select = document.getElementById('userCustomerId');
        if (!select) return;
        
        select.innerHTML = '<option value="">No Customer</option>';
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

// Create user
async function createUser(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const password = formData.get('password');
    const confirmPassword = formData.get('confirm_password');
    
    if (password && password !== confirmPassword) {
        if (typeof showAlert === 'function') {
            showAlert('Passwords do not match', 'error');
        }
        return;
    }
    
    const user = {
        email: formData.get('email'),
        password: password,
        confirm_password: confirmPassword,
        full_name: formData.get('full_name') || null,
        role: formData.get('role'),
        customer_id: formData.get('customer_id') ? parseInt(formData.get('customer_id')) : null,
        is_active: formData.get('is_active') === 'on'
    };
    
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        const response = await fetch(`${window.API_BASE || '/api'}/users/`, {
            method: 'POST',
            headers,
            credentials: 'include',  // Include cookies for authentication
            body: JSON.stringify(user)
        });
        
        if (response.ok) {
            if (typeof showAlert === 'function') {
                showAlert('User created successfully!', 'success');
            }
            if (typeof closeModal === 'function') {
                closeModal('userModal');
            }
            loadUsers();
        } else {
            const error = await response.json();
            if (typeof showAlert === 'function') {
                showAlert(error.detail || 'Error creating user', 'error');
            }
        }
    } catch (error) {
        if (typeof showAlert === 'function') {
            showAlert('Error creating user: ' + error.message, 'error');
        }
    }
}

// Edit user
async function editUser(id) {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        const response = await fetch(`${window.API_BASE || '/api'}/users/${id}`, { 
            headers,
            credentials: 'include'  // Include cookies for authentication
        });
        const user = await response.json();
        
        document.getElementById('userId').value = user.id;
        document.getElementById('userFullName').value = user.full_name || '';
        document.getElementById('userEmail').value = user.email;
        document.getElementById('userRole').value = user.role;
        document.getElementById('userCustomerId').value = user.customer_id || '';
        document.getElementById('userIsActive').checked = user.is_active;
        
        // Password fields optional for edit
        const passwordField = document.getElementById('userPassword');
        const confirmPasswordField = document.getElementById('userConfirmPassword');
        if (passwordField) passwordField.required = false;
        if (confirmPasswordField) confirmPasswordField.required = false;
        
        const form = document.getElementById('userForm');
        if (form) form.onsubmit = updateUser;
        if (typeof openModal === 'function') {
            openModal('userModal');
        }
    } catch (error) {
        if (typeof showAlert === 'function') {
            showAlert('Error loading user: ' + error.message, 'error');
        }
    }
}

// Update user
async function updateUser(event) {
    event.preventDefault();
    const id = document.getElementById('userId').value;
    const formData = new FormData(event.target);
    
    const updateData = {
        full_name: formData.get('full_name') || null,
        email: formData.get('email'),
        role: formData.get('role'),
        customer_id: formData.get('customer_id') ? parseInt(formData.get('customer_id')) : null,
        is_active: formData.get('is_active') === 'on'
    };
    
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        const response = await fetch(`${window.API_BASE || '/api'}/users/${id}`, {
            method: 'PUT',
            headers,
            credentials: 'include',  // Include cookies for authentication
            body: JSON.stringify(updateData)
        });
        
        if (response.ok) {
            if (typeof showAlert === 'function') {
                showAlert('User updated successfully!', 'success');
            }
            if (typeof closeModal === 'function') {
                closeModal('userModal');
            }
            loadUsers();
        } else {
            const error = await response.json();
            if (typeof showAlert === 'function') {
                showAlert(error.detail || 'Error updating user', 'error');
            }
        }
    } catch (error) {
        if (typeof showAlert === 'function') {
            showAlert('Error updating user: ' + error.message, 'error');
        }
    }
}

// Delete user
async function deleteUser(id) {
    if (!confirm('Are you sure you want to delete this user?')) return;
    
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        const response = await fetch(`${window.API_BASE || '/api'}/users/${id}`, {
            method: 'DELETE',
            headers,
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            if (typeof showAlert === 'function') {
                showAlert('User deleted successfully!', 'success');
            }
            loadUsers();
        } else {
            if (typeof showAlert === 'function') {
                showAlert('Error deleting user', 'error');
            }
        }
    } catch (error) {
        if (typeof showAlert === 'function') {
            showAlert('Error deleting user: ' + error.message, 'error');
        }
    }
}

// ==================== Permissions Management ====================

const resources = [
    { name: "customers", actions: ["view", "create", "update", "delete", "import"] },
    { name: "products", actions: ["view", "create", "update", "delete", "import"] },
    { name: "subscriptions", actions: ["view", "create", "update", "delete", "import"] },
    { name: "reports", actions: ["view", "create", "export", "delete"] },
    { name: "admin", actions: ["view", "manage"] },
    { name: "users", actions: ["view", "create", "update", "delete"] },
    { name: "permissions", actions: ["manage"] }
];

let permissionsData = {};
let selectedRole = null;
let availableRoles = ['admin', 'staff', 'customer']; // Default roles

async function loadPermissions() {
    try {
        const token = window.getToken ? window.getToken() : localStorage.getItem('access_token');
        const response = await fetch(`${window.API_BASE || '/api'}/permissions/`, {
            headers: {
                'Authorization': `Bearer ${token}`
            },
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (!response.ok) {
            throw new Error('Failed to load permissions');
        }
        
        permissionsData = await response.json();
        
        // Extract available roles from permissions data
        availableRoles = Object.keys(permissionsData);
        
        // Update role selector dropdown
        updateRoleSelector();
        
        // Setup role selector change handler
        const roleSelector = document.getElementById('roleSelector');
        if (roleSelector) {
            // Remove existing handler to avoid duplicates
            roleSelector.onchange = null;
            if (roleSelector._changeHandler) {
                roleSelector.removeEventListener('change', roleSelector._changeHandler);
            }
            
            // Create new handler
            roleSelector._changeHandler = function() {
                selectedRole = this.value;
                console.log('Role selector changed to:', selectedRole);
                if (selectedRole) {
                    displayRolePermissions(selectedRole);
                } else {
                    document.getElementById('permissionsDisplay').style.display = 'none';
                    document.getElementById('adminReadOnlyMessage').style.display = 'none';
                }
            };
            
            roleSelector.addEventListener('change', roleSelector._changeHandler);
            
            // Allow admin to be selected programmatically for viewing
            // But show it as read-only
            const adminOption = roleSelector.querySelector('option[value="admin"]');
            if (adminOption) {
                adminOption.removeAttribute('disabled');
            }
        }
    } catch (error) {
        if (typeof showAlert === 'function') {
            showAlert('Error loading permissions: ' + error.message, 'error');
        }
    }
}

function updateRoleSelector() {
    const roleSelector = document.getElementById('roleSelector');
    if (!roleSelector) return;
    
    const currentValue = roleSelector.value;
    roleSelector.innerHTML = '<option value="">-- Select Role --</option>';
    
    // Add admin (read-only)
    const adminOption = document.createElement('option');
    adminOption.value = 'admin';
    adminOption.textContent = 'Admin (Read Only)';
    adminOption.disabled = true;
    roleSelector.appendChild(adminOption);
    
    // Add other roles (excluding admin)
    availableRoles.filter(r => r !== 'admin').sort().forEach(role => {
        const option = document.createElement('option');
        option.value = role;
        option.textContent = role.charAt(0).toUpperCase() + role.slice(1);
        roleSelector.appendChild(option);
    });
    
    // Restore previous selection if still valid
    if (currentValue && availableRoles.includes(currentValue)) {
        roleSelector.value = currentValue;
    }
}

async function createNewRole() {
    const roleNameInput = document.getElementById('newRoleName');
    if (!roleNameInput) return;
    
    const roleName = roleNameInput.value.trim().toLowerCase();
    
    // Validation
    if (!roleName) {
        if (typeof showAlert === 'function') {
            showAlert('Please enter a role name', 'error');
        }
        return;
    }
    
    // Check if role name is valid (alphanumeric and underscores only)
    if (!/^[a-z0-9_]+$/.test(roleName)) {
        if (typeof showAlert === 'function') {
            showAlert('Role name can only contain lowercase letters, numbers, and underscores', 'error');
        }
        return;
    }
    
    // Check if role already exists
    if (availableRoles.includes(roleName)) {
        if (typeof showAlert === 'function') {
            showAlert('Role already exists', 'error');
        }
        return;
    }
    
    // Check reserved role names
    if (['admin', 'staff', 'customer'].includes(roleName)) {
        if (typeof showAlert === 'function') {
            showAlert('This role name is reserved. Please choose a different name.', 'error');
        }
        return;
    }
    
    try {
        const token = window.getToken ? window.getToken() : localStorage.getItem('access_token');
        
        // Create default permissions for new role (all false initially)
        const defaultPermissions = [];
        resources.forEach(resource => {
            resource.actions.forEach(action => {
                defaultPermissions.push({
                    resource: resource.name,
                    action: action,
                    allowed: false // Start with no permissions, user can enable them
                });
            });
        });
        
        // Save permissions for new role
        const response = await fetch(`${window.API_BASE || '/api'}/permissions/bulk-update`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            credentials: 'include',  // Include cookies for authentication
            body: JSON.stringify({
                role: roleName,
                permissions: defaultPermissions
            })
        });
        
        if (response.ok) {
            if (typeof showAlert === 'function') {
                showAlert(`Role "${roleName}" created successfully! All permissions are disabled by default. Please select the role and enable required permissions.`, 'success');
            }
            
            // Clear input
            roleNameInput.value = '';
            
            // Reload permissions and update dropdown
            await loadPermissions();
            
            // Auto-select the new role
            const roleSelector = document.getElementById('roleSelector');
            if (roleSelector) {
                roleSelector.value = roleName;
                selectedRole = roleName;
                displayRolePermissions(roleName);
            }
        } else {
            const error = await response.json();
            if (typeof showAlert === 'function') {
                showAlert(error.detail || 'Failed to create role', 'error');
            }
        }
    } catch (error) {
        if (typeof showAlert === 'function') {
            showAlert('Error creating role: ' + error.message, 'error');
        }
    }
}

function displayRolePermissions(role) {
    console.log('displayRolePermissions called with role:', role);
    
    // Update selectedRole variable to ensure it's always in sync
    selectedRole = role;
    
    const displayDiv = document.getElementById('permissionsDisplay');
    const loadingDiv = document.getElementById('permissionsLoading');
    const permissionsList = document.getElementById('permissionsList');
    const selectedRoleName = document.getElementById('selectedRoleName');
    const adminReadOnlyMessage = document.getElementById('adminReadOnlyMessage');
    const saveBtn = document.getElementById('savePermissionsBtn');
    
    if (!displayDiv || !permissionsList) {
        console.error('Required elements not found for permissions display');
        return;
    }
    
    // Show loading
    if (loadingDiv) loadingDiv.style.display = 'block';
    displayDiv.style.display = 'none';
    
    // Check if admin role (non-editable)
    const isAdminRole = role === 'admin';
    
    // Update role name
    if (selectedRoleName) {
        selectedRoleName.textContent = role.toUpperCase();
    }
    
    // Show/hide admin read-only message
    if (adminReadOnlyMessage) {
        adminReadOnlyMessage.style.display = isAdminRole ? 'block' : 'none';
    }
    
    // Hide save button for admin
    if (saveBtn) {
        saveBtn.style.display = isAdminRole ? 'none' : 'block';
    }
    
    // Get permissions for selected role
    const rolePermissions = permissionsData[role] || [];
    const permissionMap = {};
    rolePermissions.forEach(p => {
        if (!permissionMap[p.resource]) {
            permissionMap[p.resource] = {};
        }
        permissionMap[p.resource][p.action] = p;
    });
    
    // Clear and build permissions list
    permissionsList.innerHTML = '';
    
    resources.forEach(resource => {
        const resourceCard = document.createElement('div');
        resourceCard.className = 'permission-resource-card';
        
        // Resource title with Select All
        const resourceTitle = document.createElement('div');
        resourceTitle.className = 'permission-resource-title';
        
        const resourceNameSpan = document.createElement('span');
        resourceNameSpan.textContent = resource.name.charAt(0).toUpperCase() + resource.name.slice(1);
        resourceTitle.appendChild(resourceNameSpan);
        
        // Select All checkbox (only if not admin role)
        if (!isAdminRole) {
            const selectAllContainer = document.createElement('div');
            selectAllContainer.className = 'select-all-container';
            
            const selectAllCheckbox = document.createElement('input');
            selectAllCheckbox.type = 'checkbox';
            selectAllCheckbox.id = `select-all-${role}-${resource.name}`;
            selectAllCheckbox.dataset.role = role;
            selectAllCheckbox.dataset.resource = resource.name;
            
            // Check if all permissions for this resource are enabled
            let allEnabled = true;
            resource.actions.forEach(action => {
                const perm = permissionMap[resource.name]?.[action];
                if (!perm || !perm.allowed) {
                    allEnabled = false;
                }
            });
            selectAllCheckbox.checked = allEnabled;
            
            // Select All change handler
            selectAllCheckbox.onchange = function() {
                const resourceCheckboxes = document.querySelectorAll(
                    `input[data-role="${role}"][data-resource="${resource.name}"][data-action]`
                );
                resourceCheckboxes.forEach(cb => {
                    cb.checked = this.checked;
                });
            };
            
            const selectAllLabel = document.createElement('label');
            selectAllLabel.htmlFor = selectAllCheckbox.id;
            selectAllLabel.textContent = 'Select All';
            
            selectAllContainer.appendChild(selectAllCheckbox);
            selectAllContainer.appendChild(selectAllLabel);
            resourceTitle.appendChild(selectAllContainer);
        }
        
        resourceCard.appendChild(resourceTitle);
        
        // Actions container
        const actionsContainer = document.createElement('div');
        actionsContainer.className = 'permission-actions';
        
        const resourceCheckboxes = []; // Store checkboxes for this resource
        
        resource.actions.forEach(action => {
            const perm = permissionMap[resource.name]?.[action];
            const allowed = perm ? perm.allowed : false;
            
            const actionItem = document.createElement('div');
            actionItem.className = 'permission-action-item';
            
            const checkbox = document.createElement('input');
            checkbox.type = 'checkbox';
            checkbox.id = `perm-${role}-${resource.name}-${action}`;
            checkbox.checked = allowed;
            checkbox.dataset.role = role;
            checkbox.dataset.resource = resource.name;
            checkbox.dataset.action = action;
            
            // Disable checkboxes for admin role
            if (isAdminRole) {
                checkbox.disabled = true;
                checkbox.style.cursor = 'not-allowed';
                checkbox.style.opacity = '0.6';
            } else {
                // Add change handler to update Select All checkbox
                checkbox.onchange = function() {
                    updateSelectAllCheckbox(role, resource.name);
                };
            }
            
            const label = document.createElement('label');
            label.htmlFor = checkbox.id;
            label.textContent = action.charAt(0).toUpperCase() + action.slice(1);
            
            // Disable label click for admin
            if (isAdminRole) {
                label.style.cursor = 'not-allowed';
                label.style.opacity = '0.6';
                label.onclick = (e) => e.preventDefault();
            }
            
            actionItem.appendChild(checkbox);
            actionItem.appendChild(label);
            actionsContainer.appendChild(actionItem);
            
            resourceCheckboxes.push(checkbox);
        });
        
        resourceCard.appendChild(actionsContainer);
        permissionsList.appendChild(resourceCard);
    });
    
    // Hide loading, show display
    if (loadingDiv) loadingDiv.style.display = 'none';
    displayDiv.style.display = 'block';
}

function updateSelectAllCheckbox(role, resourceName) {
    const selectAllCheckbox = document.getElementById(`select-all-${role}-${resourceName}`);
    if (!selectAllCheckbox) return;
    
    // Get all checkboxes for this resource
    const resourceCheckboxes = document.querySelectorAll(
        `input[data-role="${role}"][data-resource="${resourceName}"][data-action]`
    );
    
    // Check if all are enabled
    let allEnabled = true;
    let allDisabled = true;
    
    resourceCheckboxes.forEach(cb => {
        if (cb.checked) {
            allDisabled = false;
        } else {
            allEnabled = false;
        }
    });
    
    // Update Select All checkbox
    // If all enabled, check it
    // If all disabled, uncheck it
    // If mixed, leave it unchecked (or you could use indeterminate state)
    selectAllCheckbox.checked = allEnabled;
    selectAllCheckbox.indeterminate = !allEnabled && !allDisabled;
}

async function saveSelectedRolePermissions() {
    console.log('saveSelectedRolePermissions called, selectedRole:', selectedRole);
    
    // Get role from selector if selectedRole is null
    const roleSelector = document.getElementById('roleSelector');
    if (!selectedRole && roleSelector && roleSelector.value) {
        selectedRole = roleSelector.value;
        console.log('Using role from selector:', selectedRole);
    }
    
    if (!selectedRole || selectedRole === '') {
        if (typeof showAlert === 'function') {
            showAlert('Please select a role first', 'error');
        }
        console.error('No role selected');
        return;
    }
    
    // Prevent saving admin permissions
    if (selectedRole === 'admin') {
        if (typeof showAlert === 'function') {
            showAlert('Admin role permissions cannot be modified', 'error');
        }
        console.warn('Attempted to save admin permissions');
        return;
    }
    
    try {
        const token = window.getToken ? window.getToken() : localStorage.getItem('access_token');
        if (!token) {
            if (typeof showAlert === 'function') {
                showAlert('Authentication required. Please login again.', 'error');
            }
            console.error('No authentication token found');
            return;
        }
        
        // Get only permission checkboxes (exclude Select All checkboxes)
        const checkboxes = document.querySelectorAll(`input[data-role="${selectedRole}"][data-resource][data-action]`);
        console.log('Found checkboxes:', checkboxes.length);
        
        if (checkboxes.length === 0) {
            if (typeof showAlert === 'function') {
                showAlert('No permissions found to save', 'error');
            }
            console.error('No checkboxes found for role:', selectedRole);
            return;
        }
        
        const permissions = [];
        checkboxes.forEach(checkbox => {
            // Only include checkboxes with all required data attributes
            if (checkbox.dataset.resource && checkbox.dataset.action) {
                permissions.push({
                    resource: checkbox.dataset.resource,
                    action: checkbox.dataset.action,
                    allowed: checkbox.checked === true
                });
            }
        });
        
        console.log('Collected permissions:', permissions.length, permissions);
        
        if (permissions.length === 0) {
            if (typeof showAlert === 'function') {
                showAlert('No valid permissions to save', 'error');
            }
            console.error('No valid permissions collected');
            return;
        }
        
        const requestBody = {
            role: selectedRole,
            permissions: permissions
        };
        
        console.log('Sending request:', requestBody);
        
        const response = await fetch(`${window.API_BASE || '/api'}/permissions/bulk-update`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            credentials: 'include',  // Include cookies for authentication
            body: JSON.stringify(requestBody)
        });
        
        console.log('Response status:', response.status);
        
        const responseData = await response.json();
        console.log('Response data:', responseData);
        
        if (response.ok) {
            if (typeof showAlert === 'function') {
                showAlert(`Permissions saved successfully for ${selectedRole.toUpperCase()}`, 'success');
            }
            // Reload permissions and refresh display
            await loadPermissions();
            if (selectedRole) {
                displayRolePermissions(selectedRole);
            }
        } else {
            if (typeof showAlert === 'function') {
                showAlert(responseData.detail || 'Failed to save permissions', 'error');
            }
            console.error('Permission save error:', responseData);
        }
    } catch (error) {
        console.error('Error saving permissions:', error);
        if (typeof showAlert === 'function') {
            showAlert('Error saving permissions: ' + error.message, 'error');
        }
    }
}

// ==================== Audit Trail Management ====================

let auditTrailOffset = 0;
const auditTrailLimit = 100; // Increased limit to show more records
let auditTrailTotal = 0;

async function loadAuditTrail() {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        
        // Build query parameters
        const params = new URLSearchParams();
        params.append('limit', auditTrailLimit.toString());
        params.append('offset', auditTrailOffset.toString());
        
        const action = document.getElementById('auditAction')?.value;
        const resourceType = document.getElementById('auditResourceType')?.value;
        const status = document.getElementById('auditStatus')?.value;
        const startDate = document.getElementById('auditStartDate')?.value;
        const endDate = document.getElementById('auditEndDate')?.value;
        const search = document.getElementById('auditSearch')?.value;
        
        // Only add filters if they have actual values (not "All" or empty)
        if (action && action !== 'All Actions' && action !== '') params.append('action', action);
        if (resourceType && resourceType !== 'All Resources' && resourceType !== '') params.append('resource_type', resourceType);
        if (status && status !== 'All Status' && status !== '') params.append('status', status);
        if (startDate && startDate.trim()) {
            // HTML date input gives YYYY-MM-DD format, convert to ISO
            params.append('start_date', startDate + 'T00:00:00');
        }
        if (endDate && endDate.trim()) {
            // HTML date input gives YYYY-MM-DD format, convert to ISO
            params.append('end_date', endDate + 'T23:59:59');
        }
        if (search && search.trim()) params.append('search', search.trim());
        
        const response = await fetch(`${window.API_BASE || '/api'}/audit/?${params.toString()}`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (!response.ok) {
            if (response.status === 401) {
                if (typeof showAlert === 'function') {
                    showAlert('Unauthorized to load audit trail. Please login as admin.', 'error');
                }
                return;
            }
            throw new Error(`HTTP ${response.status}`);
        }
        
        const auditTrails = await response.json();
        
        // Get total count
        const countParams = new URLSearchParams(params);
        countParams.set('limit', '1');
        countParams.set('offset', '0');
        const countResponse = await fetch(`${window.API_BASE || '/api'}/audit/count?${countParams.toString()}`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        if (countResponse.ok) {
            const countData = await countResponse.json();
            auditTrailTotal = countData.total || 0;
        }
        
        // Update statistics
        updateAuditStatistics(auditTrails);
        
        // Display audit trails
        const tbody = document.getElementById('auditTableBody');
        if (tbody) {
            tbody.innerHTML = '';
            
            if (auditTrails.length === 0) {
                tbody.innerHTML = '<tr><td colspan="9" class="loading">No audit trail records found. Try clearing filters or check date range.</td></tr>';
                return;
            }
            
            auditTrails.forEach(audit => {
                const row = tbody.insertRow();
                
                // Format timestamp
                const timestamp = new Date(audit.timestamp);
                const formattedTime = timestamp.toLocaleString('en-IN', {
                    year: 'numeric',
                    month: 'short',
                    day: 'numeric',
                    hour: '2-digit',
                    minute: '2-digit'
                });
                
                // Format action badge
                let actionBadge = audit.action;
                let actionClass = 'status-active';
                if (audit.action === 'CREATE') actionClass = 'status-active';
                else if (audit.action === 'UPDATE') actionClass = 'status-warning';
                else if (audit.action === 'DELETE') actionClass = 'status-cancelled';
                else if (audit.action === 'LOGIN' || audit.action === 'LOGOUT') actionClass = 'status-active';
                
                // Format status badge
                let statusBadge = audit.status;
                let statusClass = 'status-active';
                if (audit.status === 'FAILED') statusClass = 'status-cancelled';
                else if (audit.status === 'PARTIAL') statusClass = 'status-warning';
                
                // Truncate message
                const message = audit.message || 'N/A';
                const truncatedMessage = message.length > 50 ? message.substring(0, 50) + '...' : message;
                
                row.innerHTML = `
                    <td>${formattedTime}</td>
                    <td>${audit.user_email || 'System'}</td>
                    <td><span class="status-badge ${actionClass}">${actionBadge}</span></td>
                    <td>${audit.resource_type || 'N/A'}</td>
                    <td>${audit.resource_id || 'N/A'}</td>
                    <td><span class="status-badge ${statusClass}">${statusBadge}</span></td>
                    <td>${audit.ip_address || 'N/A'}</td>
                    <td title="${message}">${truncatedMessage}</td>
                    <td>
                        <button class="btn btn-secondary" onclick="showAuditDetails(${audit.id})" style="padding: 4px 8px; font-size: 11px;">View</button>
                    </td>
                `;
            });
        }
        
        // Update pagination
        document.getElementById('auditShowing').textContent = Math.min(auditTrailOffset + auditTrails.length, auditTrailTotal);
        document.getElementById('auditTotal').textContent = auditTrailTotal;
        
        // Update pagination buttons
        document.getElementById('prevAuditBtn').disabled = auditTrailOffset === 0;
        document.getElementById('nextAuditBtn').disabled = auditTrailOffset + auditTrails.length >= auditTrailTotal;
        
    } catch (error) {
        if (typeof showAlert === 'function') {
            showAlert('Error loading audit trail: ' + error.message, 'error');
        }
        console.error('Error in loadAuditTrail:', error);
    }
}

function updateAuditStatistics(auditTrails) {
    let creates = 0, updates = 0, deletes = 0;
    
    auditTrails.forEach(audit => {
        if (audit.action === 'CREATE') creates++;
        else if (audit.action === 'UPDATE') updates++;
        else if (audit.action === 'DELETE') deletes++;
    });
    
    document.getElementById('auditCreates').textContent = creates;
    document.getElementById('auditUpdates').textContent = updates;
    document.getElementById('auditDeletes').textContent = deletes;
}

function loadAuditTrailPage(direction) {
    if (direction === 'prev') {
        auditTrailOffset = Math.max(0, auditTrailOffset - auditTrailLimit);
    } else if (direction === 'next') {
        auditTrailOffset += auditTrailLimit;
    }
    loadAuditTrail();
}

function resetAuditFilters() {
    document.getElementById('auditAction').value = '';
    document.getElementById('auditResourceType').value = '';
    document.getElementById('auditStatus').value = '';
    document.getElementById('auditStartDate').value = '';
    document.getElementById('auditEndDate').value = '';
    document.getElementById('auditSearch').value = '';
    auditTrailOffset = 0;
    loadAuditTrail();
}

async function showAuditDetails(auditId) {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        
        // First, try to find the audit in the currently loaded table data
        // This avoids unnecessary API calls
        const tableRows = document.querySelectorAll('#auditTableBody tr');
        let audit = null;
        
        // Try to get audit from already loaded data by checking the row
        for (const row of tableRows) {
            const viewBtn = row.querySelector('button[onclick*="showAuditDetails"]');
            if (viewBtn) {
                const onclickAttr = viewBtn.getAttribute('onclick');
                const match = onclickAttr.match(/showAuditDetails\((\d+)\)/);
                if (match && parseInt(match[1]) === auditId) {
                    // We found the row, but we need the full audit data
                    // So we'll fetch it from API
                    break;
                }
            }
        }
        
        // Fetch audit records - use current filters if available, but increase limit to find the record
        const params = new URLSearchParams();
        params.append('limit', '1000');
        params.append('offset', '0');
        
        // Don't use date filters for details view to avoid 422 errors
        // Just use action/resource filters if they exist
        const action = document.getElementById('auditAction')?.value;
        const resourceType = document.getElementById('auditResourceType')?.value;
        const status = document.getElementById('auditStatus')?.value;
        
        if (action) params.append('action', action);
        if (resourceType) params.append('resource_type', resourceType);
        if (status) params.append('status', status);
        
        const response = await fetch(`${window.API_BASE || '/api'}/audit/?${params.toString()}`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (!response.ok) {
            let errorMessage = `Failed to load audit details: ${response.status}`;
            try {
                const errorData = await response.json();
                errorMessage = errorData.detail || errorMessage;
            } catch (e) {
                // Ignore JSON parse errors
            }
            throw new Error(errorMessage);
        }
        
        const audits = await response.json();
        audit = audits.find(a => a.id === auditId);
        
        if (!audit) {
            // If not found in filtered results, try without any filters
            const allResponse = await fetch(`${window.API_BASE || '/api'}/audit/?limit=1000&offset=0`, {
                headers: headers,
                credentials: 'include'  // Include cookies for authentication
            });
            if (allResponse.ok) {
                const allAudits = await allResponse.json();
                audit = allAudits.find(a => a.id === auditId);
            }
            
            if (!audit) {
                if (typeof showAlert === 'function') {
                    showAlert('Audit record not found. It may have been filtered out or deleted.', 'error');
                }
                return;
            }
        }
        
        displayAuditDetailsModal(audit);
    } catch (error) {
        if (typeof showAlert === 'function') {
            showAlert('Error loading audit details: ' + error.message, 'error');
        }
        console.error('Error in showAuditDetails:', error);
    }
}

function displayAuditDetailsModal(audit) {
    // Create modal content
    let detailsHtml = `
        <div style="margin-bottom: 15px;">
            <strong>Timestamp:</strong> ${new Date(audit.timestamp).toLocaleString()}<br>
            <strong>User:</strong> ${audit.user_email || 'System'}<br>
            <strong>Action:</strong> ${audit.action}<br>
            <strong>Resource:</strong> ${audit.resource_type} #${audit.resource_id || 'N/A'}<br>
            <strong>Status:</strong> ${audit.status}<br>
            <strong>IP Address:</strong> ${audit.ip_address || 'N/A'}<br>
            <strong>User Agent:</strong> ${audit.user_agent || 'N/A'}<br>
            <strong>Message:</strong> ${audit.message || 'N/A'}
        </div>
    `;
    
    if (audit.old_values || audit.new_values) {
        detailsHtml += '<div style="margin-top: 15px;"><strong>Changes:</strong></div>';
        
        if (audit.old_values) {
            detailsHtml += '<div style="margin-top: 10px;"><strong>Old Values:</strong></div>';
            detailsHtml += `<pre style="background: #f8f9fa; padding: 10px; border-radius: 4px; font-size: 12px; overflow-x: auto;">${JSON.stringify(audit.old_values, null, 2)}</pre>`;
        }
        
        if (audit.new_values) {
            detailsHtml += '<div style="margin-top: 10px;"><strong>New Values:</strong></div>';
            detailsHtml += `<pre style="background: #f8f9fa; padding: 10px; border-radius: 4px; font-size: 12px; overflow-x: auto;">${JSON.stringify(audit.new_values, null, 2)}</pre>`;
        }
    }
    
    if (audit.details) {
        detailsHtml += '<div style="margin-top: 15px;"><strong>Additional Details:</strong></div>';
        detailsHtml += `<pre style="background: #f8f9fa; padding: 10px; border-radius: 4px; font-size: 12px; overflow-x: auto;">${JSON.stringify(audit.details, null, 2)}</pre>`;
    }
    
    // Remove existing modal if any
    const existingModal = document.getElementById('auditDetailsModal');
    if (existingModal) {
        existingModal.remove();
    }
    
    // Create a custom modal for details
    const modal = document.createElement('div');
    modal.className = 'modal';
    modal.id = 'auditDetailsModal';
    modal.style.display = 'block';
    modal.innerHTML = `
        <div class="modal-content" style="max-width: 800px;">
            <div class="modal-header">
                <h3>Audit Trail Details</h3>
                <span class="close" onclick="document.getElementById('auditDetailsModal').remove()">&times;</span>
            </div>
            <div style="padding: 20px; max-height: 70vh; overflow-y: auto;">
                ${detailsHtml}
            </div>
            <div class="form-actions">
                <button class="btn btn-secondary" onclick="document.getElementById('auditDetailsModal').remove()">Close</button>
            </div>
        </div>
    `;
    document.body.appendChild(modal);
}

async function exportAuditTrail() {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        
        // Build query parameters (same as filter)
        const params = new URLSearchParams();
        params.append('limit', '10000'); // Export all matching records
        params.append('offset', '0');
        
        const action = document.getElementById('auditAction')?.value;
        const resourceType = document.getElementById('auditResourceType')?.value;
        const status = document.getElementById('auditStatus')?.value;
        const startDate = document.getElementById('auditStartDate')?.value;
        const endDate = document.getElementById('auditEndDate')?.value;
        const search = document.getElementById('auditSearch')?.value;
        
        if (action) params.append('action', action);
        if (resourceType) params.append('resource_type', resourceType);
        if (status) params.append('status', status);
        if (startDate) params.append('start_date', startDate + 'T00:00:00');
        if (endDate) params.append('end_date', endDate + 'T23:59:59');
        if (search) params.append('search', search);
        
        const response = await fetch(`${window.API_BASE || '/api'}/audit/?${params.toString()}`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (!response.ok) {
            throw new Error('Failed to export audit trail');
        }
        
        const auditTrails = await response.json();
        
        // Convert to CSV
        const csvHeaders = ['Timestamp', 'User', 'Action', 'Resource Type', 'Resource ID', 'Status', 'IP Address', 'Message'];
        const csvRows = [csvHeaders.join(',')];
        
        auditTrails.forEach(audit => {
            const row = [
                new Date(audit.timestamp).toISOString(),
                audit.user_email || 'System',
                audit.action,
                audit.resource_type || '',
                audit.resource_id || '',
                audit.status,
                audit.ip_address || '',
                `"${(audit.message || '').replace(/"/g, '""')}"`
            ];
            csvRows.push(row.join(','));
        });
        
        const csvContent = csvRows.join('\n');
        const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
        const link = document.createElement('a');
        const url = URL.createObjectURL(blob);
        link.setAttribute('href', url);
        link.setAttribute('download', `audit_trail_${new Date().toISOString().split('T')[0]}.csv`);
        link.style.visibility = 'hidden';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        
        if (typeof showAlert === 'function') {
            showAlert(`Exported ${auditTrails.length} audit trail records`, 'success');
        }
    } catch (error) {
        if (typeof showAlert === 'function') {
            showAlert('Error exporting audit trail: ' + error.message, 'error');
        }
        console.error('Error in exportAuditTrail:', error);
    }
}

// Make functions globally accessible
window.loadLogs = loadLogs;
window.loadLogsPage = loadLogsPage;
window.resetLogFilters = resetLogFilters;
window.loadUsers = loadUsers;
window.loadCustomersForUser = loadCustomersForUser;
window.createUser = createUser;
window.editUser = editUser;
window.updateUser = updateUser;
window.deleteUser = deleteUser;
window.loadPermissions = loadPermissions;
window.saveSelectedRolePermissions = saveSelectedRolePermissions;
window.createNewRole = createNewRole;
window.openTab = openTab;
window.loadAuditTrail = loadAuditTrail;
window.loadAuditTrailPage = loadAuditTrailPage;
window.resetAuditFilters = resetAuditFilters;
window.showAuditDetails = showAuditDetails;
window.exportAuditTrail = exportAuditTrail;

// ==================== Background Jobs Management ====================

async function loadJobs() {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        const response = await fetch(`${window.API_BASE || '/api'}/admin/jobs`, { 
            headers,
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const jobs = await response.json();
        displayJobs(jobs);
        updateJobStatistics(jobs);
    } catch (error) {
        console.error('Error loading jobs:', error);
        showJobsAlert('Error loading jobs: ' + error.message, 'error');
        const tbody = document.getElementById('jobsTableBody');
        if (tbody) {
            tbody.innerHTML = '<tr><td colspan="6" class="loading">Error loading jobs</td></tr>';
        }
    }
}

function displayJobs(jobs) {
    const tbody = document.getElementById('jobsTableBody');
    if (!tbody) return;
    
    if (jobs.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" style="text-align: center; padding: 20px; color: #6c757d;">No jobs found</td></tr>';
        return;
    }
    
    tbody.innerHTML = '';
    
    // Sort by created_at (newest first)
    jobs.sort((a, b) => {
        const dateA = new Date(a.created_at || 0);
        const dateB = new Date(b.created_at || 0);
        return dateB - dateA;
    });
    
    jobs.forEach(job => {
        const row = document.createElement('tr');
        
        // Format function name (short)
        const funcName = job.func_name || 'unknown';
        const shortFuncName = funcName.split('.').pop() || funcName;
        
        // Format status with color
        let statusBadge = '';
        const status = job.status || 'unknown';
        if (status === 'queued') {
            statusBadge = '<span style="background: #4facfe; color: white; padding: 4px 8px; border-radius: 4px; font-size: 11px;">Queued</span>';
        } else if (status === 'started') {
            statusBadge = '<span style="background: #ffc107; color: #000; padding: 4px 8px; border-radius: 4px; font-size: 11px;">Processing</span>';
        } else if (status === 'finished') {
            statusBadge = '<span style="background: #28a745; color: white; padding: 4px 8px; border-radius: 4px; font-size: 11px;">Completed</span>';
        } else if (status === 'failed') {
            statusBadge = '<span style="background: #dc3545; color: white; padding: 4px 8px; border-radius: 4px; font-size: 11px;">Failed</span>';
        } else {
            statusBadge = `<span style="background: #6c757d; color: white; padding: 4px 8px; border-radius: 4px; font-size: 11px;">${status}</span>`;
        }
        
        // Format created date
        const createdDate = job.created_at ? new Date(job.created_at).toLocaleString() : '-';
        
        // Format result (truncate if long)
        let resultText = job.result || '-';
        if (resultText && resultText.length > 50) {
            resultText = resultText.substring(0, 50) + '...';
        }
        
        // Format error (truncate if long)
        let errorText = job.error || '-';
        if (errorText && errorText.length > 50) {
            errorText = errorText.substring(0, 50) + '...';
        }
        
        row.innerHTML = `
            <td style="padding: 8px; font-size: 11px; font-family: monospace;">${job.id.substring(0, 12)}...</td>
            <td style="padding: 8px; font-size: 11px;">${shortFuncName}</td>
            <td style="padding: 8px;">${statusBadge}</td>
            <td style="padding: 8px; font-size: 11px; color: #6c757d;">${createdDate}</td>
            <td style="padding: 8px; font-size: 11px; color: #28a745;">${resultText}</td>
            <td style="padding: 8px; font-size: 11px; color: #dc3545;">${errorText}</td>
        `;
        tbody.appendChild(row);
    });
}

function updateJobStatistics(jobs) {
    const total = jobs.length;
    const queued = jobs.filter(j => j.status === 'queued').length;
    const completed = jobs.filter(j => j.status === 'finished').length;
    const failed = jobs.filter(j => j.status === 'failed').length;
    
    const totalEl = document.getElementById('totalJobs');
    const queuedEl = document.getElementById('queuedJobs');
    const completedEl = document.getElementById('completedJobs');
    const failedEl = document.getElementById('failedJobs');
    
    if (totalEl) totalEl.textContent = total;
    if (queuedEl) queuedEl.textContent = queued;
    if (completedEl) completedEl.textContent = completed;
    if (failedEl) failedEl.textContent = failed;
}

async function clearCompletedJobs() {
    if (!confirm('Are you sure you want to clear all completed jobs?')) {
        return;
    }
    
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        // Note: This endpoint doesn't exist yet, we'll need to implement it
        // For now, just reload jobs
        showJobsAlert('Feature coming soon: Clear completed jobs', 'info');
        loadJobs();
    } catch (error) {
        console.error('Error clearing completed jobs:', error);
        showJobsAlert('Error clearing completed jobs: ' + error.message, 'error');
    }
}

async function clearAllJobs() {
    if (!confirm('Are you sure you want to clear ALL jobs? This action cannot be undone.')) {
        return;
    }
    
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        const response = await fetch(`${window.API_BASE || '/api'}/admin/jobs`, {
            method: 'DELETE',
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            showJobsAlert('All jobs cleared successfully', 'success');
            loadJobs();
        } else {
            const error = await response.json();
            showJobsAlert(error.detail || 'Error clearing jobs', 'error');
        }
    } catch (error) {
        console.error('Error clearing all jobs:', error);
        showJobsAlert('Error clearing jobs: ' + error.message, 'error');
    }
}

function showJobsAlert(message, type = 'success') {
    const alertDiv = document.getElementById('jobsAlert');
    if (alertDiv) {
        alertDiv.className = `alert alert-${type}`;
        alertDiv.textContent = message;
        alertDiv.style.display = 'block';
        setTimeout(() => {
            alertDiv.style.display = 'none';
        }, 5000);
    }
}

// Make functions globally accessible
window.loadJobs = loadJobs;
window.clearCompletedJobs = clearCompletedJobs;
window.clearAllJobs = clearAllJobs;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    // Check admin access first
    if (!checkAdminAccess()) {
        return; // Will redirect, so don't continue
    }
    
    // Load email providers (no API call, just static data)
    loadEmailProviders();
    
    // Initialize email form
    const emailForm = document.getElementById('emailSettingsForm');
    if (emailForm) {
        emailForm.onsubmit = saveEmailSettings;
    }
    
    // Load email settings only if email tab is active
    const emailTab = document.getElementById('emailTab');
    if (emailTab && emailTab.classList.contains('active')) {
        loadEmailSettings();
    }
    
    // Initialize user form
    const userForm = document.getElementById('userForm');
    if (userForm) {
        userForm.onsubmit = createUser;
    }
    
    // Load reports if reports tab is active
    const reportsTab = document.getElementById('reportsTab');
    if (reportsTab && reportsTab.classList.contains('active')) {
        loadReports();
    }
});

// ==================== Reports Management ====================

let reportsData = [];

async function loadReports() {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        const response = await fetch(`${window.API_BASE || '/api'}/reports-management/`, {
            headers: headers
        });
        
        if (!response.ok) {
            throw new Error('Failed to load reports');
        }
        
        reportsData = await response.json();
        displayReports();
    } catch (error) {
        console.error('Error loading reports:', error);
        showAlertInReports('Error loading reports: ' + error.message, 'error');
    }
}

function displayReports() {
    const container = document.getElementById('reportsContainer');
    if (!container) return;
    
    if (reportsData.length === 0) {
        container.innerHTML = '<div class="loading">No reports found. Click "Initialize Default Reports" to add reports.</div>';
        return;
    }
    
    container.innerHTML = '';
    
    reportsData.forEach(report => {
        const reportCard = document.createElement('div');
        reportCard.className = 'report-card';
        reportCard.style.cssText = 'background: white; border: 1px solid #dee2e6; border-radius: 8px; padding: 15px;';
        
        // Get assignments for this report
        const assignments = report.assignments || [];
        const adminAssigned = assignments.find(a => a.role === 'admin')?.is_assigned || false;
        const staffAssigned = assignments.find(a => a.role === 'staff')?.is_assigned || false;
        const customerAssigned = assignments.find(a => a.role === 'customer')?.is_assigned || false;
        
        reportCard.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 12px;">
                <div style="flex: 1;">
                    <h4 style="margin: 0 0 5px 0; color: #333; font-size: 15px;">
                        ${report.icon || '📊'} ${report.display_name}
                    </h4>
                    <p style="margin: 0; color: #6c757d; font-size: 12px;">${report.description || 'No description'}</p>
                    <small style="color: #999; font-size: 11px;">${report.url}</small>
                </div>
                <div>
                    <label style="display: flex; align-items: center; gap: 5px; font-size: 12px; color: #6c757d;">
                        <input type="checkbox" ${report.is_active ? 'checked' : ''} 
                               onchange="toggleReportActive(${report.id}, this.checked)"
                               style="cursor: pointer;">
                        Active
                    </label>
                </div>
            </div>
            
            <div style="margin-top: 15px; padding-top: 15px; border-top: 1px solid #e9ecef;">
                <div style="font-size: 12px; font-weight: 600; margin-bottom: 10px; color: #495057;">Assign to Roles:</div>
                <div style="display: flex; flex-direction: column; gap: 8px;">
                    <label style="display: flex; align-items: center; gap: 8px; cursor: pointer; font-size: 13px;">
                        <input type="checkbox" ${adminAssigned ? 'checked' : ''} 
                               onchange="updateReportAssignment(${report.id}, 'admin', this.checked)"
                               style="cursor: pointer;">
                        <span style="color: #dc3545; font-weight: 500;">Admin</span>
                    </label>
                    <label style="display: flex; align-items: center; gap: 8px; cursor: pointer; font-size: 13px;">
                        <input type="checkbox" ${staffAssigned ? 'checked' : ''} 
                               onchange="updateReportAssignment(${report.id}, 'staff', this.checked)"
                               style="cursor: pointer;">
                        <span style="color: #ffc107; font-weight: 500;">Staff</span>
                    </label>
                    <label style="display: flex; align-items: center; gap: 8px; cursor: pointer; font-size: 13px;">
                        <input type="checkbox" ${customerAssigned ? 'checked' : ''} 
                               onchange="updateReportAssignment(${report.id}, 'customer', this.checked)"
                               style="cursor: pointer;">
                        <span style="color: #28a745; font-weight: 500;">Customer</span>
                    </label>
                </div>
            </div>
        `;
        
        container.appendChild(reportCard);
    });
}

async function updateReportAssignment(reportId, role, isAssigned) {
    try {
        // Get current assignments for this report
        const report = reportsData.find(r => r.id === reportId);
        if (!report) return;
        
        const currentAssignments = report.assignments || [];
        const currentRoles = currentAssignments
            .filter(a => a.is_assigned)
            .map(a => a.role);
        
        // Update the role in the list
        let updatedRoles = [...currentRoles];
        if (isAssigned) {
            if (!updatedRoles.includes(role)) {
                updatedRoles.push(role);
            }
        } else {
            updatedRoles = updatedRoles.filter(r => r !== role);
        }
        
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        const response = await fetch(`${window.API_BASE || '/api'}/reports-management/assign`, {
            method: 'POST',
            headers: headers,
            credentials: 'include',  // Include cookies for authentication
            body: JSON.stringify({
                assignments: [{
                    report_id: reportId,
                    roles: updatedRoles
                }]
            })
        });
        
        if (!response.ok) {
            throw new Error('Failed to update assignment');
        }
        
        // Reload reports to reflect changes
        await loadReports();
        showAlertInReports('Report assignment updated successfully!', 'success');
    } catch (error) {
        console.error('Error updating assignment:', error);
        showAlertInReports('Error updating assignment: ' + error.message, 'error');
    }
}

async function toggleReportActive(reportId, isActive) {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        const response = await fetch(`${window.API_BASE || '/api'}/reports-management/${reportId}`, {
            method: 'PUT',
            headers: headers,
            credentials: 'include',  // Include cookies for authentication
            body: JSON.stringify({
                is_active: isActive
            })
        });
        
        if (!response.ok) {
            throw new Error('Failed to update report');
        }
        
        showAlertInReports('Report updated successfully!', 'success');
    } catch (error) {
        console.error('Error updating report:', error);
        showAlertInReports('Error updating report: ' + error.message, 'error');
    }
}

async function initializeReports() {
    if (!confirm('This will initialize default reports. Continue?')) {
        return;
    }
    
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' };
        const response = await fetch(`${window.API_BASE || '/api'}/reports-management/initialize`, {
            method: 'POST',
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (!response.ok) {
            throw new Error('Failed to initialize reports');
        }
        
        showAlertInReports('Default reports initialized successfully!', 'success');
        await loadReports();
    } catch (error) {
        console.error('Error initializing reports:', error);
        showAlertInReports('Error initializing reports: ' + error.message, 'error');
    }
}

function showAlertInReports(message, type) {
    const alertDiv = document.getElementById('alertReports');
    if (alertDiv) {
        alertDiv.className = `alert alert-${type}`;
        alertDiv.textContent = message;
        alertDiv.style.display = 'block';
        setTimeout(() => {
            alertDiv.style.display = 'none';
        }, 5000);
    }
}

// Make functions globally accessible
window.loadReports = loadReports;
window.updateReportAssignment = updateReportAssignment;
window.toggleReportActive = toggleReportActive;
window.initializeReports = initializeReports;

