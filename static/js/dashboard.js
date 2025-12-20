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
            headers: getAuthHeaders()
        });
        if (customersRes.ok) {
            const customers = await customersRes.json();
            document.getElementById('totalCustomers').textContent = customers.length || 0;
        }
        
        // Load products count
        const productsRes = await fetch(`${window.API_BASE || '/api'}/products/`, {
            headers: getAuthHeaders()
        });
        if (productsRes.ok) {
            const products = await productsRes.json();
            document.getElementById('totalProducts').textContent = products.length || 0;
        }
        
        // Load subscriptions
        const subsRes = await fetch(`${window.API_BASE || '/api'}/subscriptions/`, {
            headers: getAuthHeaders()
        });
        if (subsRes.ok) {
            const subscriptions = await subsRes.json();
            const activeSubs = subscriptions.filter(s => s.status === 'active').length;
            const cancelledSubs = subscriptions.filter(s => s.status === 'cancelled').length;
            const expiredSubs = subscriptions.filter(s => s.status === 'expired').length;
            
            document.getElementById('activeSubscriptions').textContent = activeSubs || 0;
            document.getElementById('totalSubs').textContent = subscriptions.length || 0;
            document.getElementById('cancelledSubs').textContent = cancelledSubs || 0;
            document.getElementById('expiredSubs').textContent = expiredSubs || 0;
            
            // Calculate total revenue
            const totalRevenue = subscriptions.reduce((sum, sub) => sum + (parseFloat(sub.amount) || 0), 0);
            document.getElementById('totalRevenue').textContent = `₹${totalRevenue.toFixed(2)}`;
        }
        
        // Set system status
        document.getElementById('systemStatus').textContent = 'All systems operational';
        document.getElementById('systemStatus').style.color = '#28a745';
        
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        document.getElementById('systemStatus').textContent = 'Error loading data';
        document.getElementById('systemStatus').style.color = '#dc3545';
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    // Check authentication
    const token = localStorage.getItem('access_token');
    if (!token) {
        window.location.href = '/login?redirect=/dashboard';
        return;
    }
    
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

