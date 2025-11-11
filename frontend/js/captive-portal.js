document.addEventListener('DOMContentLoaded', () => {
    setupTabs();
    loadPlans();
    setupForms();
});

function setupTabs() {
    document.querySelectorAll('[data-tab]').forEach(tab => {
        tab.addEventListener('click', (e) => {
            e.preventDefault();
            const tabName = tab.dataset.tab;
            
            document.querySelectorAll('[role="tabpanel"]').forEach(panel => {
                panel.style.display = 'none';
            });
            document.querySelectorAll('[data-tab]').forEach(t => {
                t.classList.remove('active');
            });
            
            document.getElementById(`${tabName}-tab`).style.display = 'block';
            tab.classList.add('active');
        });
    });
}

async function loadPlans() {
    try {
        const plans = await apiClient.getPublicPlans();
        const container = document.getElementById('plans-container');
        if (!container) return;

        container.innerHTML = '';
        
        (plans || []).forEach(plan => {
            const card = document.createElement('div');
            card.className = 'col-md-4 mb-3';
            card.innerHTML = `
                <div class="plan-card" onclick="selectPlan(${plan.id}, '${plan.name}', ${plan.price})">
                    <h5>${plan.name}</h5>
                    <p class="text-muted">${plan.duration_days} days</p>
                    <h3 class="text-primary">KES ${plan.price}</h3>
                    <small class="text-secondary">${plan.bandwidth_limit_gb} GB</small>
                </div>
            `;
            container.appendChild(card);
        });
    } catch (error) {
        console.error('Failed to load plans:', error);
    }
}

function selectPlan(planId, planName, planPrice) {
    document.getElementById('selected-plan').value = planId;
    document.getElementById('plan-info').innerHTML = `
        Selected: <strong>${planName}</strong> - KES ${planPrice}
    `;
}

function setupForms() {
    document.getElementById('login-form')?.addEventListener('submit', handleLogin);
    document.getElementById('register-form')?.addEventListener('submit', handleRegister);
}

async function handleLogin(e) {
    e.preventDefault();
    
    const username = document.getElementById('login-username').value;
    const password = document.getElementById('login-password').value;
    
    try {
        const response = await apiClient.loginUser(username, password);
        localStorage.setItem('user_token', response.token);
        showSuccess('Login successful!');
        setTimeout(() => window.location.href = '/captive/connected.html', 1000);
    } catch (error) {
        showError('Login failed: ' + error.message);
    }
}

async function handleRegister(e) {
    e.preventDefault();
    
    const username = document.getElementById('register-username').value;
    const password = document.getElementById('register-password').value;
    const phoneNumber = document.getElementById('register-phone').value;
    const planId = document.getElementById('selected-plan').value;
    
    if (!planId) {
        showError('Please select a plan');
        return;
    }
    
    try {
        const response = await apiClient.registerUser({
            username,
            password,
            phone_number: phoneNumber,
            plan_id: parseInt(planId),
        });
        
        if (response.payment_request_id) {
            await initiatePayment(phoneNumber, response.amount, planId);
        } else {
            showSuccess('Registration successful! Redirecting to login...');
            setTimeout(() => {
                document.querySelector('[data-tab="login"]').click();
            }, 1000);
        }
    } catch (error) {
        showError('Registration failed: ' + error.message);
    }
}

async function initiatePayment(phoneNumber, amount, planId) {
    try {
        const response = await apiClient.initiatePayment(phoneNumber, amount, planId);
        showSuccess('Payment prompt sent to your phone');
        setTimeout(() => window.location.href = '/captive/connected.html', 2000);
    } catch (error) {
        showError('Payment initiation failed: ' + error.message);
    }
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
