// Profile page functionality
// API_BASE is available from app.js (loaded first) via window object

// Use window.getAuthHeaders from app.js for consistent authentication
// This handles both token-based and cookie-based authentication

// Load user profile
async function loadProfile() {
    try {
        // Server handles authentication via cookies - no need to check token here
        const response = await fetch(`${window.API_BASE || '/api'}/auth/me`, {
            headers: window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' },
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            const user = await response.json();
            console.log('User data loaded:', user); // Debug log
            
            // Fill profile form
            const userIdField = document.getElementById('userId');
            const fullNameField = document.getElementById('profileFullName');
            const emailField = document.getElementById('profileEmail');
            const roleField = document.getElementById('profileRole');
            
            if (userIdField) {
                userIdField.value = user.id || '';
            }
            if (fullNameField) {
                fullNameField.value = user.full_name || '';
            }
            if (emailField) {
                emailField.value = user.email || '';
                console.log('Email set to:', user.email); // Debug
            }
            if (roleField) {
                roleField.value = user.role || 'customer';
            }
            
            // Load customer info if linked
            if (user.customer_id) {
                await loadCustomerInfo(user.customer_id);
            }
        } else {
            if (response.status === 401) {
                // Server will redirect if not authenticated
                window.location.href = '/login';
            } else {
                const errorData = await response.json().catch(() => ({}));
                showAlert(errorData.detail || 'Error loading profile', 'error');
            }
        }
    } catch (error) {
        console.error('Profile load error:', error);
        showAlert('Error loading profile: ' + error.message, 'error');
    }
}

// Load customer information
async function loadCustomerInfo(customerId) {
    try {
        const response = await fetch(`${window.API_BASE || '/api'}/customers/${customerId}`, {
            headers: window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' },
            credentials: 'include'  // Include cookies for authentication
        });
        
        if (response.ok) {
            const customer = await response.json();
            const customerInfo = document.getElementById('customerInfo');
            const customerDetails = document.getElementById('customerDetails');
            
            customerDetails.innerHTML = `
                <p><strong>Customer Name:</strong> ${customer.name}</p>
                <p><strong>Email:</strong> ${customer.email}</p>
                <p><strong>Phone:</strong> ${customer.phone || 'N/A'}</p>
                <p><strong>Status:</strong> ${customer.is_active ? 'Active' : 'Inactive'}</p>
            `;
            customerInfo.style.display = 'block';
        }
    } catch (error) {
        console.error('Error loading customer info:', error);
    }
}

// Update profile
async function updateProfile(event) {
    event.preventDefault();
    
    const userId = document.getElementById('userId').value;
    const formData = new FormData(event.target);
    const updateData = {
        full_name: formData.get('full_name') || null,
        email: formData.get('email')
    };
    
    try {
        const response = await fetch(`${window.API_BASE || '/api'}/users/${userId}`, {
            method: 'PUT',
            headers: window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' },
            credentials: 'include',  // Include cookies for authentication
            body: JSON.stringify(updateData)
        });
        
        if (response.ok) {
            const updatedUser = await response.json();
            // Show success message with sweet alert
            if (typeof showSweetAlert === 'function') {
                showSweetAlert(
                    'success',
                    'Profile Updated! ✅',
                    'Your profile has been updated successfully.',
                    null
                );
            } else {
                showAlert('Profile updated successfully!', 'success');
            }
            // Reload profile to show updated data
            loadProfile();
        } else {
            const error = await response.json();
            showAlert(error.detail || 'Error updating profile', 'error');
        }
    } catch (error) {
        showAlert('Error updating profile: ' + error.message, 'error');
    }
}

// Change password
async function changePassword(event) {
    event.preventDefault();
    
    const userId = document.getElementById('userId').value;
    const formData = new FormData(event.target);
    const newPassword = formData.get('new_password');
    const confirmPassword = formData.get('confirm_password');
    
    if (newPassword !== confirmPassword) {
        showAlert('New passwords do not match', 'error');
        return;
    }
    
    const passwordData = {
        current_password: formData.get('current_password'),
        new_password: newPassword,
        confirm_password: confirmPassword
    };
    
    try {
        const response = await fetch(`${window.API_BASE || '/api'}/users/${userId}/change-password`, {
            method: 'POST',
            headers: window.getAuthHeaders ? window.getAuthHeaders() : { 'Content-Type': 'application/json' },
            credentials: 'include',  // Include cookies for authentication
            body: JSON.stringify(passwordData)
        });
        
        if (response.ok) {
            showAlert('Password changed successfully!');
            event.target.reset();
        } else {
            const error = await response.json();
            showAlert(error.detail || 'Error changing password', 'error');
        }
    } catch (error) {
        showAlert('Error changing password: ' + error.message, 'error');
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    // Server handles authentication - no need to check token here
    // If not authenticated, server will redirect to login
    loadProfile();
    const profileForm = document.getElementById('profileForm');
    const passwordForm = document.getElementById('passwordForm');
    if (profileForm) {
        profileForm.onsubmit = updateProfile;
    }
    if (passwordForm) {
        passwordForm.onsubmit = changePassword;
    }
});

