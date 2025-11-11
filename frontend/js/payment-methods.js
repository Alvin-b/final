let paymentMethodModal, currentMethodId = null;

document.addEventListener('DOMContentLoaded', function() {
    paymentMethodModal = new bootstrap.Modal(document.getElementById('paymentMethodModal'));
    
    // Setup event listeners
    document.getElementById('savePaymentMethodBtn').addEventListener('click', savePaymentMethod);
    
    // Load payment methods when page is shown
    const paymentMethodsLink = document.querySelector('[data-page="payment-methods"]');
    paymentMethodsLink.addEventListener('click', function() {
        loadPaymentMethods();
    });
});

function updatePaymentMethodFields() {
    const type = document.getElementById('methodType').value;
    document.getElementById('paybillFields').style.display = type === 'paybill' ? 'block' : 'none';
    document.getElementById('tillFields').style.display = type === 'till' ? 'block' : 'none';
    
    // Clear fields
    document.getElementById('paybillNumber').value = '';
    document.getElementById('accountReference').value = '';
    document.getElementById('tillNumber').value = '';
}

function showCreatePaymentMethodModal() {
    currentMethodId = null;
    document.getElementById('paymentMethodForm').reset();
    document.getElementById('paymentMethodModalTitle').textContent = 'Add Payment Method';
    document.getElementById('paybillFields').style.display = 'none';
    document.getElementById('tillFields').style.display = 'none';
    paymentMethodModal.show();
}

function showEditPaymentMethodModal(methodId) {
    currentMethodId = methodId;
    document.getElementById('paymentMethodModalTitle').textContent = 'Edit Payment Method';
    
    // Load payment method data
    const token = localStorage.getItem('authToken');
    fetch(`/api/admin/payment-methods/${methodId}`, {
        headers: { 'Authorization': `Bearer ${token}` }
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            const m = data.payment_method;
            document.getElementById('methodType').value = m.method_type;
            updatePaymentMethodFields();
            document.getElementById('methodName').value = m.name;
            document.getElementById('methodDescription').value = m.description || '';
            
            if (m.method_type === 'paybill') {
                document.getElementById('paybillNumber').value = m.paybill_number;
                document.getElementById('accountReference').value = m.account_reference;
            } else if (m.method_type === 'till') {
                document.getElementById('tillNumber').value = m.till_number;
            }
            
            document.getElementById('methodActive').checked = m.is_active;
            document.getElementById('methodDefault').checked = m.is_default;
            paymentMethodModal.show();
        }
    })
    .catch(e => alert('Error loading payment method: ' + e));
}

function savePaymentMethod() {
    const token = localStorage.getItem('authToken');
    const method = currentMethodId ? 'PUT' : 'POST';
    const url = currentMethodId 
        ? `/api/admin/payment-methods/${currentMethodId}` 
        : '/api/admin/payment-methods';
    
    const type = document.getElementById('methodType').value;
    if (!type) {
        alert('Please select a method type');
        return;
    }
    
    const data = {
        method_type: type,
        name: document.getElementById('methodName').value,
        description: document.getElementById('methodDescription').value,
        is_active: document.getElementById('methodActive').checked,
        is_default: document.getElementById('methodDefault').checked
    };
    
    if (type === 'paybill') {
        data.paybill_number = document.getElementById('paybillNumber').value;
        data.account_reference = document.getElementById('accountReference').value;
        
        if (!data.paybill_number || !data.account_reference) {
            alert('Please fill in Paybill number and Account reference');
            return;
        }
    } else if (type === 'till') {
        data.till_number = document.getElementById('tillNumber').value;
        
        if (!data.till_number) {
            alert('Please fill in Till number');
            return;
        }
    }
    
    fetch(url, {
        method: method,
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(data)
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            paymentMethodModal.hide();
            loadPaymentMethods();
            alert('Payment method saved successfully!');
        } else {
            alert('Error: ' + data.message);
        }
    })
    .catch(e => alert('Error saving payment method: ' + e));
}

function deletePaymentMethod(methodId) {
    if (!confirm('Are you sure you want to delete this payment method?')) return;
    
    const token = localStorage.getItem('authToken');
    fetch(`/api/admin/payment-methods/${methodId}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            loadPaymentMethods();
            alert('Payment method deleted successfully!');
        } else {
            alert('Error: ' + data.message);
        }
    })
    .catch(e => alert('Error deleting payment method: ' + e));
}

function loadPaymentMethods() {
    const token = localStorage.getItem('authToken');
    fetch('/api/admin/payment-methods', {
        headers: { 'Authorization': `Bearer ${token}` }
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            displayPaymentMethods(data.payment_methods);
        }
    })
    .catch(e => console.error('Error loading payment methods:', e));
}

function displayPaymentMethods(methods) {
    const tbody = document.querySelector('#payment-methods-table tbody');
    tbody.innerHTML = '';
    
    methods.forEach(method => {
        let number = '';
        if (method.method_type === 'paybill') {
            number = method.paybill_number;
        } else if (method.method_type === 'till') {
            number = method.till_number;
        }
        
        const typeFormated = method.method_type.charAt(0).toUpperCase() + method.method_type.slice(1);
        const accountRef = method.account_reference ? `<small class="text-muted">${method.account_reference}</small>` : '';
        
        const row = `
            <tr>
                <td>${method.name}</td>
                <td><span class="badge bg-primary">${typeFormated}</span></td>
                <td>${number}</td>
                <td>${accountRef}</td>
                <td>${method.is_default ? '<span class="badge bg-success">Default</span>' : ''}</td>
                <td>${method.is_active ? '<span class="badge bg-success">Yes</span>' : '<span class="badge bg-danger">No</span>'}</td>
                <td>
                    <button class="btn btn-sm btn-info" onclick="showEditPaymentMethodModal('${method.id}')">Edit</button>
                    <button class="btn btn-sm btn-danger" onclick="deletePaymentMethod('${method.id}')">Delete</button>
                </td>
            </tr>
        `;
        tbody.innerHTML += row;
    });
}
