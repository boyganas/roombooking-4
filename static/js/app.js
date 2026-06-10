/* ==========================================================================
   OUM Room Booking — Front-end JavaScript (app.js)
   ========================================================================== */

const App = (() => {
    // ─── Helpers ────────────────────────────────────────────────────────
    const $ = (sel, ctx = document) => ctx.querySelector(sel);
    const $$ = (sel, ctx = document) => [...ctx.querySelectorAll(sel)];

    function formatDate(dateStr) {
        if (!dateStr) return '—';
        const d = new Date(dateStr + 'T00:00:00');
        return d.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' });
    }

    function formatTime(timeStr) {
        if (!timeStr) return '—';
        return timeStr; // already HH:MM
    }

    function escapeHtml(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }

    // ─── Toast ──────────────────────────────────────────────────────────
    function showToast(message, type = 'info') {
        let container = $('#toast-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'toast-container';
            container.className = 'toast-container';
            document.body.appendChild(container);
        }

        const icons = { success: '✓', error: '✗', info: 'ℹ' };
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.innerHTML = `
            <span class="toast-icon">${icons[type] || icons.info}</span>
            <span class="toast-message">${escapeHtml(message)}</span>
            <button class="toast-close" onclick="this.closest('.toast').remove()">×</button>
        `;
        container.appendChild(toast);

        setTimeout(() => {
            toast.classList.add('removing');
            setTimeout(() => toast.remove(), 300);
        }, 4000);
    }

    // ─── Modal ──────────────────────────────────────────────────────────
    function openModal(content) {
        let overlay = $('#modal-overlay');
        if (!overlay) {
            overlay = document.createElement('div');
            overlay.id = 'modal-overlay';
            overlay.className = 'modal-overlay';
            overlay.addEventListener('click', (e) => {
                if (e.target === overlay) closeModal();
            });
            document.body.appendChild(overlay);
        }
        overlay.innerHTML = `<div class="modal-card">${content}</div>`;
        overlay.classList.add('active');
        document.body.style.overflow = 'hidden';
    }

    function closeModal() {
        const overlay = $('#modal-overlay');
        if (overlay) {
            overlay.classList.remove('active');
            document.body.style.overflow = '';
        }
    }

    // ─── API wrapper ────────────────────────────────────────────────────
    async function apiFetch(url, options = {}) {
        try {
            const resp = await fetch(url, {
                headers: { 'Content-Type': 'application/json' },
                ...options
            });
            const data = await resp.json();
            if (!resp.ok) {
                throw new Error(data.error || `Request failed (${resp.status})`);
            }
            return data;
        } catch (err) {
            if (err.name === 'TypeError' && err.message.includes('fetch')) {
                throw new Error('Network error — please check your connection.');
            }
            throw err;
        }
    }

    // ====================================================================
    //  INDEX PAGE — Booking Form
    // ====================================================================
    const IndexPage = (() => {
        let learningCentres = [];
        let rooms = [];

        async function init() {
            await loadLearningCentres();
            setMinDate();
            bindForm();
        }

        async function loadLearningCentres() {
            try {
                learningCentres = await apiFetch('/api/learning-centres');
                const select = $('#lc-select');
                if (!select) return;
                select.innerHTML = '<option value="">— Select Learning Centre —</option>';
                learningCentres.forEach(lc => {
                    select.innerHTML += `<option value="${lc.id}">${escapeHtml(lc.lc_name)} (${escapeHtml(lc.state)})</option>`;
                });
            } catch (err) {
                showToast(err.message, 'error');
            }
        }

        async function loadRooms(lcId) {
            const select = $('#room-select');
            const preview = $('#room-preview');
            if (!select) return;
            select.innerHTML = '<option value="">— Select Room —</option>';
            if (preview) preview.classList.add('hidden');

            if (!lcId) return;

            try {
                rooms = await apiFetch(`/api/rooms/${lcId}`);
                rooms.forEach(room => {
                    select.innerHTML += `<option value="${room.id}">${escapeHtml(room.room_name)} — ${escapeHtml(room.room_type)} (Cap: ${room.capacity})</option>`;
                });
            } catch (err) {
                showToast(err.message, 'error');
            }
        }

        function showRoomPreview(roomId) {
            const preview = $('#room-preview');
            if (!preview || !roomId) {
                if (preview) preview.classList.add('hidden');
                return;
            }

            const room = rooms.find(r => r.id === parseInt(roomId));
            if (!room) {
                preview.classList.add('hidden');
                return;
            }

            preview.classList.remove('hidden');
            $('#preview-image').src = room.image_path || '/static/images/rooms/discussion_room.svg';
            $('#preview-name').textContent = room.room_name;
            $('#preview-type').textContent = room.room_type;
            $('#preview-capacity').textContent = room.capacity;
        }

        function setMinDate() {
            const dateInput = $('#booking-date');
            if (dateInput) {
                const today = new Date().toISOString().split('T')[0];
                dateInput.setAttribute('min', today);
            }
        }

        function validateForm(form) {
            let valid = true;
            const fields = [
                { id: 'full-name', label: 'Full Name' },
                { id: 'department-select', label: 'Department' },
                { id: 'email-input', label: 'Email' },
                { id: 'phone-input', label: 'Phone' },
                { id: 'lc-select', label: 'Learning Centre' },
                { id: 'room-select', label: 'Room' },
                { id: 'booking-date', label: 'Booking Date' },
                { id: 'start-time', label: 'Start Time' },
                { id: 'end-time', label: 'End Time' },
            ];

            fields.forEach(f => {
                const input = $(`#${f.id}`);
                const errMsg = input?.parentElement?.querySelector('.form-error-msg');
                if (!input) return;
                if (!input.value.trim()) {
                    input.classList.add('error');
                    if (errMsg) { errMsg.textContent = `${f.label} is required`; errMsg.style.display = 'block'; }
                    valid = false;
                } else {
                    input.classList.remove('error');
                    if (errMsg) errMsg.style.display = 'none';
                }
            });

            // Email validation
            const emailInput = $('#email-input');
            if (emailInput && emailInput.value && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(emailInput.value)) {
                emailInput.classList.add('error');
                const errMsg = emailInput.parentElement.querySelector('.form-error-msg');
                if (errMsg) { errMsg.textContent = 'Invalid email format'; errMsg.style.display = 'block'; }
                valid = false;
            }

            // Time order
            const startTime = $('#start-time');
            const endTime = $('#end-time');
            if (startTime && endTime && startTime.value && endTime.value && startTime.value >= endTime.value) {
                endTime.classList.add('error');
                const errMsg = endTime.parentElement.querySelector('.form-error-msg');
                if (errMsg) { errMsg.textContent = 'End time must be after start time'; errMsg.style.display = 'block'; }
                valid = false;
            }

            return valid;
        }

        function bindForm() {
            const lcSelect = $('#lc-select');
            if (lcSelect) {
                lcSelect.addEventListener('change', () => loadRooms(lcSelect.value));
            }

            const roomSelect = $('#room-select');
            if (roomSelect) {
                roomSelect.addEventListener('change', () => showRoomPreview(roomSelect.value));
            }

            const form = $('#booking-form');
            if (form) {
                form.addEventListener('submit', async (e) => {
                    e.preventDefault();
                    if (!validateForm(form)) {
                        showToast('Please fill in all required fields correctly.', 'error');
                        return;
                    }

                    const btn = $('#submit-btn');
                    btn.disabled = true;
                    btn.textContent = 'Submitting...';

                    try {
                        const result = await apiFetch('/api/bookings', {
                            method: 'POST',
                            body: JSON.stringify({
                                name: $('#full-name').value.trim(),
                                department: $('#department-select').value,
                                email: $('#email-input').value.trim(),
                                phone: $('#phone-input').value.trim(),
                                room_id: parseInt($('#room-select').value),
                                booking_date: $('#booking-date').value,
                                start_time: $('#start-time').value,
                                end_time: $('#end-time').value,
                                purpose: $('#purpose-input').value.trim(),
                            })
                        });
                        showToast(result.message || 'Booking created successfully!', 'success');
                        form.reset();
                        const preview = $('#room-preview');
                        if (preview) preview.classList.add('hidden');
                        setMinDate();
                    } catch (err) {
                        showToast(err.message, 'error');
                    } finally {
                        btn.disabled = false;
                        btn.textContent = 'Submit Booking';
                    }
                });
            }
        }

        return { init };
    })();

    // ====================================================================
    //  ADMIN PAGE — Booking Management
    // ====================================================================
    const AdminPage = (() => {
        let allBookings = [];

        async function init() {
            await loadLearningCentres();
            bindFilters();
            bindTable();
            await fetchBookings();
        }

        async function loadLearningCentres() {
            try {
                const centres = await apiFetch('/api/learning-centres');
                const select = $('#filter-lc');
                if (!select) return;
                select.innerHTML = '<option value="">All Learning Centres</option>';
                centres.forEach(lc => {
                    select.innerHTML += `<option value="${lc.id}">${escapeHtml(lc.lc_name)}</option>`;
                });
            } catch (err) {
                showToast(err.message, 'error');
            }
        }

        function getFilters() {
            return {
                lc_id:     $('#filter-lc')?.value || '',
                status:    $('#filter-status')?.value || '',
                date_from: $('#filter-date-from')?.value || '',
                date_to:   $('#filter-date-to')?.value || '',
                department: $('#filter-department')?.value || '',
            };
        }

        async function fetchBookings() {
            const filters = getFilters();
            const params = new URLSearchParams();
            Object.entries(filters).forEach(([k, v]) => {
                if (v) params.set(k, v);
            });

            try {
                allBookings = await apiFetch(`/api/bookings?${params.toString()}`);
                renderTable();
            } catch (err) {
                showToast(err.message, 'error');
            }
        }

        function renderTable() {
            const tbody = $('#bookings-tbody');
            const emptyMsg = $('#table-empty');
            const footer = $('#table-footer-count');

            if (!tbody) return;

            if (allBookings.length === 0) {
                tbody.innerHTML = '';
                if (emptyMsg) emptyMsg.style.display = 'block';
                if (footer) footer.textContent = 'No bookings found';
                return;
            }

            if (emptyMsg) emptyMsg.style.display = 'none';
            if (footer) footer.textContent = `Showing ${allBookings.length} booking(s)`;

            tbody.innerHTML = allBookings.map((b, i) => `
                <tr data-id="${b.id}">
                    <td>${i + 1}</td>
                    <td>${escapeHtml(b.name)}</td>
                    <td>${escapeHtml(b.department)}</td>
                    <td>${escapeHtml(b.lc_name)}</td>
                    <td>${escapeHtml(b.room_name)}</td>
                    <td>${formatDate(b.booking_date)}</td>
                    <td>${formatTime(b.start_time)}–${formatTime(b.end_time)}</td>
                    <td><span class="badge badge-${b.status}">${b.status}</span></td>
                    <td class="actions-cell">
                        ${b.status === 'pending' ? `
                            <button class="btn btn-success btn-sm" onclick="App.Admin.approve(${b.id})">Approve</button>
                            <button class="btn btn-danger btn-sm" onclick="App.Admin.reject(${b.id})">Reject</button>
                        ` : ''}
                        <button class="btn btn-outline btn-sm btn-icon" onclick="App.Admin.deleteBooking(${b.id})" title="Delete">🗑</button>
                    </td>
                </tr>
            `).join('');

            // Row click to show detail modal
            $$('tr[data-id]', tbody).forEach(tr => {
                tr.addEventListener('click', (e) => {
                    if (e.target.closest('button')) return; // don't open modal if clicking a button
                    const id = parseInt(tr.dataset.id);
                    const booking = allBookings.find(b => b.id === id);
                    if (booking) showDetailModal(booking);
                });
            });
        }

        function showDetailModal(b) {
            const content = `
                <div class="modal-header">
                    <h3>Booking #${b.id}</h3>
                    <button class="modal-close" onclick="App.closeModal()">×</button>
                </div>
                <div class="modal-body">
                    <div style="text-align:center; margin-bottom:16px;">
                        <img src="${b.image_path || '/static/images/rooms/discussion_room.svg'}" alt="Room" style="width:140px;height:100px;object-fit:contain;background:var(--bg-800);border-radius:8px;padding:8px;margin:0 auto;">
                    </div>
                    <div class="detail-grid">
                        <div class="detail-item"><div class="detail-label">Name</div><div class="detail-value">${escapeHtml(b.name)}</div></div>
                        <div class="detail-item"><div class="detail-label">Department</div><div class="detail-value">${escapeHtml(b.department)}</div></div>
                        <div class="detail-item"><div class="detail-label">Email</div><div class="detail-value">${escapeHtml(b.email)}</div></div>
                        <div class="detail-item"><div class="detail-label">Phone</div><div class="detail-value">${escapeHtml(b.phone)}</div></div>
                        <div class="detail-item"><div class="detail-label">Learning Centre</div><div class="detail-value">${escapeHtml(b.lc_name)}</div></div>
                        <div class="detail-item"><div class="detail-label">Room</div><div class="detail-value">${escapeHtml(b.room_name)} (${escapeHtml(b.room_type)})</div></div>
                        <div class="detail-item"><div class="detail-label">Date</div><div class="detail-value">${formatDate(b.booking_date)}</div></div>
                        <div class="detail-item"><div class="detail-label">Time</div><div class="detail-value">${formatTime(b.start_time)} – ${formatTime(b.end_time)}</div></div>
                        <div class="detail-item"><div class="detail-label">Status</div><div class="detail-value"><span class="badge badge-${b.status}">${b.status}</span></div></div>
                        <div class="detail-item"><div class="detail-label">Purpose</div><div class="detail-value">${escapeHtml(b.purpose || '—')}</div></div>
                    </div>
                </div>
                <div class="modal-footer">
                    ${b.status === 'pending' ? `
                        <button class="btn btn-success btn-sm" onclick="App.Admin.approve(${b.id}); App.closeModal();">Approve</button>
                        <button class="btn btn-danger btn-sm" onclick="App.Admin.reject(${b.id}); App.closeModal();">Reject</button>
                    ` : ''}
                    <button class="btn btn-outline btn-sm" onclick="App.closeModal()">Close</button>
                </div>
            `;
            openModal(content);
        }

        async function approve(id) {
            try {
                await apiFetch(`/api/bookings/${id}/status`, {
                    method: 'PUT',
                    body: JSON.stringify({ status: 'approved' })
                });
                showToast('Booking approved.', 'success');
                await fetchBookings();
            } catch (err) {
                showToast(err.message, 'error');
            }
        }

        async function reject(id) {
            try {
                await apiFetch(`/api/bookings/${id}/status`, {
                    method: 'PUT',
                    body: JSON.stringify({ status: 'rejected' })
                });
                showToast('Booking rejected.', 'success');
                await fetchBookings();
            } catch (err) {
                showToast(err.message, 'error');
            }
        }

        async function deleteBooking(id) {
            if (!confirm('Are you sure you want to delete this booking?')) return;
            try {
                await apiFetch(`/api/bookings/${id}`, { method: 'DELETE' });
                showToast('Booking deleted.', 'success');
                await fetchBookings();
            } catch (err) {
                showToast(err.message, 'error');
            }
        }

        function bindFilters() {
            const searchBtn = $('#filter-search-btn');
            const clearBtn = $('#filter-clear-btn');
            if (searchBtn) searchBtn.addEventListener('click', fetchBookings);
            if (clearBtn) clearBtn.addEventListener('click', () => {
                const lc = $('#filter-lc'); if (lc) lc.value = '';
                const status = $('#filter-status'); if (status) status.value = '';
                const dateFrom = $('#filter-date-from'); if (dateFrom) dateFrom.value = '';
                const dateTo = $('#filter-date-to'); if (dateTo) dateTo.value = '';
                const dept = $('#filter-department'); if (dept) dept.value = '';
                fetchBookings();
            });
        }

        function bindTable() {
            // any future global table events
        }

        return { init, approve, reject, deleteBooking };
    })();

    // ====================================================================
    //  DASHBOARD PAGE — Analytics
    // ====================================================================
    const DashboardPage = (() => {
        let chartInstances = {};

        async function init() {
            await loadFilters();
            bindFilters();
            await fetchAnalytics();
        }

        async function loadFilters() {
            try {
                const centres = await apiFetch('/api/learning-centres');
                const select = $('#filter-lc');
                if (!select) return;
                select.innerHTML = '<option value="">All Learning Centres</option>';
                centres.forEach(lc => {
                    select.innerHTML += `<option value="${lc.id}">${escapeHtml(lc.lc_name)}</option>`;
                });
            } catch (err) {
                showToast(err.message, 'error');
            }
        }

        async function fetchAnalytics() {
            try {
                const data = await apiFetch('/api/analytics');
                renderStats(data);
                renderCharts(data);
            } catch (err) {
                showToast(err.message, 'error');
            }
        }

        function renderStats(data) {
            const byStatus = data.by_status || {};
            const setVal = (id, val) => {
                const el = $(`#${id}`);
                if (el) el.textContent = val;
            };
            setVal('stat-total',   data.total_bookings || 0);
            setVal('stat-approved', byStatus.approved || 0);
            setVal('stat-rejected', byStatus.rejected || 0);
            setVal('stat-pending',  byStatus.pending  || 0);
        }

        function renderCharts(data) {
            // Destroy existing charts
            Object.values(chartInstances).forEach(c => c.destroy());
            chartInstances = {};

            const chartColors = [
                '#2979ff', '#1a3a8a', '#e53e3e', '#d69e2e', '#718096',
                '#448aff', '#2962ff', '#fc8181', '#f6e05e', '#a0aec0',
                '#1565c0', '#0d1f5c', '#c53030', '#b7791f', '#4a5568',
            ];

            // ─── Bookings by Department (Doughnut) ──────────────────────
            const deptData = data.by_department || [];
            if ($('#chart-department')) {
                chartInstances.department = new Chart($('#chart-department'), {
                    type: 'doughnut',
                    data: {
                        labels: deptData.map(d => d.department),
                        datasets: [{
                            data: deptData.map(d => d.count),
                            backgroundColor: chartColors,
                            borderWidth: 0,
                            hoverOffset: 6,
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                position: 'right',
                                labels: { color: '#a0aec0', font: { size: 12 }, padding: 12 }
                            }
                        },
                        cutout: '55%',
                    }
                });
            }

            // ─── Bookings Over Time (Line) ─────────────────────────────
            const timeData = data.over_time || [];
            if ($('#chart-over-time')) {
                chartInstances.overTime = new Chart($('#chart-over-time'), {
                    type: 'line',
                    data: {
                        labels: timeData.map(d => formatDate(d.booking_date)),
                        datasets: [{
                            label: 'Bookings',
                            data: timeData.map(d => d.count),
                            borderColor: '#2979ff',
                            backgroundColor: 'rgba(41,121,255,.1)',
                            fill: true,
                            tension: 0.4,
                            pointBackgroundColor: '#2979ff',
                            pointRadius: 4,
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { labels: { color: '#a0aec0' } }
                        },
                        scales: {
                            x: { ticks: { color: '#718096', maxRotation: 45 }, grid: { color: 'rgba(45,55,68,.5)' } },
                            y: { ticks: { color: '#718096' }, grid: { color: 'rgba(45,55,68,.5)' }, beginAtZero: true },
                        }
                    }
                });
            }

            // ─── Bookings by Learning Centre (Horizontal Bar) ──────────
            const lcData = data.by_lc || [];
            if ($('#chart-by-lc')) {
                chartInstances.byLc = new Chart($('#chart-by-lc'), {
                    type: 'bar',
                    data: {
                        labels: lcData.map(d => d.lc_name),
                        datasets: [{
                            label: 'Bookings',
                            data: lcData.map(d => d.count),
                            backgroundColor: '#1a3a8a',
                            borderRadius: 4,
                        }]
                    },
                    options: {
                        indexAxis: 'y',
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false }
                        },
                        scales: {
                            x: { ticks: { color: '#718096' }, grid: { color: 'rgba(45,55,68,.5)' }, beginAtZero: true },
                            y: { ticks: { color: '#a0aec0', font: { size: 11 } }, grid: { display: false } },
                        }
                    }
                });
            }

            // ─── Room Utilization (Bar) ────────────────────────────────
            const roomData = data.by_room || [];
            if ($('#chart-room-util')) {
                chartInstances.roomUtil = new Chart($('#chart-room-util'), {
                    type: 'bar',
                    data: {
                        labels: roomData.map(d => d.room_name),
                        datasets: [{
                            label: 'Bookings',
                            data: roomData.map(d => d.count),
                            backgroundColor: '#2979ff',
                            borderRadius: 4,
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false }
                        },
                        scales: {
                            x: { ticks: { color: '#718096', maxRotation: 45 }, grid: { display: false } },
                            y: { ticks: { color: '#718096' }, grid: { color: 'rgba(45,55,68,.5)' }, beginAtZero: true },
                        }
                    }
                });
            }

            // ─── Peak Booking Hours (Bar) ──────────────────────────────
            const peakData = data.peak_hours || [];
            if ($('#chart-peak-hours')) {
                // Sort by time for a nice bar chart
                const sorted = peakData.sort((a, b) => a.start_time.localeCompare(b.start_time));
                chartInstances.peakHours = new Chart($('#chart-peak-hours'), {
                    type: 'bar',
                    data: {
                        labels: sorted.map(d => d.start_time),
                        datasets: [{
                            label: 'Bookings',
                            data: sorted.map(d => d.count),
                            backgroundColor: '#d69e2e',
                            borderRadius: 4,
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false }
                        },
                        scales: {
                            x: { ticks: { color: '#718096' }, grid: { display: false } },
                            y: { ticks: { color: '#718096' }, grid: { color: 'rgba(45,55,68,.5)' }, beginAtZero: true },
                        }
                    }
                });
            }
        }

        function bindFilters() {
            const applyBtn = $('#filter-apply-btn');
            const clearBtn = $('#filter-clear-btn');
            if (applyBtn) applyBtn.addEventListener('click', fetchAnalytics);
            if (clearBtn) clearBtn.addEventListener('click', () => {
                const lc = $('#filter-lc'); if (lc) lc.value = '';
                const dateFrom = $('#filter-date-from'); if (dateFrom) dateFrom.value = '';
                const dateTo = $('#filter-date-to'); if (dateTo) dateTo.value = '';
                fetchAnalytics();
            });
        }

        return { init };
    })();

    // ====================================================================
    //  Page Detection & Init
    // ====================================================================
    function init() {
        const page = $('body')?.dataset?.page;
        if (page === 'index')    IndexPage.init();
        if (page === 'admin')    AdminPage.init();
        if (page === 'dashboard') DashboardPage.init();
    }

    // Auto-init on DOMContentLoaded
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    // Expose for onclick handlers in templates
    return { closeModal, Admin: AdminPage };
})();

// Global shorthand for template onclick
window.App = App;