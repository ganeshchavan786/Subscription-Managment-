// User management functionality
// API_BASE is available from app.js (loaded first) via window object

// Server handles authentication - no need to check token here
// If not authenticated, server will redirect to login

// Use window.getAuthHeaders from app.js for consistent authentication
// This handles both token-based and cookie-based authentication

// Load users
async function loadUsers() {
    try {
        const response = await fetch(`${window.API_BASE || '/api'}/users/`, {
            headers: window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' },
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
                    <td>${user.last_login ? formatDate(user.last_login) : 'Never'}</td>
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
                showAlert('Error loading users', 'error');
            }
        }
    } catch (error) {
        showAlert('Error loading users: ' + error.message, 'error');
    }
}

// Load customers for dropdown
async function loadCustomersForUser() {
    try {
        const response = await fetch(`${window.API_BASE || '/api'}/customers/`, {
            headers: window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' },
            credentials: 'include'  // Include cookies for authentication
        });
        const customers = await response.json();
        const select = document.getElementById('userCustomerId');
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
        showAlert('Passwords do not match', 'error');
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
        const response = await fetch(`${window.API_BASE || '/api'}/users/`, {
            method: 'POST',
            headers: window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' },
            credentials: 'include',  // Include cookies for authentication
            body: JSON.stringify(user)
        });
        
        if (response.ok) {
            showAlert('User created successfully!');
            closeModal('userModal');
            loadUsers();
        } else {
            const error = await response.json();
            showAlert(error.detail || 'Error creating user', 'error');
        }
    } catch (error) {
        showAlert('Error creating user: ' + error.message, 'error');
    }
}

// Edit user
async function editUser(id) {
    try {
        const response = await fetch(`${window.API_BASE || '/api'}/users/${id}`, {
            headers: window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' },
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
        document.getElementById('userPassword').required = false;
        document.getElementById('userConfirmPassword').required = false;
        
        document.getElementById('userForm').onsubmit = updateUser;
        openModal('userModal');
    } catch (error) {
        showAlert('Error loading user: ' + error.message, 'error');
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
        const response = await fetch(`${window.API_BASE || '/api'}/users/${id}`, {
            method: 'PUT',
            headers: window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' },
            credentials: 'include',  // Include cookies for authentication
            body: JSON.stringify(updateData)
        });
        
        if (response.ok) {
            showAlert('User updated successfully!');
            closeModal('userModal');
            loadUsers();
        } else {
            const error = await response.json();
            showAlert(error.detail || 'Error updating user', 'error');
        }
    } catch (error) {
        showAlert('Error updating user: ' + error.message, 'error');
    }
}

// Delete user
async function deleteUser(id) {
    if (!confirm('Are you sure you want to delete this user?')) return;
    
    try {
        const response = await fetch(`${window.API_BASE || '/api'}/users/${id}`, {
            method: 'DELETE',
            headers: window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' },
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            showAlert('User deleted successfully!');
            loadUsers();
        } else {
            showAlert('Error deleting user', 'error');
        }
    } catch (error) {
        showAlert('Error deleting user: ' + error.message, 'error');
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    loadUsers();
    loadCustomersForUser();
    document.getElementById('userForm').onsubmit = createUser;
});

