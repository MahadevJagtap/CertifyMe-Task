/**
 * CertifyMe - Dashboard JavaScript
 * Handles async CRUD for opportunities, modals, sidebar, and search.
 */

const API_BASE = '/api/opportunities';
let deleteTargetId = null;

// ===================== SIDEBAR =====================
function toggleSidebar() {
    document.getElementById('sidebar').classList.toggle('open');
}

function showSection(section) {
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    if (section === 'opportunities') {
        document.getElementById('navOpportunities').classList.add('active');
    } else {
        document.getElementById('navDashboard').classList.add('active');
    }
}

// ===================== MODALS =====================
function openModal(id) {
    document.getElementById(id).classList.add('active');
    document.body.style.overflow = 'hidden';
}

function closeModal(id) {
    document.getElementById(id).classList.remove('active');
    document.body.style.overflow = '';
}

// Close modal on overlay click
document.querySelectorAll('.modal-overlay').forEach(overlay => {
    overlay.addEventListener('click', (e) => {
        if (e.target === overlay) closeModal(overlay.id);
    });
});

// Close modal on Escape key
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        document.querySelectorAll('.modal-overlay.active').forEach(m => closeModal(m.id));
    }
});

// ===================== ADD OPPORTUNITY =====================
function openAddModal() {
    document.getElementById('modalTitle').textContent = 'Add New Opportunity';
    document.getElementById('editOpportunityId').value = '';
    document.getElementById('opportunityForm').reset();
    document.getElementById('submitOpportunityBtn').innerHTML = '<span>Save Opportunity</span><i class="fas fa-check"></i>';
    openModal('opportunityModal');
}

// ===================== EDIT OPPORTUNITY =====================
async function openEditModal(id) {
    try {
        const res = await fetch(`${API_BASE}/${id}`);
        const data = await res.json();
        if (!data.success) { showToast(data.message, 'danger'); return; }

        const opp = data.opportunity;
        document.getElementById('modalTitle').textContent = 'Edit Opportunity';
        document.getElementById('editOpportunityId').value = opp.id;
        document.getElementById('oppName').value = opp.name;
        document.getElementById('oppCategory').value = opp.category;
        document.getElementById('oppDuration').value = opp.duration;
        document.getElementById('oppStartDate').value = opp.start_date;
        document.getElementById('oppDescription').value = opp.description;
        document.getElementById('oppSkills').value = opp.skills || '';
        document.getElementById('oppMaxApplicants').value = opp.max_applicants || '';
        document.getElementById('oppFuture').value = opp.future_opportunities || '';
        document.getElementById('submitOpportunityBtn').innerHTML = '<span>Update Opportunity</span><i class="fas fa-check"></i>';
        openModal('opportunityModal');
    } catch (err) {
        showToast('Failed to load opportunity data.', 'danger');
    }
}

// ===================== SUBMIT (CREATE / UPDATE) =====================
async function submitOpportunity(event) {
    event.preventDefault();
    const btn = document.getElementById('submitOpportunityBtn');
    const originalHTML = btn.innerHTML;
    btn.innerHTML = '<span class="spinner"></span>';
    btn.disabled = true;

    const editId = document.getElementById('editOpportunityId').value;
    const isEdit = editId !== '';

    const formData = new FormData();
    formData.append('name', document.getElementById('oppName').value);
    formData.append('category', document.getElementById('oppCategory').value);
    formData.append('duration', document.getElementById('oppDuration').value);
    formData.append('start_date', document.getElementById('oppStartDate').value);
    formData.append('description', document.getElementById('oppDescription').value);
    formData.append('skills', document.getElementById('oppSkills').value);
    formData.append('max_applicants', document.getElementById('oppMaxApplicants').value);
    formData.append('future_opportunities', document.getElementById('oppFuture').value);

    try {
        const url = isEdit ? `${API_BASE}/${editId}` : API_BASE;
        const method = isEdit ? 'PUT' : 'POST';
        const res = await fetch(url, { method, body: formData });
        const data = await res.json();

        if (data.success) {
            showToast(data.message, 'success');
            closeModal('opportunityModal');
            // Reload page to reflect changes (keeps server-rendered consistency)
            setTimeout(() => location.reload(), 600);
        } else {
            showToast(data.message, 'danger');
        }
    } catch (err) {
        showToast('An error occurred. Please try again.', 'danger');
    } finally {
        btn.innerHTML = originalHTML;
        btn.disabled = false;
    }
}

// ===================== VIEW DETAILS =====================
async function viewOpportunity(id) {
    try {
        const res = await fetch(`${API_BASE}/${id}`);
        const data = await res.json();
        if (!data.success) { showToast(data.message, 'danger'); return; }

        const opp = data.opportunity;
        document.getElementById('detailsTitle').textContent = opp.name;

        const skillsBadges = opp.skills
            ? opp.skills.split(',').map(s => `<span class="detail-badge">${s.trim()}</span>`).join('')
            : '<span class="text-muted">Not specified</span>';

        document.getElementById('detailsBody').innerHTML = `
            <div class="detail-grid">
                <div class="detail-item">
                    <div class="detail-label">Category</div>
                    <div class="detail-value">${opp.category}</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Duration</div>
                    <div class="detail-value">${opp.duration}</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Start Date</div>
                    <div class="detail-value">${opp.start_date}</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Max Applicants</div>
                    <div class="detail-value">${opp.max_applicants || 'Unlimited'}</div>
                </div>
                <div class="detail-item detail-full">
                    <div class="detail-label">Description</div>
                    <div class="detail-value">${opp.description}</div>
                </div>
                <div class="detail-item detail-full">
                    <div class="detail-label">Skills to Gain</div>
                    <div class="detail-value">${skillsBadges}</div>
                </div>
                <div class="detail-item detail-full">
                    <div class="detail-label">Future Opportunities</div>
                    <div class="detail-value">${opp.future_opportunities || '<span class="text-muted">Not specified</span>'}</div>
                </div>
            </div>
        `;

        document.getElementById('editFromDetailsBtn').setAttribute('onclick', `closeModal('detailsModal'); openEditModal(${opp.id})`);
        openModal('detailsModal');
    } catch (err) {
        showToast('Failed to load opportunity details.', 'danger');
    }
}

// ===================== DELETE =====================
function confirmDelete(id, name) {
    deleteTargetId = id;
    document.getElementById('deleteOppName').textContent = name;
    openModal('deleteModal');
}

async function deleteOpportunity() {
    if (!deleteTargetId) return;
    const btn = document.getElementById('confirmDeleteBtn');
    const originalHTML = btn.innerHTML;
    btn.innerHTML = '<span class="spinner"></span>';
    btn.disabled = true;

    try {
        const res = await fetch(`${API_BASE}/${deleteTargetId}`, { method: 'DELETE' });
        const data = await res.json();

        if (data.success) {
            showToast(data.message, 'success');
            closeModal('deleteModal');
            // Remove card from DOM
            const card = document.querySelector(`.opportunity-card[data-id="${deleteTargetId}"]`);
            if (card) {
                card.style.transition = 'all 0.4s ease';
                card.style.opacity = '0';
                card.style.transform = 'scale(0.8)';
                setTimeout(() => {
                    card.remove();
                    updateStats();
                }, 400);
            }
        } else {
            showToast(data.message, 'danger');
        }
    } catch (err) {
        showToast('Failed to delete opportunity.', 'danger');
    } finally {
        btn.innerHTML = originalHTML;
        btn.disabled = false;
        deleteTargetId = null;
    }
}

// ===================== SEARCH / FILTER =====================
function filterOpportunities() {
    const query = document.getElementById('searchInput').value.toLowerCase();
    document.querySelectorAll('.opportunity-card').forEach(card => {
        const name = card.dataset.name || '';
        const category = card.dataset.category || '';
        card.style.display = (name.includes(query) || category.includes(query)) ? '' : 'none';
    });
}

// ===================== UPDATE STATS =====================
function updateStats() {
    const cards = document.querySelectorAll('.opportunity-card');
    const count = cards.length;
    document.getElementById('totalOpportunities').textContent = count;
    document.getElementById('activeOpportunities').textContent = count;

    const categories = new Set();
    cards.forEach(c => { if (c.dataset.category) categories.add(c.dataset.category); });
    document.getElementById('totalCategories').textContent = categories.size;

    // Show empty state if no cards left
    if (count === 0) {
        const grid = document.getElementById('opportunitiesGrid');
        if (!document.getElementById('emptyState')) {
            grid.innerHTML = `
                <div class="empty-state" id="emptyState">
                    <div class="empty-icon"><i class="fas fa-folder-open"></i></div>
                    <h3>No Opportunities Yet</h3>
                    <p>Click the "New Opportunity" button to create your first opportunity.</p>
                    <button class="btn btn-primary" onclick="openAddModal()">
                        <i class="fas fa-plus"></i><span>Create First Opportunity</span>
                    </button>
                </div>`;
        }
    }
}

// ===================== TOAST HELPER =====================
function showToast(message, type = 'info') {
    const icons = { success: 'fa-check-circle', danger: 'fa-exclamation-circle', info: 'fa-info-circle', warning: 'fa-bell' };
    let container = document.getElementById('flashContainer');
    if (!container) {
        container = document.createElement('div');
        container.className = 'flash-container';
        container.id = 'flashContainer';
        document.body.appendChild(container);
    }
    const toast = document.createElement('div');
    toast.className = `flash-message flash-${type}`;
    toast.innerHTML = `<i class="fas ${icons[type] || icons.info}"></i><span>${message}</span><button class="flash-close" onclick="this.parentElement.remove()">&times;</button>`;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(40px)';
        setTimeout(() => toast.remove(), 400);
    }, 4000);
}
