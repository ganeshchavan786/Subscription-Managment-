// Authentication functionality
// API_BASE is available from app.js (loaded first) via window object
// Use window.API_BASE directly to avoid redeclaration issues

// Store token in localStorage
function saveToken(token) {
    localStorage.setItem('access_token', token);
}

function getToken() {
    return localStorage.getItem('access_token');
}

function removeToken() {
    localStorage.removeItem('access_token');
}

function isLoggedIn() {
    return !!getToken();
}

// Login function
async function login(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const email = formData.get('email')?.trim();
    const password = formData.get('password');
    
    // Debug logging - show actual password characters (for debugging only)
    console.log('Login attempt:', { 
        email, 
        passwordLength: password?.length,
        passwordFirstChar: password ? password[0] : null,
        passwordLastChar: password ? password[password.length - 1] : null,
        passwordCharCodes: password ? Array.from(password).map(c => c.charCodeAt(0)) : null
    });
    
    // Trim password to remove any accidental whitespace
    const trimmedPassword = password?.trim();
    if (trimmedPassword !== password) {
        console.warn('Password had whitespace! Original length:', password?.length, 'Trimmed length:', trimmedPassword?.length);
    }
    
    if (!email || !password) {
        showSweetAlert(
            'error',
            'Login Failed',
            'Please enter both email and password',
            null
        );
        return;
    }
    
    const loginData = {
        email: email,
        password: trimmedPassword || password  // Use trimmed password
    };
    
    // Additional validation
    if (loginData.password.length !== 9) {
        console.warn(`Password length is ${loginData.password.length}, expected 9 for "Admin@123"`);
        console.warn('Password characters:', Array.from(loginData.password).map(c => `'${c}' (${c.charCodeAt(0)})`).join(', '));
    }
    
    try {
        console.log('Sending login request to:', `${window.API_BASE || '/api'}/auth/login`);
        const response = await fetch(`${window.API_BASE || '/api'}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(loginData)
        });
        
        console.log('Login response status:', response.status);
        
        if (response.ok) {
            const data = await response.json();
            saveToken(data.access_token);
            
            // Show sweet alert
            const userRole = data.user.role || 'customer';
            const redirectMessage = 'Redirecting to Dashboard...';
            
            showSweetAlert(
                'success',
                'Login Successful! 🎉',
                redirectMessage,
                () => {
                    // Get redirect URL from query params or redirect to dashboard
                    const urlParams = new URLSearchParams(window.location.search);
                    const redirectUrl = urlParams.get('redirect');
                    
                    if (redirectUrl) {
                        window.location.href = redirectUrl;
                    } else {
                        window.location.href = '/dashboard';
                    }
                }
            );
        } else {
            let errorMessage = 'Invalid email or password';
            try {
                const error = await response.json();
                errorMessage = error.detail || errorMessage;
                console.error('Login error response:', error);
            } catch (e) {
                console.error('Failed to parse error response:', e);
                errorMessage = `Login failed with status ${response.status}`;
            }
            
            // Show sweet alert for error
            showSweetAlert(
                'error',
                'Login Failed',
                errorMessage,
                null
            );
        }
    } catch (error) {
        console.error('Login error:', error);
        // Show sweet alert for network/connection errors
        if (typeof showSweetAlert === 'function') {
            showSweetAlert(
                'error',
                'Connection Error',
                'Unable to connect to server. Please check your connection and try again.',
                null
            );
        } else {
            showAlert('Error logging in: ' + error.message, 'error');
        }
    }
}

// Register function
async function register(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const password = formData.get('password');
    const confirmPassword = formData.get('confirm_password');
    
    if (password !== confirmPassword) {
        showAlert('Passwords do not match', 'error');
        return;
    }
    
    const registerData = {
        email: formData.get('email'),
        password: password,
        confirm_password: confirmPassword,
        full_name: formData.get('full_name') || null,
        role: 'customer'
    };
    
    try {
        const response = await fetch(`${window.API_BASE || '/api'}/auth/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(registerData)
        });
        
        if (response.ok) {
            const data = await response.json();
            // Show sweet alert
            showSweetAlert(
                'success',
                'Registration Successful! 🎉',
                'Your account has been created successfully. Please login to continue.',
                () => {
                    window.location.href = '/login';
                }
            );
        } else {
            const error = await response.json();
            showAlert(error.detail || 'Error registering user', 'error');
        }
    } catch (error) {
        showAlert('Error registering: ' + error.message, 'error');
    }
}

// Logout function
async function logout() {
    try {
        const response = await fetch(`${window.API_BASE || '/api'}/auth/logout`, {
            method: 'POST'
        });
        
        removeToken();
        window.location.href = '/login';
    } catch (error) {
        removeToken();
        window.location.href = '/login';
    }
}

// Check password strength
function checkPasswordStrength(password) {
    const strengthDiv = document.getElementById('passwordStrength');
    if (!strengthDiv) return;
    
    if (password.length === 0) {
        strengthDiv.textContent = '';
        return;
    }
    
    let strength = 0;
    let message = '';
    
    if (password.length >= 8) strength++;
    if (password.length >= 12) strength++;
    if (/[a-z]/.test(password) && /[A-Z]/.test(password)) strength++;
    if (/\d/.test(password)) strength++;
    if (/[^a-zA-Z\d]/.test(password)) strength++;
    
    if (strength <= 2) {
        message = 'Weak password';
        strengthDiv.className = 'password-strength weak';
    } else if (strength <= 3) {
        message = 'Medium password';
        strengthDiv.className = 'password-strength medium';
    } else {
        message = 'Strong password';
        strengthDiv.className = 'password-strength strong';
    }
    
    strengthDiv.textContent = message;
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    const path = window.location.pathname;
    
    if (path.includes('login')) {
        const loginForm = document.getElementById('loginForm');
        if (loginForm) {
            loginForm.onsubmit = login;
        }
    } else if (path.includes('register')) {
        const registerForm = document.getElementById('registerForm');
        if (registerForm) {
            registerForm.onsubmit = register;
        }
        
        // Password strength checker
        const passwordInput = document.getElementById('regPassword');
        if (passwordInput) {
            passwordInput.addEventListener('input', function() {
                checkPasswordStrength(this.value);
            });
        }
    }
    
    // Check if already logged in
    if (isLoggedIn() && (path.includes('login') || path.includes('register'))) {
        // Redirect to dashboard if already logged in
        window.location.href = '/dashboard';
    }
});

// Make logout available globally
window.logout = logout;
window.isLoggedIn = isLoggedIn;
window.getToken = getToken;

