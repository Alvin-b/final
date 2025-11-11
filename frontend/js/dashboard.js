document.addEventListener('DOMContentLoaded', () => {
    const token = localStorage.getItem('authToken') || localStorage.getItem('token');
    if (!token) {
        window.location.href = '/pages/login.html';
        return;
    }

    loadDashboardStats();
    loadRevenueChart();
    setupNavigation();
    setupLogout();
});

async function loadDashboardStats() {
    try {
        const token = localStorage.getItem('authToken') || localStorage.getItem('token');
        const response = await fetch('/api/dashboard/stats', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const stats = await response.json();

        if (stats.success) {
            document.querySelector('[data-stat="users"]').textContent = stats.total_users || 0;
            document.querySelector('[data-stat="plans"]').textContent = stats.total_plans || 0;
            document.querySelector('[data-stat="revenue"]').textContent = `KES ${(stats.total_revenue || 0).toLocaleString()}`;
            document.querySelector('[data-stat="active"]').textContent = stats.active_users || 0;
        }
    } catch (error) {
        showError('Failed to load dashboard statistics: ' + error.message);
    }
}

async function loadRevenueChart() {
    try {
        const token = localStorage.getItem('authToken') || localStorage.getItem('token');
        const response = await fetch('/api/dashboard/revenue', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const data = await response.json();

        const ctx = document.getElementById('revenueChart')?.getContext('2d');
        if (!ctx || !data.success) return;

        new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.labels || [],
                datasets: [{
                    label: 'Revenue (KES)',
                    data: data.amounts || [],
                    borderColor: 'rgb(102, 126, 234)',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    tension: 0.4,
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
            },
        });
    } catch (error) {
        console.warn('Chart loading skipped:', error.message);
    }
}

function setupNavigation() {
    document.querySelectorAll('[data-page]').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const page = link.dataset.page;
            
            // Update active link
            document.querySelectorAll('[data-page]').forEach(l => l.classList.remove('active'));
            link.classList.add('active');
            
            showPage(page);
        });
    });
}

function showPage(page) {
    document.querySelectorAll('.page-content').forEach(el => el.style.display = 'none');

    const pageEl = document.getElementById(`${page}-page`);
    if (pageEl) {
        pageEl.style.display = 'block';

        if (page === 'users') loadUsersTable();
        if (page === 'plans') loadPlansTable();
        if (page === 'payments') loadPaymentsTable();
        if (page === 'stations') loadStations();
        if (page === 'payment-methods') loadPaymentMethods();
    }
}

async function loadUsersTable() {
    try {
        const token = localStorage.getItem('authToken') || localStorage.getItem('token');
        const response = await fetch('/api/users', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const data = await response.json();
        const tbody = document.querySelector('#users-table tbody');
        if (!tbody) return;

        tbody.innerHTML = '';

        (data.users || []).forEach(user => {
            const row = tbody.insertRow();
            row.innerHTML = `
                <td>${user.username}</td>
                <td>${user.phone_number}</td>
                <td>${user.plan_name || 'N/A'}</td>
                <td>${new Date(user.expiry_date).toLocaleDateString()}</td>
                <td>
                    <span class="badge bg-${user.is_active ? 'success' : 'danger'}">
                        ${user.is_active ? 'Active' : 'Inactive'}
                    </span>
                </td>
                <td>
                    <button class="btn btn-sm btn-primary">Action</button>
                </td>
            `;
        });
    } catch (error) {
        showError('Failed to load users: ' + error.message);
    }
}

async function loadPlansTable() {
    try {
        const token = localStorage.getItem('authToken') || localStorage.getItem('token');
        const response = await fetch('/api/plans', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const data = await response.json();
        const tbody = document.querySelector('#plans-table tbody');
        if (!tbody) return;

        tbody.innerHTML = '';

        (data.plans || []).forEach(plan => {
            const row = tbody.insertRow();
            row.innerHTML = `
                <td>${plan.name}</td>
                <td>KES ${plan.price}</td>
                <td>${plan.duration_days} days</td>
                <td>${plan.bandwidth_limit_gb || 'Unlimited'} GB</td>
                <td>
                    <button class="btn btn-sm btn-warning">Edit</button>
                    <button class="btn btn-sm btn-danger">Delete</button>
                </td>
            `;
        });
    } catch (error) {
        showError('Failed to load plans: ' + error.message);
    }
}

async function loadPaymentsTable() {
    try {
        const token = localStorage.getItem('authToken') || localStorage.getItem('token');
        const response = await fetch('/api/payments', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const data = await response.json();
        const tbody = document.querySelector('#payments-table tbody');
        if (!tbody) return;

        tbody.innerHTML = '';

        (data.payments || []).forEach(payment => {
            const row = tbody.insertRow();
            row.innerHTML = `
                <td>${payment.phone_number}</td>
                <td>KES ${payment.amount}</td>
                <td><span class="badge bg-${payment.status === 'completed' ? 'success' : 'warning'}">${payment.status}</span></td>
                <td>${new Date(payment.created_at).toLocaleString()}</td>
            `;
        });
    } catch (error) {
        showError('Failed to load payments: ' + error.message);
    }
}

function setupLogout() {
    document.getElementById('logout-btn')?.addEventListener('click', () => {
        localStorage.removeItem('authToken');
        localStorage.removeItem('token');
        window.location.href = '/pages/login.html';
    });
}

function showSuccess(message) {
    const alert = document.createElement('div');
    alert.className = 'alert alert-success alert-dismissible fade show';
    alert.innerHTML = `${message}<button type="button" class="btn-close" data-bs-dismiss="alert"></button>`;
    document.body.insertBefore(alert, document.body.firstChild);
}

function showError(message) {
    const alert = document.createElement('div');
    alert.className = 'alert alert-danger alert-dismissible fade show';
    alert.innerHTML = `${message}<button type="button" class="btn-close" data-bs-dismiss="alert"></button>`;
    document.body.insertBefore(alert, document.body.firstChild);
}
