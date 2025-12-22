// API Base URL - Make globally accessible
if (typeof window.API_BASE === 'undefined') {
    window.API_BASE = '/api';
}
// Use window.API_BASE to avoid redeclaration issues
const API_BASE = window.API_BASE;

// Utility Functions - Make globally accessible
window.showAlert = function(message, type = 'success') {
    const alertDiv = document.getElementById('alert');
    if (alertDiv) {
        alertDiv.className = `alert alert-${type}`;
        alertDiv.textContent = message;
        alertDiv.style.display = 'block';
        setTimeout(() => {
            alertDiv.style.display = 'none';
        }, 5000);
    }
};

// Sweet Alert Function
window.showSweetAlert = function(type, title, message, callback) {
    // Remove existing sweet alert if any
    const existingAlert = document.getElementById('sweetAlert');
    if (existingAlert) {
        existingAlert.remove();
    }
    
    // Create sweet alert overlay
    const overlay = document.createElement('div');
    overlay.id = 'sweetAlert';
    overlay.className = 'sweet-alert-overlay';
    
    // Create sweet alert box
    const alertBox = document.createElement('div');
    alertBox.className = 'sweet-alert-box';
    
    // Icon based on type
    let icon = '✓';
    let iconClass = 'success';
    if (type === 'error') {
        icon = '✕';
        iconClass = 'error';
    } else if (type === 'warning') {
        icon = '⚠';
        iconClass = 'warning';
    } else if (type === 'info') {
        icon = 'ℹ';
        iconClass = 'info';
    }
    
    alertBox.innerHTML = `
        <div class="sweet-alert-icon ${iconClass}">
            <span>${icon}</span>
        </div>
        <h3 class="sweet-alert-title">${title}</h3>
        <p class="sweet-alert-message">${message}</p>
        <button class="btn btn-primary sweet-alert-button" onclick="closeSweetAlert()">OK</button>
    `;
    
    overlay.appendChild(alertBox);
    document.body.appendChild(overlay);
    
    // Animate in
    setTimeout(() => {
        overlay.classList.add('show');
        alertBox.classList.add('show');
    }, 10);
    
    // Auto close and callback after 2 seconds
    if (callback) {
        setTimeout(() => {
            closeSweetAlert();
            callback();
        }, 2000);
    }
};

// Close sweet alert
window.closeSweetAlert = function() {
    const alert = document.getElementById('sweetAlert');
    if (alert) {
        alert.classList.remove('show');
        setTimeout(() => {
            alert.remove();
        }, 300);
    }
};

// Get auth token
window.getToken = function() {
    return localStorage.getItem('access_token');
};

// Check if user is logged in
window.isLoggedIn = function() {
    return !!window.getToken();
};

// Get auth headers for API calls
window.getAuthHeaders = function() {
    const token = window.getToken();
    if (!token) {
        // If no token in localStorage, cookies will be used via credentials: 'include'
        // This is normal when using cookie-based authentication
        return { 'Content-Type': 'application/json' };
    }
    return {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
    };
};

// Make utility functions globally accessible
window.formatDate = function(dateString) {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-IN', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
};

window.formatCurrency = function(amount) {
    return `₹${parseFloat(amount).toFixed(2)}`;
};

// Modal Functions
function openModal(modalId) {
    document.getElementById(modalId).style.display = 'block';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
    const form = document.querySelector(`#${modalId} form`);
    if (form) {
        form.reset();
        // Re-enable any disabled fields
        const disabledFields = form.querySelectorAll('[disabled]');
        disabledFields.forEach(field => field.disabled = false);
    }
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    });
}

// Role-based button visibility helper
function canEditDelete() {
    const role = window.userRole;
    return role === 'admin' || role === 'staff';
}

// Customer Management
async function loadCustomers() {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : {
            'Authorization': `Bearer ${window.getToken ? window.getToken() : localStorage.getItem('access_token')}`
        };
        const response = await fetch(`${API_BASE}/customers/`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (!response.ok) {
            if (response.status === 403) {
                showAlert('You do not have permission to view customers', 'error');
                return;
            }
            throw new Error(`HTTP ${response.status}`);
        }
        
        const customers = await response.json();
        const tbody = document.getElementById('customersTableBody');
        tbody.innerHTML = '';
        
        const canEdit = canEditDelete();
        
        customers.forEach(customer => {
            const row = tbody.insertRow();
            row.innerHTML = `
                <td>${customer.id}</td>
                <td>${customer.name}</td>
                <td>${customer.email}</td>
                <td>${customer.phone || 'N/A'}</td>
                <td>${customer.is_active ? 'Active' : 'Inactive'}</td>
                <td>
                    ${canEdit ? `<button class="btn btn-secondary" onclick="editCustomer(${customer.id})">Edit</button>` : ''}
                    ${canEdit ? `<button class="btn btn-danger" onclick="deleteCustomer(${customer.id})">Delete</button>` : ''}
                </td>
            `;
        });
    } catch (error) {
        showAlert('Error loading customers: ' + error.message, 'error');
    }
}

async function createCustomer(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const customer = {
        name: formData.get('name'),
        email: formData.get('email'),
        phone: formData.get('phone') || null,
        address: formData.get('address') || null,
        is_active: formData.get('is_active') === 'on'
    };
    
    try {
        const headers = window.getAuthHeaders();
        const response = await fetch(`${API_BASE}/customers/`, {
            method: 'POST',
            headers: headers,
            body: JSON.stringify(customer),
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            showAlert('Customer created successfully!');
            closeModal('customerModal');
            loadCustomers();
        } else {
            if (response.status === 401) {
                showAlert('Unauthorized. Please login again.', 'error');
                return;
            }
            const error = await response.json();
            showAlert(error.detail || 'Error creating customer', 'error');
        }
    } catch (error) {
        showAlert('Error creating customer: ' + error.message, 'error');
    }
}

async function editCustomer(id) {
    try {
        const headers = window.getAuthHeaders();
        const response = await fetch(`${API_BASE}/customers/${id}`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (!response.ok) {
            if (response.status === 401) {
                window.showAlert('Unauthorized. Please login again.', 'error');
                return;
            }
            throw new Error(`HTTP ${response.status}`);
        }
        
        const customer = await response.json();
        
        document.getElementById('customerId').value = customer.id;
        document.getElementById('customerName').value = customer.name;
        document.getElementById('customerEmail').value = customer.email;
        document.getElementById('customerPhone').value = customer.phone || '';
        document.getElementById('customerAddress').value = customer.address || '';
        document.getElementById('customerIsActive').checked = customer.is_active;
        
        document.getElementById('customerForm').onsubmit = updateCustomer;
        openModal('customerModal');
    } catch (error) {
        window.showAlert('Error loading customer: ' + error.message, 'error');
    }
}

async function updateCustomer(event) {
    event.preventDefault();
    const id = document.getElementById('customerId').value;
    const formData = new FormData(event.target);
    const customer = {
        name: formData.get('name'),
        email: formData.get('email'),
        phone: formData.get('phone') || null,
        address: formData.get('address') || null,
        is_active: formData.get('is_active') === 'on'
    };
    
    try {
        const headers = window.getAuthHeaders();
        const response = await fetch(`${API_BASE}/customers/${id}`, {
            method: 'PUT',
            headers: headers,
            body: JSON.stringify(customer),
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            showAlert('Customer updated successfully!');
            closeModal('customerModal');
            loadCustomers();
        } else {
            const error = await response.json();
            showAlert(error.detail || 'Error updating customer', 'error');
        }
    } catch (error) {
        showAlert('Error updating customer: ' + error.message, 'error');
    }
}

async function deleteCustomer(id) {
    if (!confirm('Are you sure you want to delete this customer?')) return;
    
    try {
        const headers = window.getAuthHeaders();
        const response = await fetch(`${API_BASE}/customers/${id}`, {
            method: 'DELETE',
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            showAlert('Customer deleted successfully!');
            loadCustomers();
        } else {
            showAlert('Error deleting customer', 'error');
        }
    } catch (error) {
        showAlert('Error deleting customer: ' + error.message, 'error');
    }
}

// Product Management
async function loadProducts() {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : {
            'Authorization': `Bearer ${window.getToken ? window.getToken() : localStorage.getItem('access_token')}`
        };
        const response = await fetch(`${API_BASE}/products/`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        const products = await response.json();
        const tbody = document.getElementById('productsTableBody');
        tbody.innerHTML = '';
        
        products.forEach(product => {
            const row = tbody.insertRow();
            row.innerHTML = `
                <td>${product.id}</td>
                <td>${product.name}</td>
                <td>${product.description || 'N/A'}</td>
                <td>${formatCurrency(product.price)}</td>
                <td>${product.billing_cycle}</td>
                <td>${product.is_active ? 'Active' : 'Inactive'}</td>
                <td>
                    <button class="btn btn-secondary" onclick="editProduct(${product.id})">Edit</button>
                    <button class="btn btn-danger" onclick="deleteProduct(${product.id})">Delete</button>
                </td>
            `;
        });
    } catch (error) {
        showAlert('Error loading products: ' + error.message, 'error');
    }
}

async function createProduct(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const product = {
        name: formData.get('name'),
        description: formData.get('description') || null,
        price: parseFloat(formData.get('price')),
        billing_cycle: formData.get('billing_cycle'),
        is_active: formData.get('is_active') === 'on'
    };
    
    try {
        const headers = window.getAuthHeaders();
        const response = await fetch(`${API_BASE}/products/`, {
            method: 'POST',
            headers: headers,
            body: JSON.stringify(product),
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            showAlert('Product created successfully!');
            closeModal('productModal');
            loadProducts();
        } else {
            const error = await response.json();
            showAlert(error.detail || 'Error creating product', 'error');
        }
    } catch (error) {
        showAlert('Error creating product: ' + error.message, 'error');
    }
}

async function editProduct(id) {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : {
            'Authorization': `Bearer ${window.getToken ? window.getToken() : localStorage.getItem('access_token')}`
        };
        const response = await fetch(`${API_BASE}/products/${id}`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        const product = await response.json();
        
        document.getElementById('productId').value = product.id;
        document.getElementById('productName').value = product.name;
        document.getElementById('productDescription').value = product.description || '';
        document.getElementById('productPrice').value = product.price;
        document.getElementById('productBillingCycle').value = product.billing_cycle;
        document.getElementById('productIsActive').checked = product.is_active;
        
        document.getElementById('productForm').onsubmit = updateProduct;
        openModal('productModal');
    } catch (error) {
        showAlert('Error loading product: ' + error.message, 'error');
    }
}

async function updateProduct(event) {
    event.preventDefault();
    const id = document.getElementById('productId').value;
    const formData = new FormData(event.target);
    const product = {
        name: formData.get('name'),
        description: formData.get('description') || null,
        price: parseFloat(formData.get('price')),
        billing_cycle: formData.get('billing_cycle'),
        is_active: formData.get('is_active') === 'on'
    };
    
    try {
        const headers = window.getAuthHeaders();
        const response = await fetch(`${API_BASE}/products/${id}`, {
            method: 'PUT',
            headers: headers,
            body: JSON.stringify(product),
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            showAlert('Product updated successfully!');
            closeModal('productModal');
            loadProducts();
        } else {
            const error = await response.json();
            showAlert(error.detail || 'Error updating product', 'error');
        }
    } catch (error) {
        showAlert('Error updating product: ' + error.message, 'error');
    }
}

async function deleteProduct(id) {
    if (!confirm('Are you sure you want to delete this product?')) return;
    
    try {
        const headers = window.getAuthHeaders();
        const response = await fetch(`${API_BASE}/products/${id}`, {
            method: 'DELETE',
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            showAlert('Product deleted successfully!');
            loadProducts();
        } else {
            const error = await response.json().catch(() => ({}));
            showAlert(error.detail || 'Error deleting product', 'error');
        }
    } catch (error) {
        showAlert('Error deleting product: ' + error.message, 'error');
    }
}

// Subscription Management
async function loadSubscriptions() {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : {
            'Authorization': `Bearer ${window.getToken ? window.getToken() : localStorage.getItem('access_token')}`
        };
        const response = await fetch(`${API_BASE}/subscriptions/`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (!response.ok) {
            if (response.status === 401) {
                showAlert('Please login to view subscriptions', 'error');
                return;
            }
            throw new Error(`HTTP ${response.status}`);
        }
        
        const subscriptions = await response.json();
        const tbody = document.getElementById('subscriptionsTableBody');
        tbody.innerHTML = '';
        
        const canEdit = canEditDelete();
        const role = window.userRole;
        
        if (subscriptions.length === 0) {
            tbody.innerHTML = '<tr><td colspan="9" class="loading">No subscriptions found</td></tr>';
            return;
        }
        
        for (const sub of subscriptions) {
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
                <td>
                    ${canEdit ? `<button class="btn btn-secondary" onclick="editSubscription(${sub.id})">Edit</button>` : ''}
                    ${canEdit ? `<button class="btn btn-danger" onclick="deleteSubscription(${sub.id})">Delete</button>` : ''}
                </td>
            `;
        }
    } catch (error) {
        showAlert('Error loading subscriptions: ' + error.message, 'error');
    }
}

async function loadCustomersForSubscription() {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : {
            'Authorization': `Bearer ${window.getToken ? window.getToken() : localStorage.getItem('access_token')}`
        };
        const response = await fetch(`${API_BASE}/customers/`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        if (!response.ok) {
            if (response.status === 401) {
                console.error('Unauthorized - please login');
                return;
            }
            throw new Error(`HTTP ${response.status}`);
        }
        const customers = await response.json();
        const select = document.getElementById('subscriptionCustomerId');
        select.innerHTML = '<option value="">Select Customer</option>';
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

async function loadProductsForSubscription() {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : {
            'Authorization': `Bearer ${window.getToken ? window.getToken() : localStorage.getItem('access_token')}`
        };
        const response = await fetch(`${API_BASE}/products/`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        if (!response.ok) {
            if (response.status === 401) {
                console.error('Unauthorized - please login');
                return;
            }
            throw new Error(`HTTP ${response.status}`);
        }
        const products = await response.json();
        const select = document.getElementById('subscriptionProductId');
        select.innerHTML = '<option value="">Select Product</option>';
        products.forEach(product => {
            const option = document.createElement('option');
            option.value = product.id;
            option.textContent = `${product.name} - ${formatCurrency(product.price)}`;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading products:', error);
    }
}

async function createSubscription(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const startDate = formData.get('start_date');
    const subscription = {
        customer_id: parseInt(formData.get('customer_id')),
        product_id: parseInt(formData.get('product_id')),
        status: formData.get('status') || 'active',
        start_date: startDate ? new Date(startDate).toISOString() : null
    };
    
    try {
        const token = window.getToken ? window.getToken() : localStorage.getItem('access_token');
        const response = await fetch(`${API_BASE}/subscriptions/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(subscription),
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            showAlert('Subscription created successfully!');
            closeModal('subscriptionModal');
            loadSubscriptions();
        } else {
            const error = await response.json();
            showAlert(error.detail || 'Error creating subscription', 'error');
        }
    } catch (error) {
        showAlert('Error creating subscription: ' + error.message, 'error');
    }
}

async function editSubscription(id) {
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : {
            'Authorization': `Bearer ${window.getToken ? window.getToken() : localStorage.getItem('access_token')}`
        };
        const response = await fetch(`${API_BASE}/subscriptions/${id}`, {
            headers: headers,
            credentials: 'include'  // Include cookies for authentication
        });
        const subscription = await response.json();
        
        document.getElementById('subscriptionId').value = subscription.id;
        document.getElementById('subscriptionStartDate').value = subscription.start_date ? subscription.start_date.split('T')[0] : '';
        document.getElementById('subscriptionStatus').value = subscription.status;
        document.getElementById('subscriptionEndDate').value = subscription.end_date ? subscription.end_date.split('T')[0] : '';
        document.getElementById('subscriptionNextBillingDate').value = subscription.next_billing_date ? subscription.next_billing_date.split('T')[0] : '';
        document.getElementById('subscriptionAmount').value = subscription.amount;
        
        // Set customer and product (read-only in edit mode)
        if (subscription.customer_id) {
            document.getElementById('subscriptionCustomerId').value = subscription.customer_id;
            document.getElementById('subscriptionCustomerId').disabled = true;
        }
        if (subscription.product_id) {
            document.getElementById('subscriptionProductId').value = subscription.product_id;
            document.getElementById('subscriptionProductId').disabled = true;
        }
        
        document.getElementById('subscriptionForm').onsubmit = updateSubscription;
        openModal('subscriptionModal');
    } catch (error) {
        showAlert('Error loading subscription: ' + error.message, 'error');
    }
}

async function updateSubscription(event) {
    event.preventDefault();
    const id = document.getElementById('subscriptionId').value;
    const formData = new FormData(event.target);
    const startDate = formData.get('start_date');
    const subscription = {
        status: formData.get('status'),
        start_date: startDate ? new Date(startDate).toISOString() : null,
        end_date: formData.get('end_date') || null,
        next_billing_date: formData.get('next_billing_date') || null,
        amount: parseFloat(formData.get('amount'))
    };
    
    try {
        const token = window.getToken ? window.getToken() : localStorage.getItem('access_token');
        const response = await fetch(`${API_BASE}/subscriptions/${id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(subscription),
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            showAlert('Subscription updated successfully!');
            closeModal('subscriptionModal');
            // Re-enable disabled fields
            document.getElementById('subscriptionCustomerId').disabled = false;
            document.getElementById('subscriptionProductId').disabled = false;
            loadSubscriptions();
        } else {
            const error = await response.json();
            showAlert(error.detail || 'Error updating subscription', 'error');
        }
    } catch (error) {
        showAlert('Error updating subscription: ' + error.message, 'error');
    }
}

async function deleteSubscription(id) {
    if (!confirm('Are you sure you want to delete this subscription?')) return;
    
    try {
        const token = window.getToken ? window.getToken() : localStorage.getItem('access_token');
        const response = await fetch(`${API_BASE}/subscriptions/${id}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            showAlert('Subscription deleted successfully!');
            loadSubscriptions();
        } else {
            showAlert('Error deleting subscription', 'error');
        }
    } catch (error) {
        showAlert('Error deleting subscription: ' + error.message, 'error');
    }
}

// Update navigation based on login status
function updateNavigation() {
    const authNav = document.getElementById('authNav');
    const navLinks = document.querySelectorAll('nav a');
    
    if (!authNav) return;
    
    // Check if logged in (from localStorage or server-side variable)
    const isLoggedIn = window.isLoggedIn ? window.isLoggedIn() : false;
    const userRole = window.userRole || null;
    
    // Check if dropdown menu already exists (don't replace it)
    const userMenu = authNav.querySelector('.user-menu');
    if (userMenu && isLoggedIn) {
        // Dropdown menu already exists, just show/hide it
        authNav.style.display = 'flex';
        // Re-initialize dropdown after navigation update
        setTimeout(() => {
            if (typeof window.initUserDropdown === 'function') {
                window.initUserDropdown();
            } else if (typeof initUserDropdown === 'function') {
                initUserDropdown();
            }
        }, 150);
    } else {
        // Update auth navigation only if dropdown doesn't exist
        if (isLoggedIn) {
            // Don't replace if dropdown exists
            if (!userMenu) {
                let authHTML = '<a href="/profile">Profile</a>';
                if (userRole === 'admin') {
                    authHTML += ' <a href="/admin">Admin</a>';
                    authHTML += ' <a href="/users">Users</a>';
                }
                authHTML += ' <a href="#" onclick="logout(); return false;">Logout</a>';
                authNav.innerHTML = authHTML;
            }
            
            // Show protected links
            navLinks.forEach(link => {
                const href = link.getAttribute('href');
                if (href && !href.startsWith('#') && href !== '/login' && href !== '/register') {
                    link.style.display = '';
                }
            });
        } else {
            authNav.innerHTML = '<a href="/login">Login</a> <a href="/register">Register</a>';
            
            // Hide protected links
            navLinks.forEach(link => {
                const href = link.getAttribute('href');
                if (href && ['/customers', '/products', '/subscriptions', '/reports', '/admin', '/profile', '/users'].includes(href)) {
                    link.style.display = 'none';
                }
            });
        }
    }
}

// Toggle user dropdown - global function
function toggleUserDropdown(event) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    
    const userDropdown = document.getElementById('userDropdown') || document.querySelector('.user-dropdown');
    if (userDropdown) {
        userDropdown.classList.toggle('show');
        console.log('Dropdown toggled, show class:', userDropdown.classList.contains('show'));
    } else {
        console.error('User dropdown not found');
    }
}

// User dropdown menu functionality
function initUserDropdown() {
    const userMenuButton = document.querySelector('.user-menu-button');
    const userDropdown = document.getElementById('userDropdown') || document.querySelector('.user-dropdown');
    
    if (!userMenuButton || !userDropdown) {
        console.log('Dropdown elements not found');
        return;
    }
    
    // Ensure onclick handler is set (as fallback)
    if (!userMenuButton.onclick) {
        userMenuButton.onclick = function(e) {
            toggleUserDropdown(e);
        };
    }
    
    // Close dropdown when clicking outside
    const closeDropdown = function(e) {
        if (!userMenuButton.contains(e.target) && !userDropdown.contains(e.target)) {
            userDropdown.classList.remove('show');
        }
    };
    
    // Remove old listener if exists and add new one
    document.removeEventListener('click', closeDropdown);
    document.addEventListener('click', closeDropdown);
    
    // Close dropdown when clicking on a menu item
    const dropdownItems = userDropdown.querySelectorAll('.user-dropdown-item');
    dropdownItems.forEach(item => {
        item.addEventListener('click', function() {
            userDropdown.classList.remove('show');
        });
    });
    
    console.log('User dropdown initialized successfully');
}

// Get user initials for avatar
function getUserInitials(fullName) {
    if (!fullName) return 'U';
    const names = fullName.trim().split(' ');
    if (names.length >= 2) {
        return (names[0][0] + names[names.length - 1][0]).toUpperCase();
    }
    return fullName[0].toUpperCase();
}

// Check authentication and redirect if needed
function checkAuthAndRedirect() {
    const path = window.location.pathname;
    const protectedPaths = ['/customers', '/products', '/subscriptions', '/reports', '/profile', '/admin', '/users', '/dashboard'];
    const adminPaths = ['/admin', '/users'];
    
    if (protectedPaths.includes(path)) {
        // Server-side authentication is handled via cookies
        // If user is not authenticated, server will redirect to login
        // Only check localStorage token for API calls, not for page redirects
        // This prevents redirect loops when server has authenticated via cookies
        
        const userRole = window.userRole || null;
        
        // Check admin access only (server handles authentication redirect)
        if (adminPaths.includes(path) && userRole !== 'admin') {
            window.location.href = '/dashboard';
            return false;
        }
    }
    
    return true;
}

// Initialize page-specific functions
document.addEventListener('DOMContentLoaded', function() {
    // Check authentication first
    if (!checkAuthAndRedirect()) {
        return;
    }
    
    const path = window.location.pathname;
    
    // Update navigation first
    updateNavigation();
    
    // Initialize user dropdown AFTER navigation is updated
    // Use setTimeout to ensure DOM is ready
    setTimeout(function() {
        initUserDropdown();
    }, 100);
    
    if (path.includes('customers')) {
        // Hide action buttons for customers
        const role = window.userRole;
        if (role === 'customer') {
            const actionsDiv = document.getElementById('customerActions');
            if (actionsDiv) actionsDiv.style.display = 'none';
        }
        
        const form = document.getElementById('customerForm');
        if (form) {
            form.onsubmit = createCustomer;
        }
        loadCustomers();
    } else if (path.includes('products')) {
        const form = document.getElementById('productForm');
        if (form) {
            form.onsubmit = createProduct;
        }
        loadProducts();
    } else if (path.includes('subscriptions')) {
        // Hide action buttons for customers
        const role = window.userRole;
        if (role === 'customer') {
            const actionsDiv = document.querySelector('.page-header > div');
            if (actionsDiv) {
                const buttons = actionsDiv.querySelectorAll('button, a');
                buttons.forEach(btn => {
                    if (btn.textContent.includes('Add') || btn.textContent.includes('Import')) {
                        btn.style.display = 'none';
                    }
                });
            }
        } else {
            // Only load customer/product dropdowns for admin/staff
            loadCustomersForSubscription();
            loadProductsForSubscription();
        }
        
        const form = document.getElementById('subscriptionForm');
        if (form && role !== 'customer') {
            form.onsubmit = createSubscription;
        }
        loadSubscriptions();
    }
});

// Make functions globally accessible
window.updateNavigation = updateNavigation;
window.loadCustomers = loadCustomers;
window.loadProducts = loadProducts;
window.loadSubscriptions = loadSubscriptions;
window.checkAuthAndRedirect = checkAuthAndRedirect;
window.initUserDropdown = initUserDropdown;
window.toggleUserDropdown = toggleUserDropdown;

// Also initialize dropdown on window load as fallback
window.addEventListener('load', function() {
    setTimeout(function() {
        if (typeof window.initUserDropdown === 'function') {
            window.initUserDropdown();
        }
    }, 200);
});

