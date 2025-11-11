class APIClient {
    constructor(baseURL = 'http://localhost:5000/api') {
        this.baseURL = baseURL;
        this.token = localStorage.getItem('token');
    }

    setToken(token) {
        this.token = token;
        localStorage.setItem('token', token);
    }

    clearToken() {
        this.token = null;
        localStorage.removeItem('token');
    }

    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers,
        };

        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        try {
            const response = await fetch(url, {
                ...options,
                headers,
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.message || `HTTP ${response.status}`);
            }

            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    // Authentication
    async adminRegister(email, password) {
        return this.request('/auth/admin/register', {
            method: 'POST',
            body: JSON.stringify({ email, password }),
        });
    }

    async adminLogin(email, password) {
        return this.request('/auth/admin/login', {
            method: 'POST',
            body: JSON.stringify({ email, password }),
        });
    }

    // Plans
    async getPlans() {
        return this.request('/plans');
    }

    async createPlan(planData) {
        return this.request('/plans', {
            method: 'POST',
            body: JSON.stringify(planData),
        });
    }

    async updatePlan(planId, planData) {
        return this.request(`/plans/${planId}`, {
            method: 'PUT',
            body: JSON.stringify(planData),
        });
    }

    async deletePlan(planId) {
        return this.request(`/plans/${planId}`, {
            method: 'DELETE',
        });
    }

    // Users
    async getUsers(page = 1, limit = 10) {
        return this.request(`/users?page=${page}&limit=${limit}`);
    }

    async getUserStats() {
        return this.request('/users/stats');
    }

    async getUserTraffic(userId) {
        return this.request(`/users/${userId}/traffic`);
    }

    async disableUser(userId) {
        return this.request(`/users/${userId}/disable`, {
            method: 'POST',
        });
    }

    async enableUser(userId) {
        return this.request(`/users/${userId}/enable`, {
            method: 'POST',
        });
    }

    // Payments
    async getPayments(page = 1, limit = 10) {
        return this.request(`/payments?page=${page}&limit=${limit}`);
    }

    async initiatePayment(phoneNumber, amount, planId) {
        return this.request('/payments/initiate', {
            method: 'POST',
            body: JSON.stringify({ phone_number: phoneNumber, amount, plan_id: planId }),
        });
    }

    // Dashboard
    async getDashboardStats() {
        return this.request('/dashboard/stats');
    }

    async getRevenueData() {
        return this.request('/dashboard/revenue');
    }

    // Captive Portal
    async registerUser(userData) {
        return this.request('/captive/register', {
            method: 'POST',
            body: JSON.stringify(userData),
        });
    }

    async loginUser(username, password) {
        return this.request('/captive/login', {
            method: 'POST',
            body: JSON.stringify({ username, password }),
        });
    }

    async getPublicPlans() {
        return this.request('/captive/plans');
    }
}

const apiClient = new APIClient();
