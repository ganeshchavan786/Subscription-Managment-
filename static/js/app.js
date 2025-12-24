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
    
    // Auto-fill start date for new subscription (Step 4)
    if (modalId === 'subscriptionModal') {
        const subscriptionId = document.getElementById('subscriptionId');
        const startDateInput = document.getElementById('subscriptionStartDate');
        
        // Only auto-fill if it's a new subscription (no ID)
        if (startDateInput && (!subscriptionId || !subscriptionId.value)) {
            const today = new Date().toISOString().split('T')[0];
            if (!startDateInput.value) {
                startDateInput.value = today;
            }
        }
    }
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
        
        // Check if DataTable is available
        if (window.customersTable && typeof window.customersTable.updateData === 'function') {
            window.customersTable.updateData(customers);
            return;
        }
        
        // Try to initialize DataTable if container exists
        const dataTableContainer = document.getElementById('customersDataTable');
        if (dataTableContainer && typeof DataTable !== 'undefined') {
            if (typeof initCustomersDataTable === 'function') {
                initCustomersDataTable();
                return;
            }
        }
        
        // Fallback to old table body method (only if it exists)
        const tbody = document.getElementById('customersTableBody');
        if (!tbody) {
            console.warn('customersTableBody not found and DataTable not initialized. Data may not display.');
            return;
        }
        tbody.innerHTML = '';
        
        const canEdit = canEditDelete();
        
        customers.forEach(customer => {
            const row = tbody.insertRow();
            const companyName = customer.company_name || '-';
            const cityState = customer.city && customer.state 
                ? `${customer.city}, ${customer.state}` 
                : (customer.city || customer.state || '-');
            const typeTier = `${customer.customer_type || 'Individual'}/${customer.customer_tier || 'Standard'}`;
            
            row.innerHTML = `
                <td>${customer.id}</td>
                <td>${customer.name}</td>
                <td>${companyName}</td>
                <td>${customer.email}</td>
                <td>${customer.phone || 'N/A'}</td>
                <td>${cityState}</td>
                <td><small>${typeTier}</small></td>
                <td>${customer.is_active ? '<span style="color: green;">Active</span>' : '<span style="color: red;">Inactive</span>'}</td>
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
        is_active: formData.get('is_active') === 'on',
        // High Priority Fields
        company_name: formData.get('company_name') || null,
        contact_person: formData.get('contact_person') || null,
        city: formData.get('city') || null,
        state: formData.get('state') || null,
        pincode: formData.get('pincode') || null,
        customer_type: formData.get('customer_type') || 'Individual',
        gst_number: formData.get('gst_number') || null,
        alternate_email: formData.get('alternate_email') || null,
        alternate_phone: formData.get('alternate_phone') || null,
        customer_tier: formData.get('customer_tier') || 'Standard'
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
            if (typeof refreshCustomersDataTable === 'function') {
                refreshCustomersDataTable();
            } else if (window.customersTable && typeof window.customersTable.refresh === 'function') {
                window.customersTable.refresh();
            } else if (typeof loadCustomers === 'function') {
                loadCustomers();
            }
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
        
        // Basic fields
        document.getElementById('customerId').value = customer.id;
        document.getElementById('customerName').value = customer.name || '';
        document.getElementById('customerEmail').value = customer.email || '';
        document.getElementById('customerPhone').value = customer.phone || '';
        document.getElementById('customerAddress').value = customer.address || '';
        document.getElementById('customerIsActive').checked = customer.is_active !== false;
        
        // High Priority Fields
        document.getElementById('customerCompanyName').value = customer.company_name || '';
        document.getElementById('customerContactPerson').value = customer.contact_person || '';
        document.getElementById('customerCity').value = customer.city || '';
        document.getElementById('customerState').value = customer.state || '';
        document.getElementById('customerPincode').value = customer.pincode || '';
        document.getElementById('customerType').value = customer.customer_type || 'Individual';
        document.getElementById('customerGST').value = customer.gst_number || '';
        document.getElementById('customerAlternateEmail').value = customer.alternate_email || '';
        document.getElementById('customerAlternatePhone').value = customer.alternate_phone || '';
        document.getElementById('customerTier').value = customer.customer_tier || 'Standard';
        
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
        is_active: formData.get('is_active') === 'on',
        // High Priority Fields
        company_name: formData.get('company_name') || null,
        contact_person: formData.get('contact_person') || null,
        city: formData.get('city') || null,
        state: formData.get('state') || null,
        pincode: formData.get('pincode') || null,
        customer_type: formData.get('customer_type') || null,
        gst_number: formData.get('gst_number') || null,
        alternate_email: formData.get('alternate_email') || null,
        alternate_phone: formData.get('alternate_phone') || null,
        customer_tier: formData.get('customer_tier') || null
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
            if (typeof refreshCustomersDataTable === 'function') {
                refreshCustomersDataTable();
            } else if (window.customersTable && typeof window.customersTable.refresh === 'function') {
                window.customersTable.refresh();
            } else if (typeof loadCustomers === 'function') {
                loadCustomers();
            }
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
            if (typeof refreshCustomersDataTable === 'function') {
                refreshCustomersDataTable();
            } else if (window.customersTable && typeof window.customersTable.refresh === 'function') {
                window.customersTable.refresh();
            } else if (typeof loadCustomers === 'function') {
                loadCustomers();
            }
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
        
        // Check if DataTable is available
        if (window.productsTable && typeof window.productsTable.updateData === 'function') {
            window.productsTable.updateData(products);
            return;
        }
        
        // Try to initialize DataTable if container exists
        const dataTableContainer = document.getElementById('productsDataTable');
        if (dataTableContainer && typeof DataTable !== 'undefined') {
            if (typeof initProductsDataTable === 'function') {
                initProductsDataTable();
                return;
            }
        }
        
        // Fallback to old table body method (only if it exists)
        const tbody = document.getElementById('productsTableBody');
        if (!tbody) {
            console.warn('productsTableBody not found and DataTable not initialized. Data may not display.');
            return;
        }
        tbody.innerHTML = '';
        
        products.forEach(product => {
            const row = tbody.insertRow();
            row.innerHTML = `
                <td>${product.id}</td>
                <td>
                    <strong>${product.name}</strong>
                    ${product.product_code ? `<br><small style="color: #666;">${product.product_code}</small>` : ''}
                </td>
                <td>${product.description || 'N/A'}</td>
                <td>
                    ${product.currency || 'INR'} ${formatCurrency(product.price)}
                    ${product.setup_fee > 0 ? `<br><small style="color: #666;">Setup: ${product.currency || 'INR'} ${formatCurrency(product.setup_fee)}</small>` : ''}
                </td>
                <td>
                    ${product.billing_cycle || 'N/A'}
                    ${product.product_type && product.product_type !== 'Subscription' ? `<br><small style="color: #666;">${product.product_type}</small>` : ''}
                </td>
                <td>
                    <span class="badge ${product.is_active ? 'badge-success' : 'badge-danger'}">
                        ${product.is_active ? 'Active' : 'Inactive'}
                    </span>
                    ${product.category ? `<br><small style="color: #666;">${product.category}</small>` : ''}
                </td>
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
    
    // Build product object with all fields
    const product = {
        name: formData.get('name'),
        description: formData.get('description') || null,
        price: parseFloat(formData.get('price')) || 0,
        billing_cycle: formData.get('billing_cycle'),
        is_active: formData.get('is_active') === 'on' || formData.get('is_active') === 'true',
        // High Priority Fields
        product_code: formData.get('product_code') || null,
        category: formData.get('category') || null,
        product_type: formData.get('product_type') || 'Subscription',
        trial_period_days: parseInt(formData.get('trial_period_days')) || 0,
        setup_fee: parseFloat(formData.get('setup_fee')) || 0.0,
        currency: formData.get('currency') || 'INR',
        tax_rate: parseFloat(formData.get('tax_rate')) || 0.0,
        min_subscription_period: parseInt(formData.get('min_subscription_period')) || 1,
        max_subscription_period: formData.get('max_subscription_period') ? parseInt(formData.get('max_subscription_period')) : null,
        auto_renewal: formData.get('auto_renewal') === 'on' || formData.get('auto_renewal') === 'true',
        // User/Seat Management Fields
        max_users: formData.get('max_users') ? parseInt(formData.get('max_users')) : null,
        pricing_model: formData.get('pricing_model') || 'fixed',
        price_per_user: formData.get('price_per_user') ? parseFloat(formData.get('price_per_user')) : null,
        base_users: parseInt(formData.get('base_users')) || 1
    };
    
    // Remove null/empty optional fields
    Object.keys(product).forEach(key => {
        if (product[key] === null || product[key] === '' || (typeof product[key] === 'number' && isNaN(product[key]))) {
            if (key !== 'description' && key !== 'product_code' && key !== 'category' && key !== 'max_subscription_period' && key !== 'max_users' && key !== 'price_per_user') {
                delete product[key];
            } else if (product[key] === null || product[key] === '') {
                delete product[key];
            }
        }
    });
    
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
            if (typeof refreshProductsDataTable === 'function') {
                refreshProductsDataTable();
            } else if (typeof loadProducts === 'function') {
                loadProducts();
            }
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
        
        // Basic fields
        document.getElementById('productId').value = product.id;
        document.getElementById('productName').value = product.name || '';
        document.getElementById('productDescription').value = product.description || '';
        document.getElementById('productPrice').value = product.price || 0;
        document.getElementById('productBillingCycle').value = product.billing_cycle || 'monthly';
        document.getElementById('productIsActive').checked = product.is_active !== false;
        
        // High Priority Fields
        document.getElementById('productCode').value = product.product_code || '';
        document.getElementById('productCategory').value = product.category || '';
        document.getElementById('productType').value = product.product_type || 'Subscription';
        document.getElementById('productTrialPeriod').value = product.trial_period_days || 0;
        document.getElementById('productSetupFee').value = product.setup_fee || 0;
        document.getElementById('productCurrency').value = product.currency || 'INR';
        document.getElementById('productTaxRate').value = product.tax_rate || 0;
        document.getElementById('productMinPeriod').value = product.min_subscription_period || 1;
        document.getElementById('productMaxPeriod').value = product.max_subscription_period || '';
        document.getElementById('productAutoRenewal').checked = product.auto_renewal !== false;
        
        // User/Seat Management Fields
        document.getElementById('productMaxUsers').value = product.max_users || '';
        document.getElementById('productPricingModel').value = product.pricing_model || 'fixed';
        document.getElementById('productPricePerUser').value = product.price_per_user || '';
        document.getElementById('productBaseUsers').value = product.base_users || 1;
        
        // Update form based on product type
        if (typeof updateProductFormBasedOnType === 'function') {
            updateProductFormBasedOnType();
        }
        
        // Reset to first tab
        if (typeof switchProductTab === 'function') {
            switchProductTab('basic');
        }
        
        // Update modal title
        document.getElementById('productModalTitle').textContent = 'Edit Product';
        document.getElementById('productModalIcon').textContent = '✏️';
        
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
    
    // Build product object with all fields
    const product = {
        name: formData.get('name'),
        description: formData.get('description') || null,
        price: parseFloat(formData.get('price')) || 0,
        billing_cycle: formData.get('billing_cycle'),
        is_active: formData.get('is_active') === 'on' || formData.get('is_active') === 'true',
        // High Priority Fields
        product_code: formData.get('product_code') || null,
        category: formData.get('category') || null,
        product_type: formData.get('product_type') || 'Subscription',
        trial_period_days: formData.get('trial_period_days') ? parseInt(formData.get('trial_period_days')) : null,
        setup_fee: formData.get('setup_fee') ? parseFloat(formData.get('setup_fee')) : null,
        currency: formData.get('currency') || null,
        tax_rate: formData.get('tax_rate') ? parseFloat(formData.get('tax_rate')) : null,
        min_subscription_period: formData.get('min_subscription_period') ? parseInt(formData.get('min_subscription_period')) : null,
        max_subscription_period: formData.get('max_subscription_period') ? parseInt(formData.get('max_subscription_period')) : null,
        auto_renewal: formData.get('auto_renewal') === 'on' || formData.get('auto_renewal') === 'true',
        // User/Seat Management Fields
        max_users: formData.get('max_users') ? parseInt(formData.get('max_users')) : null,
        pricing_model: formData.get('pricing_model') || null,
        price_per_user: formData.get('price_per_user') ? parseFloat(formData.get('price_per_user')) : null,
        base_users: formData.get('base_users') ? parseInt(formData.get('base_users')) : null
    };
    
    // Remove null/empty optional fields for update
    Object.keys(product).forEach(key => {
        if (product[key] === null || product[key] === '' || (typeof product[key] === 'number' && isNaN(product[key]))) {
            delete product[key];
        }
    });
    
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
            if (typeof refreshProductsDataTable === 'function') {
                refreshProductsDataTable();
            } else if (typeof loadProducts === 'function') {
                loadProducts();
            }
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
            if (typeof refreshProductsDataTable === 'function') {
                refreshProductsDataTable();
            } else if (typeof loadProducts === 'function') {
                loadProducts();
            }
        } else {
            const error = await response.json().catch(() => ({}));
            showAlert(error.detail || 'Error deleting product', 'error');
        }
    } catch (error) {
        showAlert('Error deleting product: ' + error.message, 'error');
    }
}

// Subscription Management - Helper Functions

// Tab switching for subscription form
function switchSubscriptionTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('#subscription-tab-basic, #subscription-tab-pricing, #subscription-tab-details').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Remove active class from all tab buttons
    document.querySelectorAll('.form-tabs .tab-btn').forEach(btn => {
        if (btn.getAttribute('data-tab').startsWith('subscription-') || btn.getAttribute('onclick')?.includes('switchSubscriptionTab')) {
            btn.classList.remove('active');
        }
    });
    
    // Show selected tab
    const selectedTab = document.getElementById(`subscription-tab-${tabName}`);
    if (selectedTab) {
        selectedTab.classList.add('active');
    }
    
    // Activate corresponding tab button
    const tabButtons = document.querySelectorAll('.form-tabs .tab-btn');
    tabButtons.forEach(btn => {
        if (btn.getAttribute('data-tab') === tabName || btn.getAttribute('onclick')?.includes(`switchSubscriptionTab('${tabName}')`)) {
            btn.classList.add('active');
        }
    });
    
    // Update progress bar
    const progressFill = document.getElementById('subscriptionFormProgress');
    if (progressFill) {
        const progressMap = { 'basic': 33, 'pricing': 66, 'details': 100 };
        progressFill.style.width = `${progressMap[tabName] || 33}%`;
    }
}

// Auto-fill subscription form when product is selected
async function updateSubscriptionFormBasedOnProduct() {
    const productId = document.getElementById('subscriptionProductId').value;
    if (!productId) {
        // Clear fields if no product selected
        document.getElementById('subscriptionBillingCycle').value = '';
        document.getElementById('subscriptionCurrency').value = 'INR';
        document.getElementById('subscriptionTaxRate').value = '0';
        document.getElementById('subscriptionSetupFee').value = '0';
        currentProductData = null;
        calculateSubscriptionPricing();
        return;
    }
    
    try {
        const headers = window.getAuthHeaders ? window.getAuthHeaders() : {
            'Authorization': `Bearer ${window.getToken ? window.getToken() : localStorage.getItem('access_token')}`
        };
        const response = await fetch(`${API_BASE}/products/${productId}`, {
            headers: headers,
            credentials: 'include'
        });
        
        if (!response.ok) {
            return;
        }
        
        const product = await response.json();
        currentProductData = product; // Cache product data
        
        // Auto-fill billing cycle from product (Step 2) - REQUIRED
        if (product.billing_cycle) {
            document.getElementById('subscriptionBillingCycle').value = product.billing_cycle;
        }
        
        // Auto-fill currency from product
        if (product.currency) {
            document.getElementById('subscriptionCurrency').value = product.currency;
        }
        
        // Auto-fill tax rate from product
        if (product.tax_rate !== undefined && product.tax_rate !== null) {
            document.getElementById('subscriptionTaxRate').value = product.tax_rate;
        }
        
        // Auto-fill setup fee from product
        if (product.setup_fee !== undefined && product.setup_fee !== null) {
            document.getElementById('subscriptionSetupFee').value = product.setup_fee;
        }
        
        // Step 4: Auto-fill current date for start date if not already set
        const startDateInput = document.getElementById('subscriptionStartDate');
        if (!startDateInput.value) {
            const today = new Date().toISOString().split('T')[0];
            startDateInput.value = today;
        }
        
        // Recalculate pricing and dates immediately
        calculateSubscriptionPricing();
        calculateSubscriptionDates();
    } catch (error) {
        console.error('Error loading product:', error);
    }
}

// Store product data globally to avoid multiple fetches
let currentProductData = null;

// Calculate subscription pricing based on product and num_users
function calculateSubscriptionPricing() {
    const productId = document.getElementById('subscriptionProductId').value;
    const numUsers = parseInt(document.getElementById('subscriptionNumUsers').value) || 1;
    const taxRate = parseFloat(document.getElementById('subscriptionTaxRate').value) || 0;
    
    if (!productId) {
        // Clear pricing if no product selected
        document.getElementById('subscriptionBaseAmount').value = '0.00';
        document.getElementById('subscriptionUserAmount').value = '0.00';
        document.getElementById('subscriptionTaxAmount').value = '0.00';
        document.getElementById('subscriptionAmount').value = '0.00';
        return;
    }
    
    // Use cached product data if available, otherwise fetch
    const calculateWithProduct = (product) => {
        let baseAmount = 0;
        let userAmount = 0;
        const setupFee = parseFloat(document.getElementById('subscriptionSetupFee').value) || (product.setup_fee || 0);
        
        // Get base price from product
        const productPrice = parseFloat(product.price) || 0;
        const pricePerUser = parseFloat(product.price_per_user) || productPrice;
        const baseUsers = parseInt(product.base_users) || 1;
        const pricingModel = product.pricing_model || 'fixed';
        
        // Calculate base amount and user amount based on pricing model
        if (pricingModel === 'per-user') {
            // Per-user pricing: base includes base_users, additional users charged separately
            // Base amount = price per user * base users (included in base)
            baseAmount = pricePerUser * baseUsers;
            
            // User amount = additional users beyond base
            if (numUsers > baseUsers) {
                userAmount = pricePerUser * (numUsers - baseUsers);
            } else {
                userAmount = 0;
            }
        } else {
            // Fixed pricing: multiply base price by number of users
            // If 1 user = 13500, then 2 users = 27000
            baseAmount = productPrice * numUsers;
            userAmount = 0;
        }
        
        // Calculate tax (on base + user amount, before setup fee)
        const subtotal = baseAmount + userAmount;
        const taxAmount = subtotal * (taxRate / 100);
        
        // Calculate total: Base + User Amount + Tax + Setup Fee
        const totalAmount = baseAmount + userAmount + taxAmount + setupFee;
        
        // Update form fields
        document.getElementById('subscriptionBaseAmount').value = baseAmount.toFixed(2);
        document.getElementById('subscriptionUserAmount').value = userAmount.toFixed(2);
        document.getElementById('subscriptionTaxAmount').value = taxAmount.toFixed(2);
        document.getElementById('subscriptionAmount').value = totalAmount.toFixed(2);
    };
    
    // If we have cached product data and it matches, use it
    if (currentProductData && currentProductData.id == productId) {
        calculateWithProduct(currentProductData);
    } else {
        // Fetch product details
        fetch(`${API_BASE}/products/${productId}`, {
            headers: window.getAuthHeaders ? window.getAuthHeaders() : {
                'Authorization': `Bearer ${window.getToken ? window.getToken() : localStorage.getItem('access_token')}`
            },
            credentials: 'include'
        })
        .then(response => response.json())
        .then(product => {
            currentProductData = product; // Cache the product data
            calculateWithProduct(product);
        })
        .catch(error => {
            console.error('Error calculating pricing:', error);
        });
    }
}

// Calculate subscription dates based on start date and billing cycle (Step 5)
function calculateSubscriptionDates() {
    const startDateInput = document.getElementById('subscriptionStartDate');
    const billingCycleSelect = document.getElementById('subscriptionBillingCycle');
    const nextBillingInput = document.getElementById('subscriptionNextBillingDate');
    const endDateInput = document.getElementById('subscriptionEndDate');
    
    // If start date is not set, auto-fill with current date (Step 4)
    if (!startDateInput.value) {
        const today = new Date().toISOString().split('T')[0];
        startDateInput.value = today;
    }
    
    if (!billingCycleSelect.value) {
        // Clear dates if billing cycle not selected
        nextBillingInput.value = '';
        endDateInput.value = '';
        return;
    }
    
    const startDate = new Date(startDateInput.value);
    const billingCycle = billingCycleSelect.value;
    
    if (isNaN(startDate.getTime())) {
        return;
    }
    
    // Calculate next billing date (Step 5)
    const nextBillingDate = new Date(startDate);
    const endDate = new Date(startDate);
    
    switch (billingCycle) {
        case 'monthly':
            nextBillingDate.setMonth(nextBillingDate.getMonth() + 1);
            endDate.setMonth(endDate.getMonth() + 1);
            break;
        case 'quarterly':
            nextBillingDate.setMonth(nextBillingDate.getMonth() + 3);
            endDate.setMonth(endDate.getMonth() + 3);
            break;
        case 'semi-annual':
            nextBillingDate.setMonth(nextBillingDate.getMonth() + 6);
            endDate.setMonth(endDate.getMonth() + 6);
            break;
        case 'yearly':
            nextBillingDate.setFullYear(nextBillingDate.getFullYear() + 1);
            endDate.setFullYear(endDate.getFullYear() + 1);
            break;
        case 'one-time':
            // For one-time, end date = start date (no renewal)
            endDate.setDate(endDate.getDate());
            nextBillingInput.value = '';
            endDateInput.value = endDate.toISOString().split('T')[0];
            return;
        default:
            return;
    }
    
    // Set calculated dates
    nextBillingInput.value = nextBillingDate.toISOString().split('T')[0];
    endDateInput.value = endDate.toISOString().split('T')[0];
}

// Update form based on subscription status
function updateSubscriptionFormBasedOnStatus() {
    const status = document.getElementById('subscriptionStatus').value;
    const cancellationFields = document.getElementById('cancellationFields');
    const cancellationDateInput = document.getElementById('subscriptionCancellationDate');
    const cancellationReasonInput = document.getElementById('subscriptionCancellationReason');
    
    if (status === 'cancelled') {
        if (cancellationFields) {
            cancellationFields.style.display = 'block';
        }
        if (cancellationDateInput && !cancellationDateInput.value) {
            // Auto-set cancellation date to today
            cancellationDateInput.value = new Date().toISOString().split('T')[0];
        }
        if (cancellationReasonInput) {
            cancellationReasonInput.required = true;
        }
    } else {
        if (cancellationFields) {
            cancellationFields.style.display = 'none';
        }
        if (cancellationReasonInput) {
            cancellationReasonInput.required = false;
        }
    }
    
    // Show renewal fields if renewal_count > 0
    const renewalCount = parseInt(document.getElementById('subscriptionRenewalCount').value) || 0;
    const renewalFields = document.getElementById('renewalFields');
    if (renewalFields) {
        renewalFields.style.display = renewalCount > 0 ? 'block' : 'none';
    }
}

// Reset subscription form
function resetSubscriptionForm() {
    document.getElementById('subscriptionForm').reset();
    document.getElementById('subscriptionId').value = '';
    document.getElementById('subscriptionModalTitle').textContent = 'Add Subscription';
    document.getElementById('subscriptionModalIcon').textContent = '📋';
    
    // Reset read-only fields
    document.getElementById('subscriptionCustomerId').disabled = false;
    document.getElementById('subscriptionProductId').disabled = false;
    
    // Reset date fields to readonly
    document.getElementById('subscriptionEndDate').readOnly = true;
    document.getElementById('subscriptionNextBillingDate').readOnly = true;
    document.getElementById('subscriptionEndDate').style.background = '#e9ecef';
    document.getElementById('subscriptionNextBillingDate').style.background = '#e9ecef';
    
    // Auto-set current date for start date (Step 4)
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('subscriptionStartDate').value = today;
    
    // Reset num_users to 1
    document.getElementById('subscriptionNumUsers').value = 1;
    
    // Clear product cache
    currentProductData = null;
    
    // Hide conditional fields
    const cancellationFields = document.getElementById('cancellationFields');
    const renewalFields = document.getElementById('renewalFields');
    if (cancellationFields) cancellationFields.style.display = 'none';
    if (renewalFields) renewalFields.style.display = 'none';
}

// Update form based on customer (placeholder for future use)
function updateSubscriptionFormBasedOnCustomer() {
    // Can be used to auto-fill customer-specific defaults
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
        
        // Check if DataTable is available
        if (window.subscriptionsTable && typeof window.subscriptionsTable.updateData === 'function') {
            window.subscriptionsTable.updateData(subscriptions);
            return;
        }
        
        // Try to initialize DataTable if container exists
        const dataTableContainer = document.getElementById('subscriptionsDataTable');
        if (dataTableContainer && typeof DataTable !== 'undefined') {
            // DataTable container exists but not initialized yet
            // Call the initialization function if it exists
            if (typeof initSubscriptionsDataTable === 'function') {
                initSubscriptionsDataTable();
                return;
            }
        }
        
        // Fallback to old table body method (only if it exists)
        const tbody = document.getElementById('subscriptionsTableBody');
        if (!tbody) {
            console.warn('subscriptionsTableBody not found and DataTable not initialized. Data may not display.');
            return;
        }
        tbody.innerHTML = '';
        
        const canEdit = canEditDelete();
        const role = window.userRole;
        
        if (subscriptions.length === 0) {
            tbody.innerHTML = '<tr><td colspan="15" class="loading">No subscriptions found</td></tr>';
            return;
        }
        
        for (const sub of subscriptions) {
            const row = tbody.insertRow();
            const numUsers = sub.num_users || 1;
            
            // Debug: Log subscription data to console
            if (!sub.customer || !sub.product) {
                console.warn('Subscription', sub.id, 'missing customer/product:', {
                    customer: sub.customer,
                    product: sub.product,
                    customer_id: sub.customer_id,
                    product_id: sub.product_id
                });
            }
            
            // Get customer name - handle multiple possible structures
            let customerName = 'N/A';
            if (sub.customer && sub.customer.name) {
                customerName = sub.customer.name;
            } else if (sub.customer_id) {
                // Fallback: Try to get from customer_id if customer object not present
                customerName = `Customer #${sub.customer_id}`;
            }
            
            // Get product name - handle multiple possible structures
            let productName = 'N/A';
            if (sub.product && sub.product.name) {
                productName = sub.product.name;
            } else if (sub.product_id) {
                // Fallback: Try to get from product_id if product object not present
                productName = `Product #${sub.product_id}`;
            }
            
            // Get billing cycle from subscription or product
            let billingCycle = sub.billing_cycle;
            if (!billingCycle && sub.product && sub.product.billing_cycle) {
                billingCycle = sub.product.billing_cycle;
            }
            billingCycle = billingCycle || 'N/A';
            
            const currency = sub.currency || (sub.product && sub.product.currency) || 'INR';
            const baseAmount = sub.base_amount || sub.amount || 0;
            const taxAmount = sub.tax_amount || 0;
            // Total should include: base + user + tax + setup
            const userAmount = sub.user_amount || 0;
            const setupFee = sub.setup_fee || 0;
            const totalAmount = sub.amount || (baseAmount + userAmount + taxAmount + setupFee);
            const renewalCount = sub.renewal_count || 0;
            
            row.innerHTML = `
                <td>${sub.id}</td>
                <td>${formatDate(sub.start_date)}</td>
                <td>${customerName}</td>
                <td>${productName}</td>
                <td><span class="status-badge status-${sub.status}">${sub.status}</span></td>
                <td>${numUsers}</td>
                <td>${billingCycle}</td>
                <td>${currency}</td>
                <td>${formatCurrency(baseAmount)}</td>
                <td>${formatCurrency(taxAmount)}</td>
                <td>${formatCurrency(totalAmount)}</td>
                <td>${formatDate(sub.end_date)}</td>
                <td>${formatDate(sub.next_billing_date)}</td>
                <td>${renewalCount}</td>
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
    
    // Build subscription object with all fields
    const subscription = {
        customer_id: parseInt(formData.get('customer_id')),
        product_id: parseInt(formData.get('product_id')),
        status: formData.get('status') || 'active',
        start_date: startDate ? new Date(startDate).toISOString() : null,
        end_date: formData.get('end_date') ? new Date(formData.get('end_date')).toISOString() : null,
        next_billing_date: formData.get('next_billing_date') ? new Date(formData.get('next_billing_date')).toISOString() : null,
        // New fields
        num_users: parseInt(formData.get('num_users')) || 1,
        billing_cycle: formData.get('billing_cycle') || null,
        currency: formData.get('currency') || 'INR',
        tax_rate: parseFloat(formData.get('tax_rate')) || 0.0,
        base_amount: parseFloat(formData.get('base_amount')) || null,
        user_amount: parseFloat(formData.get('user_amount')) || 0.0,
        tax_amount: parseFloat(formData.get('tax_amount')) || 0.0,
        setup_fee: parseFloat(formData.get('setup_fee')) || 0.0,
        amount: parseFloat(formData.get('amount')) || 0.0,
        cancellation_date: formData.get('cancellation_date') ? new Date(formData.get('cancellation_date')).toISOString() : null,
        cancellation_reason: formData.get('cancellation_reason') || null,
        renewal_count: parseInt(formData.get('renewal_count')) || 0,
        last_renewal_date: formData.get('last_renewal_date') ? new Date(formData.get('last_renewal_date')).toISOString() : null
    };
    
    // Remove null/empty optional fields
    Object.keys(subscription).forEach(key => {
        if (subscription[key] === null || subscription[key] === '' || (typeof subscription[key] === 'number' && isNaN(subscription[key]))) {
            if (key !== 'cancellation_reason') {
                delete subscription[key];
            } else if (subscription[key] === null || subscription[key] === '') {
                delete subscription[key];
            }
        }
    });
    
    try {
        const headers = window.getAuthHeaders();
        const response = await fetch(`${API_BASE}/subscriptions/`, {
            method: 'POST',
            headers: headers,
            body: JSON.stringify(subscription),
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            showAlert('Subscription created successfully!');
            closeModal('subscriptionModal');
            resetSubscriptionForm();
            if (typeof refreshSubscriptionsTable === 'function') {
                refreshSubscriptionsTable();
            } else if (typeof loadSubscriptions === 'function') {
                loadSubscriptions();
            }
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
        
        // Basic fields
        document.getElementById('subscriptionId').value = subscription.id;
        document.getElementById('subscriptionStartDate').value = subscription.start_date ? subscription.start_date.split('T')[0] : '';
        document.getElementById('subscriptionStatus').value = subscription.status || 'active';
        document.getElementById('subscriptionEndDate').value = subscription.end_date ? subscription.end_date.split('T')[0] : '';
        document.getElementById('subscriptionNextBillingDate').value = subscription.next_billing_date ? subscription.next_billing_date.split('T')[0] : '';
        document.getElementById('subscriptionAmount').value = subscription.amount || 0;
        
        // New fields
        document.getElementById('subscriptionNumUsers').value = subscription.num_users || 1;
        document.getElementById('subscriptionBillingCycle').value = subscription.billing_cycle || '';
        document.getElementById('subscriptionCurrency').value = subscription.currency || 'INR';
        document.getElementById('subscriptionTaxRate').value = subscription.tax_rate || 0;
        document.getElementById('subscriptionBaseAmount').value = subscription.base_amount || subscription.amount || 0;
        document.getElementById('subscriptionUserAmount').value = subscription.user_amount || 0;
        document.getElementById('subscriptionTaxAmount').value = subscription.tax_amount || 0;
        document.getElementById('subscriptionSetupFee').value = subscription.setup_fee || 0;
        document.getElementById('subscriptionCancellationDate').value = subscription.cancellation_date ? subscription.cancellation_date.split('T')[0] : '';
        document.getElementById('subscriptionCancellationReason').value = subscription.cancellation_reason || '';
        document.getElementById('subscriptionRenewalCount').value = subscription.renewal_count || 0;
        document.getElementById('subscriptionLastRenewalDate').value = subscription.last_renewal_date ? subscription.last_renewal_date.split('T')[0] : '';
        
        // Set customer and product (read-only in edit mode)
        if (subscription.customer_id) {
            document.getElementById('subscriptionCustomerId').value = subscription.customer_id;
            document.getElementById('subscriptionCustomerId').disabled = true;
        }
        if (subscription.product_id) {
            document.getElementById('subscriptionProductId').value = subscription.product_id;
            document.getElementById('subscriptionProductId').disabled = true;
        }
        
        // Update form based on status
        updateSubscriptionFormBasedOnStatus();
        
        // Update modal title
        document.getElementById('subscriptionModalTitle').textContent = 'Edit Subscription';
        document.getElementById('subscriptionModalIcon').textContent = '✏️';
        
        // Reset to first tab
        if (typeof switchSubscriptionTab === 'function') {
            switchSubscriptionTab('basic');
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
    
    // Build subscription object with all fields
    const subscription = {
        status: formData.get('status') || 'active',
        start_date: startDate ? new Date(startDate).toISOString() : null,
        end_date: formData.get('end_date') ? new Date(formData.get('end_date')).toISOString() : null,
        next_billing_date: formData.get('next_billing_date') ? new Date(formData.get('next_billing_date')).toISOString() : null,
        // New fields
        num_users: formData.get('num_users') ? parseInt(formData.get('num_users')) : null,
        billing_cycle: formData.get('billing_cycle') || null,
        currency: formData.get('currency') || null,
        tax_rate: formData.get('tax_rate') ? parseFloat(formData.get('tax_rate')) : null,
        base_amount: formData.get('base_amount') ? parseFloat(formData.get('base_amount')) : null,
        user_amount: formData.get('user_amount') ? parseFloat(formData.get('user_amount')) : null,
        tax_amount: formData.get('tax_amount') ? parseFloat(formData.get('tax_amount')) : null,
        setup_fee: formData.get('setup_fee') ? parseFloat(formData.get('setup_fee')) : null,
        amount: formData.get('amount') ? parseFloat(formData.get('amount')) : null,
        cancellation_date: formData.get('cancellation_date') ? new Date(formData.get('cancellation_date')).toISOString() : null,
        cancellation_reason: formData.get('cancellation_reason') || null,
        renewal_count: formData.get('renewal_count') ? parseInt(formData.get('renewal_count')) : null,
        last_renewal_date: formData.get('last_renewal_date') ? new Date(formData.get('last_renewal_date')).toISOString() : null
    };
    
    // Remove null/empty optional fields for update
    Object.keys(subscription).forEach(key => {
        if (subscription[key] === null || subscription[key] === '' || (typeof subscription[key] === 'number' && isNaN(subscription[key]))) {
            delete subscription[key];
        }
    });
    
    try {
        const headers = window.getAuthHeaders();
        const response = await fetch(`${API_BASE}/subscriptions/${id}`, {
            method: 'PUT',
            headers: headers,
            body: JSON.stringify(subscription),
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            showAlert('Subscription updated successfully!');
            closeModal('subscriptionModal');
            // Re-enable disabled fields
            document.getElementById('subscriptionCustomerId').disabled = false;
            document.getElementById('subscriptionProductId').disabled = false;
            resetSubscriptionForm();
            if (typeof refreshSubscriptionsTable === 'function') {
                refreshSubscriptionsTable();
            } else if (typeof loadSubscriptions === 'function') {
                loadSubscriptions();
            }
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
            if (typeof refreshSubscriptionsTable === 'function') {
                refreshSubscriptionsTable();
            } else if (typeof loadSubscriptions === 'function') {
                loadSubscriptions();
            }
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
            // Auto-set current date when form is ready for new subscription
            const startDateInput = document.getElementById('subscriptionStartDate');
            if (startDateInput && !startDateInput.value) {
                const today = new Date().toISOString().split('T')[0];
                startDateInput.value = today;
            }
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
window.switchSubscriptionTab = switchSubscriptionTab;
window.updateSubscriptionFormBasedOnProduct = updateSubscriptionFormBasedOnProduct;
window.calculateSubscriptionPricing = calculateSubscriptionPricing;
window.calculateSubscriptionDates = calculateSubscriptionDates;
window.updateSubscriptionFormBasedOnStatus = updateSubscriptionFormBasedOnStatus;
window.updateSubscriptionFormBasedOnCustomer = updateSubscriptionFormBasedOnCustomer;
window.resetSubscriptionForm = resetSubscriptionForm;

// Also initialize dropdown on window load as fallback
window.addEventListener('load', function() {
    setTimeout(function() {
        if (typeof window.initUserDropdown === 'function') {
            window.initUserDropdown();
        }
    }, 200);
});

