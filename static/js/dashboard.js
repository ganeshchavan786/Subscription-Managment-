// Dashboard page functionality
// API_BASE is available from app.js (loaded first) via window object

// Get auth token
function getAuthHeaders() {
    const token = localStorage.getItem('access_token');
    if (!token) {
        return {
            'Content-Type': 'application/json'
        };
    }
    return {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
    };
}

// Load dashboard data
async function loadDashboardData() {
    try {
        // Load customers count
        const customersRes = await fetch(`${window.API_BASE || '/api'}/customers/`, {
            headers: getAuthHeaders(),
            credentials: 'include'  // Include cookies for authentication
        });
        if (customersRes.ok) {
            const customers = await customersRes.json();
            const totalCustomersEl = document.getElementById('totalCustomers');
            if (totalCustomersEl) {
                totalCustomersEl.textContent = customers.length || 0;
            }
        }
        
        // Load products count
        const productsRes = await fetch(`${window.API_BASE || '/api'}/products/`, {
            headers: getAuthHeaders(),
            credentials: 'include'  // Include cookies for authentication
        });
        if (productsRes.ok) {
            const products = await productsRes.json();
            const totalProductsEl = document.getElementById('totalProducts');
            if (totalProductsEl) {
                totalProductsEl.textContent = products.length || 0;
            }
        }
        
        // Load subscriptions
        const subsRes = await fetch(`${window.API_BASE || '/api'}/subscriptions/`, {
            headers: getAuthHeaders(),
            credentials: 'include'  // Include cookies for authentication
        });
        if (subsRes.ok) {
            const subscriptions = await subsRes.json();
            // Ensure subscriptions is an array
            if (!Array.isArray(subscriptions)) {
                console.warn('Subscriptions data is not an array:', subscriptions);
                return;
            }
            
            const activeSubs = subscriptions.filter(s => s.status === 'active').length;
            const cancelledSubs = subscriptions.filter(s => s.status === 'cancelled').length;
            const expiredSubs = subscriptions.filter(s => s.status === 'expired').length;
            
            const activeSubsEl = document.getElementById('activeSubscriptions');
            if (activeSubsEl) {
                activeSubsEl.textContent = activeSubs || 0;
            }
            
            // These elements might not exist in the HTML, so we check before setting
            const totalSubsEl = document.getElementById('totalSubs');
            if (totalSubsEl) {
                totalSubsEl.textContent = subscriptions.length || 0;
            }
            
            const cancelledSubsEl = document.getElementById('cancelledSubs');
            if (cancelledSubsEl) {
                cancelledSubsEl.textContent = cancelledSubs || 0;
            }
            
            const expiredSubsEl = document.getElementById('expiredSubs');
            if (expiredSubsEl) {
                expiredSubsEl.textContent = expiredSubs || 0;
            }
            
            // Calculate total revenue
            const totalRevenue = subscriptions.reduce((sum, sub) => sum + (parseFloat(sub.amount) || 0), 0);
            const totalRevenueEl = document.getElementById('totalRevenue');
            if (totalRevenueEl) {
                totalRevenueEl.textContent = `₹${totalRevenue.toFixed(2)}`;
            }
        }
        
        // Set system status
        const systemStatusEl = document.getElementById('systemStatus');
        if (systemStatusEl) {
            systemStatusEl.textContent = 'All systems operational';
            systemStatusEl.style.color = '#28a745';
        }
        
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        const systemStatusEl = document.getElementById('systemStatus');
        if (systemStatusEl) {
            systemStatusEl.textContent = 'Error loading data';
            systemStatusEl.style.color = '#dc3545';
        }
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    // Server-side authentication is handled via cookies
    // If user is not authenticated, server will redirect to login
    // No need to check token here to avoid redirect loops
    
    // Initialize user dropdown - wait a bit for DOM to be ready
    setTimeout(() => {
        if (typeof initUserDropdown === 'function') {
            initUserDropdown();
        } else if (typeof window.initUserDropdown === 'function') {
            window.initUserDropdown();
        }
    }, 100);
    
    loadDashboardData();
});

