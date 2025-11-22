// ============================================
// EzBooks - Frontend Application Logic
// ============================================

const API_BASE = 'http://localhost:5000/api';

// State management
let state = {
    receipts: [],
    vendors: [],
    categories: [],
    cards: [],
    jobs: [],
    selectedReceipts: new Set()
};

// ============= INITIALIZATION =============

document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
    setupEventListeners();
});

async function initializeApp() {
    try {
        await Promise.all([
            loadReceipts(),
            loadVendors(),
            loadCategories(),
            loadCards(),
            loadJobs()
        ]);
        updateStats();
        showToast('Welcome to EzBooks!', 'info');
    } catch (error) {
        showToast('Error loading data', 'error');
        console.error(error);
    }
}

function setupEventListeners() {
    // File input change
    const fileInput = document.getElementById('fileInput');
    fileInput.addEventListener('change', handleFileSelect);
    
    // Drag and drop
    const uploadZone = document.getElementById('uploadZone');
    uploadZone.addEventListener('click', () => fileInput.click());
    uploadZone.addEventListener('dragover', handleDragOver);
    uploadZone.addEventListener('dragleave', handleDragLeave);
    uploadZone.addEventListener('drop', handleDrop);
    
    // Set default export dates
    const today = new Date().toISOString().split('T')[0];
    const firstOfMonth = new Date(new Date().getFullYear(), new Date().getMonth(), 1).toISOString().split('T')[0];
    document.getElementById('exportStartDate').value = firstOfMonth;
    document.getElementById('exportEndDate').value = today;
}

// ============= FILE UPLOAD =============

function handleDragOver(e) {
    e.preventDefault();
    e.currentTarget.classList.add('drag-over');
}

function handleDragLeave(e) {
    e.currentTarget.classList.remove('drag-over');
}

function handleDrop(e) {
    e.preventDefault();
    e.currentTarget.classList.remove('drag-over');
    const files = e.dataTransfer.files;
    uploadFiles(files);
}

function handleFileSelect(e) {
    const files = e.target.files;
    uploadFiles(files);
}

async function uploadFiles(files) {
    if (files.length === 0) return;
    
    const formData = new FormData();
    for (let file of files) {
        formData.append('files', file);
    }
    
    showToast(`Uploading ${files.length} receipt(s)...`, 'info');
    
    try {
        const response = await fetch(`${API_BASE}/receipts/upload`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast(`✓ Processed ${data.count} receipt(s)!`, 'success');
            await loadReceipts();
            updateStats();
            
            // Show approve all button if there are pending receipts
            document.getElementById('approveAllBtn').style.display = 'inline-flex';
        } else {
            showToast('Upload failed', 'error');
        }
    } catch (error) {
        showToast('Upload error', 'error');
        console.error(error);
    }
    
    // Reset file input
    document.getElementById('fileInput').value = '';
}

// ============= DATA LOADING =============

async function loadReceipts() {
    try {
        const response = await fetch(`${API_BASE}/receipts`);
        const data = await response.json();
        state.receipts = data.receipts;
        renderReceiptTable();
    } catch (error) {
        console.error('Error loading receipts:', error);
    }
}

async function loadVendors() {
    try {
        const response = await fetch(`${API_BASE}/vendors`);
        const data = await response.json();
        state.vendors = data.vendors;
        renderFavoriteVendors();
    } catch (error) {
        console.error('Error loading vendors:', error);
    }
}

async function loadCategories() {
    try {
        const response = await fetch(`${API_BASE}/categories`);
        const data = await response.json();
        state.categories = data.categories;
    } catch (error) {
        console.error('Error loading categories:', error);
    }
}

async function loadCards() {
    try {
        const response = await fetch(`${API_BASE}/cards`);
        const data = await response.json();
        state.cards = data.cards;
    } catch (error) {
        console.error('Error loading cards:', error);
    }
}

async function loadJobs() {
    try {
        const response = await fetch(`${API_BASE}/jobs`);
        const data = await response.json();
        state.jobs = data.jobs;
    } catch (error) {
        console.error('Error loading jobs:', error);
    }
}

// ============= RENDERING =============

function renderReceiptTable() {
    const tbody = document.getElementById('receiptTableBody');
    
    if (state.receipts.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="9" class="text-center text-muted">
                    No receipts yet. Upload some to get started!
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = state.receipts.map(receipt => `
        <tr>
            <td>
                <input type="checkbox" 
                       class="receipt-checkbox" 
                       data-id="${receipt.id}"
                       onchange="toggleReceiptSelection(${receipt.id})">
            </td>
            <td>${formatDate(receipt.date)}</td>
            <td>
                ${receipt.vendor_name || 'Unknown'}
                ${!receipt.vendor_id ? '<span class="badge badge-new">New</span>' : ''}
            </td>
            <td class="text-mono">$${receipt.amount.toFixed(2)}</td>
            <td>
                <select class="form-select" 
                        onchange="updateReceipt(${receipt.id}, 'category_id', this.value)">
                    <option value="">Select...</option>
                    ${state.categories.map(cat => `
                        <option value="${cat.id}" ${cat.id === receipt.category_id ? 'selected' : ''}>
                            ${cat.name}
                        </option>
                    `).join('')}
                </select>
            </td>
            <td>
                <select class="form-select" 
                        onchange="updateReceipt(${receipt.id}, 'card_id', this.value)">
                    <option value="">Select...</option>
                    ${state.cards.map(card => `
                        <option value="${card.id}" ${card.id === receipt.card_id ? 'selected' : ''}>
                            ${card.name}
                        </option>
                    `).join('')}
                </select>
            </td>
            <td>
                <select class="form-select" 
                        onchange="updateReceipt(${receipt.id}, 'job_id', this.value)">
                    <option value="">None</option>
                    ${state.jobs.map(job => `
                        <option value="${job.id}" ${job.id === receipt.job_id ? 'selected' : ''}>
                            ${job.name}
                        </option>
                    `).join('')}
                </select>
            </td>
            <td>
                <span class="badge badge-${receipt.status}">
                    ${receipt.status}
                </span>
            </td>
            <td>
                ${receipt.status === 'pending' ? `
                    <button class="btn btn-success btn-icon" 
                            onclick="approveReceipt(${receipt.id})"
                            title="Approve">
                        ✓
                    </button>
                ` : ''}
            </td>
        </tr>
    `).join('');
}

function renderFavoriteVendors() {
    const container = document.getElementById('favoriteVendors');
    const favorites = state.vendors.filter(v => v.is_favorite);
    
    if (favorites.length === 0) {
        container.innerHTML = '<p class="text-muted">No favorites yet</p>';
        return;
    }
    
    container.innerHTML = favorites.map(vendor => `
        <div class="stat-item">
            <span class="stat-label">${vendor.name}</span>
            <span class="text-muted" style="font-size: 0.8rem;">
                ${vendor.default_category_name || '—'}
            </span>
        </div>
    `).join('');
}

// ============= RECEIPT OPERATIONS =============

async function updateReceipt(receiptId, field, value) {
    try {
        const response = await fetch(`${API_BASE}/receipts/${receiptId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ [field]: value || null })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Update local state
            const index = state.receipts.findIndex(r => r.id === receiptId);
            if (index !== -1) {
                state.receipts[index] = data.receipt;
            }
            showToast('Updated!', 'success');
        }
    } catch (error) {
        showToast('Update failed', 'error');
        console.error(error);
    }
}

async function approveReceipt(receiptId) {
    await updateReceipt(receiptId, 'status', 'approved');
    await loadReceipts();
    updateStats();
}

async function approveAll() {
    const pendingIds = state.receipts
        .filter(r => r.status === 'pending')
        .map(r => r.id);
    
    if (pendingIds.length === 0) {
        showToast('No pending receipts', 'info');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/receipts/batch-approve`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ receipt_ids: pendingIds })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast(`✓ Approved ${data.approved_count} receipt(s)!`, 'success');
            await loadReceipts();
            updateStats();
            document.getElementById('approveAllBtn').style.display = 'none';
        }
    } catch (error) {
        showToast('Batch approve failed', 'error');
        console.error(error);
    }
}

function toggleReceiptSelection(receiptId) {
    if (state.selectedReceipts.has(receiptId)) {
        state.selectedReceipts.delete(receiptId);
    } else {
        state.selectedReceipts.add(receiptId);
    }
}

function toggleSelectAll() {
    const checkboxes = document.querySelectorAll('.receipt-checkbox');
    const selectAll = document.getElementById('selectAll').checked;
    
    checkboxes.forEach(cb => {
        cb.checked = selectAll;
        const id = parseInt(cb.dataset.id);
        if (selectAll) {
            state.selectedReceipts.add(id);
        } else {
            state.selectedReceipts.delete(id);
        }
    });
}

// ============= STATS =============

function updateStats() {
    const pending = state.receipts.filter(r => r.status === 'pending').length;
    const thisMonth = state.receipts
        .filter(r => {
            const date = new Date(r.date);
            const now = new Date();
            return date.getMonth() === now.getMonth() && 
                   date.getFullYear() === now.getFullYear();
        })
        .reduce((sum, r) => sum + r.amount, 0);
    
    document.getElementById('statPending').textContent = pending;
    document.getElementById('statMonth').textContent = `$${thisMonth.toFixed(2)}`;
    document.getElementById('statTotal').textContent = state.receipts.length;
}

// ============= EXPORT =============

async function exportCSV() {
    const startDate = document.getElementById('exportStartDate').value;
    const endDate = document.getElementById('exportEndDate').value;
    
    try {
        const response = await fetch(`${API_BASE}/export/csv`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ start_date: startDate, end_date: endDate })
        });
        
        const blob = await response.blob();
        downloadFile(blob, `receipts_${startDate}_to_${endDate}.csv`);
        showToast('CSV exported!', 'success');
        closeModal('exportModal');
    } catch (error) {
        showToast('Export failed', 'error');
        console.error(error);
    }
}

async function exportPDF() {
    const startDate = document.getElementById('exportStartDate').value;
    const endDate = document.getElementById('exportEndDate').value;
    
    try {
        const response = await fetch(`${API_BASE}/export/pdf`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ start_date: startDate, end_date: endDate })
        });
        
        const blob = await response.blob();
        downloadFile(blob, `receipts_${startDate}_to_${endDate}.pdf`);
        showToast('PDF exported!', 'success');
        closeModal('exportModal');
    } catch (error) {
        showToast('Export failed', 'error');
        console.error(error);
    }
}

function downloadFile(blob, filename) {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
}

// ============= JOB MANAGEMENT =============

async function createJob() {
    const name = document.getElementById('newJobName').value.trim();
    
    if (!name) {
        showToast('Please enter a job name', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/jobs`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('Job created!', 'success');
            document.getElementById('newJobName').value = '';
            await loadJobs();
            renderJobList();
        }
    } catch (error) {
        showToast('Failed to create job', 'error');
        console.error(error);
    }
}

function renderJobList() {
    const container = document.getElementById('jobList');
    
    container.innerHTML = state.jobs.map(job => `
        <div class="stat-item">
            <div>
                <strong>${job.name}</strong>
                ${job.total_expenses ? `
                    <div class="text-muted" style="font-size: 0.85rem;">
                        $${job.total_expenses.toFixed(2)} • ${job.receipt_count} receipts
                    </div>
                ` : ''}
            </div>
            <span class="badge badge-${job.status}">${job.status}</span>
        </div>
    `).join('');
}

function renderVendorList() {
    const container = document.getElementById('vendorList');
    
    container.innerHTML = state.vendors.map(vendor => `
        <div class="stat-item">
            <div>
                <strong>${vendor.name}</strong>
                ${vendor.is_favorite ? '<span class="badge badge-new">⭐</span>' : ''}
                <div class="text-muted" style="font-size: 0.85rem;">
                    ${vendor.default_category_name || 'No category'} • 
                    ${vendor.default_card_name || 'No card'}
                </div>
            </div>
        </div>
    `).join('');
}

// ============= MODALS =============

function openExportModal() {
    document.getElementById('exportModal').classList.add('active');
}

function openVendorModal() {
    renderVendorList();
    document.getElementById('vendorModal').classList.add('active');
}

function openJobModal() {
    renderJobList();
    document.getElementById('jobModal').classList.add('active');
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

// Close modal on overlay click
document.addEventListener('click', (e) => {
    if (e.target.classList.contains('modal-overlay')) {
        e.target.classList.remove('active');
    }
});

// ============= TOAST NOTIFICATIONS =============

function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideIn 0.3s ease reverse';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// ============= UTILITIES =============

function formatDate(dateString) {
    if (!dateString) return '—';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'short', 
        day: 'numeric' 
    });
}
