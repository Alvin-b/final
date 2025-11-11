let stationModal, currentStationId = null;

document.addEventListener('DOMContentLoaded', function() {
    stationModal = new bootstrap.Modal(document.getElementById('stationModal'));
    
    // Setup event listeners
    document.getElementById('saveStationBtn').addEventListener('click', saveStation);
    document.getElementById('testStationBtn').addEventListener('click', testStationConnection);
    
    // Load stations when page is shown
    const stationsLink = document.querySelector('[data-page="stations"]');
    stationsLink.addEventListener('click', function() {
        loadStations();
    });
});

function showCreateStationModal() {
    currentStationId = null;
    document.getElementById('stationForm').reset();
    document.getElementById('stationModalTitle').textContent = 'Add MikroTik Station';
    document.getElementById('testStationBtn').style.display = 'none';
    stationModal.show();
}

function showEditStationModal(stationId) {
    currentStationId = stationId;
    document.getElementById('stationModalTitle').textContent = 'Edit MikroTik Station';
    document.getElementById('testStationBtn').style.display = 'inline-block';
    
    // Load station data
    const token = localStorage.getItem('authToken');
    fetch(`/api/admin/stations/${stationId}`, {
        headers: { 'Authorization': `Bearer ${token}` }
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            const s = data.station;
            document.getElementById('stationName').value = s.name;
            document.getElementById('stationIp').value = s.ip_address;
            document.getElementById('stationPort').value = s.port;
            document.getElementById('stationUsername').value = s.username;
            document.getElementById('stationProfile').value = s.profile_name;
            document.getElementById('stationIdentity').value = s.identity || '';
            document.getElementById('stationUseSSL').checked = s.use_ssl;
            document.getElementById('stationActive').checked = s.is_active;
            document.getElementById('stationDefault').checked = s.is_default;
            stationModal.show();
        }
    })
    .catch(e => alert('Error loading station: ' + e));
}

function saveStation() {
    const token = localStorage.getItem('authToken');
    const method = currentStationId ? 'PUT' : 'POST';
    const url = currentStationId 
        ? `/api/admin/stations/${currentStationId}` 
        : '/api/admin/stations';
    
    const data = {
        name: document.getElementById('stationName').value,
        ip_address: document.getElementById('stationIp').value,
        port: parseInt(document.getElementById('stationPort').value),
        username: document.getElementById('stationUsername').value,
        password: document.getElementById('stationPassword').value || undefined,
        profile_name: document.getElementById('stationProfile').value,
        identity: document.getElementById('stationIdentity').value,
        use_ssl: document.getElementById('stationUseSSL').checked,
        is_active: document.getElementById('stationActive').checked,
        is_default: document.getElementById('stationDefault').checked
    };
    
    // Remove password if editing and not changed
    if (currentStationId && !document.getElementById('stationPassword').value) {
        delete data.password;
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
            stationModal.hide();
            loadStations();
            alert('Station saved successfully!');
        } else {
            alert('Error: ' + data.message);
        }
    })
    .catch(e => alert('Error saving station: ' + e));
}

function testStationConnection() {
    if (!currentStationId) return;
    
    const token = localStorage.getItem('authToken');
    const btn = document.getElementById('testStationBtn');
    btn.disabled = true;
    btn.textContent = 'Testing...';
    
    fetch(`/api/admin/stations/${currentStationId}/test`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            alert('✓ Connection successful!\nStatus: ' + data.connection_status);
        } else {
            alert('✗ Connection failed:\n' + data.message);
        }
        btn.disabled = false;
        btn.textContent = 'Test Connection';
        loadStations();
    })
    .catch(e => {
        alert('Error testing connection: ' + e);
        btn.disabled = false;
        btn.textContent = 'Test Connection';
    });
}

function deleteStation(stationId) {
    if (!confirm('Are you sure you want to delete this station?')) return;
    
    const token = localStorage.getItem('authToken');
    fetch(`/api/admin/stations/${stationId}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            loadStations();
            alert('Station deleted successfully!');
        } else {
            alert('Error: ' + data.message);
        }
    })
    .catch(e => alert('Error deleting station: ' + e));
}

function loadStations() {
    const token = localStorage.getItem('authToken');
    fetch('/api/admin/stations', {
        headers: { 'Authorization': `Bearer ${token}` }
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            displayStations(data.stations);
        }
    })
    .catch(e => console.error('Error loading stations:', e));
}

function displayStations(stations) {
    const tbody = document.querySelector('#stations-table tbody');
    tbody.innerHTML = '';
    
    stations.forEach(station => {
        const statusBadge = station.connection_status === 'active' 
            ? '<span class="badge bg-success">Active</span>' 
            : '<span class="badge bg-secondary">Unknown</span>';
        
        const row = `
            <tr>
                <td>${station.name}</td>
                <td>${station.ip_address}:${station.port}</td>
                <td>${statusBadge}</td>
                <td>${station.is_default ? '<span class="badge bg-primary">Default</span>' : ''}</td>
                <td>${station.is_active ? '<span class="badge bg-success">Yes</span>' : '<span class="badge bg-danger">No</span>'}</td>
                <td>
                    <button class="btn btn-sm btn-info" onclick="showEditStationModal('${station.id}')">Edit</button>
                    <button class="btn btn-sm btn-danger" onclick="deleteStation('${station.id}')">Delete</button>
                </td>
            </tr>
        `;
        tbody.innerHTML += row;
    });
}
