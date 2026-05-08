const API_URL = 'http://127.0.0.1:8000/api';

// Navigation
document.querySelectorAll('.nav-item').forEach(item => {
    item.addEventListener('click', function() {
        document.querySelectorAll('.nav-item').forEach(nav => nav.classList.remove('active'));
        this.classList.add('active');
        const page = this.getAttribute('data-page');
        document.getElementById('pageTitle').textContent = getPageTitle(page);
        document.getElementById('pageSubtitle').textContent = getPageSubtitle(page);
        loadPage(page);
        
        if (window.innerWidth <= 1024) {
            document.querySelector('.sidebar').classList.remove('mobile-open');
        }
    });
});

function getPageTitle(page) {
    const titles = {
        dashboard: 'Dashboard',
        groups: 'Chama Groups',
        members: 'Member Management',
        contributions: 'Contributions',
        loans: 'Loan Portfolio',
        predict: 'AI Risk Predictor'
    };
    return titles[page] || 'Dashboard';
}

function getPageSubtitle(page) {
    const subtitles = {
        dashboard: 'Welcome back, here\'s what\'s happening with your Chamas today.',
        groups: 'Manage and monitor all your Chama investment groups',
        members: 'View and manage member profiles across all groups',
        contributions: 'Track contributions, payments, and financial history',
        loans: 'Monitor loan applications, approvals, and repayments',
        predict: 'AI-powered loan default risk prediction engine'
    };
    return subtitles[page] || 'Manage your Chama operations';
}

function loadPage(page) {
    const contentDiv = document.getElementById('pageContent');
    
    switch(page) {
        case 'dashboard':
            loadPremiumDashboard(contentDiv);
            break;
        case 'groups':
            loadPremiumGroups(contentDiv);
            break;
        case 'members':
            loadPremiumMembers(contentDiv);
            break;
        case 'contributions':
            loadPremiumContributions(contentDiv);
            break;
        case 'loans':
            loadPremiumLoans(contentDiv);
            break;
        case 'predict':
            loadPremiumPredictor(contentDiv);
            break;
        default:
            loadPremiumDashboard(contentDiv);
    }
}

async function loadPremiumDashboard(container) {
    container.innerHTML = '<div class="loader-wrapper"><div class="premium-loader"><div class="loader-spinner"></div><div class="loader-text">Loading dashboard...</div></div></div>';
    
    try {
        const stats = await fetch(`${API_URL}/dashboard-stats/`).then(r => r.json());
        const payments = await fetch(`${API_URL}/pending-payments-count/`).then(r => r.json());
        
        container.innerHTML = `
            <div class="fade-up">
                <!-- Stats Row -->
                <div class="row g-4 mb-4">
                    <div class="col-xl-3 col-md-6" data-aos="fade-up" data-aos-delay="100">
                        <div class="gradient-card">
                            <div class="stat-icon"><i class="fas fa-users"></i></div>
                            <div class="stat-value">${stats.total_members}</div>
                            <div class="stat-label">Total Members</div>
                            <div class="stat-trend"><i class="fas fa-chart-line"></i> +12% this month</div>
                        </div>
                    </div>
                    <div class="col-xl-3 col-md-6" data-aos="fade-up" data-aos-delay="200">
                        <div class="stat-card">
                            <div class="stat-icon"><i class="fas fa-handshake"></i></div>
                            <div class="stat-value">${stats.total_groups}</div>
                            <div class="stat-label">Active Chamas</div>
                            <div class="stat-trend"><i class="fas fa-plus-circle"></i> 2 new this week</div>
                        </div>
                    </div>
                    <div class="col-xl-3 col-md-6" data-aos="fade-up" data-aos-delay="300">
                        <div class="stat-card">
                            <div class="stat-icon"><i class="fas fa-coins"></i></div>
                            <div class="stat-value">KSh ${(stats.total_contributions_amount / 1000).toFixed(0)}K</div>
                            <div class="stat-label">Total Contributions</div>
                            <div class="stat-trend"><i class="fas fa-chart-line"></i> +23% vs last month</div>
                        </div>
                    </div>
                    <div class="col-xl-3 col-md-6" data-aos="fade-up" data-aos-delay="400">
                        <div class="stat-card">
                            <div class="stat-icon"><i class="fas fa-clock"></i></div>
                            <div class="stat-value">${payments.pending_count}</div>
                            <div class="stat-label">Pending Payments</div>
                            <div class="stat-trend text-warning"><i class="fas fa-exclamation-triangle"></i> Needs attention</div>
                        </div>
                    </div>
                </div>
                
                <!-- Charts Row -->
                <div class="row g-4 mb-4">
                    <div class="col-xl-8" data-aos="fade-right" data-aos-delay="500">
                        <div class="chart-container">
                            <div class="chart-title">
                                <span><i class="fas fa-chart-line" style="color: var(--primary);"></i> Revenue Overview</span>
                                <span class="badge bg-light text-dark">Last 12 months</span>
                            </div>
                            <div id="revenueChart"></div>
                        </div>
                    </div>
                    <div class="col-xl-4" data-aos="fade-left" data-aos-delay="500">
                        <div class="chart-container">
                            <div class="chart-title">
                                <span><i class="fas fa-chart-pie" style="color: var(--primary);"></i> Loan Distribution</span>
                            </div>
                            <div id="loanDonutChart"></div>
                        </div>
                    </div>
                </div>
                
                <!-- Quick Actions & Alerts -->
                <div class="row g-4">
                    <div class="col-md-6" data-aos="fade-up" data-aos-delay="600">
                        <div class="form-premium">
                            <h6 class="mb-3"><i class="fas fa-bell"></i> Payment Alerts</h6>
                            <div class="alert alert-warning d-flex align-items-center">
                                <i class="fas fa-hourglass-half me-2"></i>
                                <div><strong>${payments.pending_count}</strong> pending payments need collection</div>
                            </div>
                            <div class="alert alert-danger d-flex align-items-center">
                                <i class="fas fa-exclamation-circle me-2"></i>
                                <div><strong>${payments.late_count}</strong> members have late payments</div>
                            </div>
                            <div class="alert alert-info d-flex align-items-center">
                                <i class="fas fa-chart-line me-2"></i>
                                <div>Collection rate: <strong>${((stats.total_contributions / (stats.total_contributions + payments.pending_count)) * 100 || 0).toFixed(1)}%</strong></div>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-6" data-aos="fade-up" data-aos-delay="700">
                        <div class="form-premium">
                            <h6 class="mb-3"><i class="fas fa-rocket"></i> Quick Actions</h6>
                            <button class="btn-premium w-100 mb-2" onclick="document.querySelector('[data-page=\'predict\']').click()">
                                <i class="fas fa-microchip"></i> Run AI Risk Analysis
                            </button>
                            <button class="btn-outline-premium w-100 mb-2" onclick="document.querySelector('[data-page=\'groups\']').click()">
                                <i class="fas fa-plus"></i> Create New Chama
                            </button>
                            <button class="btn-outline-premium w-100" onclick="document.querySelector('[data-page=\'members\']').click()">
                                <i class="fas fa-user-plus"></i> Add New Member
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // Render ApexCharts
        renderRevenueChart();
        renderLoanDonutChart(stats);
        
    } catch(error) {
        container.innerHTML = '<div class="alert alert-danger text-center">Unable to load dashboard. Please check server connection.</div>';
    }
}

function renderRevenueChart() {
    const options = {
        series: [{
            name: 'Contributions',
            data: [12500, 18900, 15200, 25800, 22400, 31200, 35800, 40200, 45800, 48500, 52800, 58900]
        }],
        chart: {
            type: 'area',
            height: 350,
            toolbar: { show: false },
            background: 'transparent',
            fontFamily: 'Plus Jakarta Sans',
            animations: { enabled: true, easing: 'easeinout', speed: 800 }
        },
        dataLabels: { enabled: false },
        stroke: { curve: 'smooth', width: 3, colors: ['#7c3aed'] },
        fill: {
            type: 'gradient',
            gradient: {
                shadeIntensity: 1,
                opacityFrom: 0.7,
                opacityTo: 0.2,
                stops: [0, 90, 100],
                colorStops: [
                    { offset: 0, color: '#7c3aed', opacity: 0.5 },
                    { offset: 100, color: '#ec4899', opacity: 0.1 }
                ]
            }
        },
        grid: { borderColor: '#e2e8f0', strokeDashArray: 5 },
        xaxis: {
            categories: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
            labels: { style: { colors: '#64748b', fontFamily: 'Plus Jakarta Sans' } }
        },
        yaxis: {
            labels: { formatter: (val) => 'KSh ' + (val / 1000).toFixed(0) + 'K' },
            title: { text: 'Amount (KSh)', style: { color: '#64748b' } }
        },
        tooltip: { theme: 'dark', y: { formatter: (val) => 'KSh ' + val.toLocaleString() } }
    };
    
    const chart = new ApexCharts(document.querySelector("#revenueChart"), options);
    chart.render();
}

function renderLoanDonutChart(stats) {
    const options = {
        series: [stats.pending_loans, stats.approved_loans, stats.total_loans - stats.pending_loans - stats.approved_loans],
        chart: { type: 'donut', height: 280, fontFamily: 'Plus Jakarta Sans' },
        labels: ['Pending', 'Approved', 'Repaid'],
        colors: ['#f59e0b', '#10b981', '#3b82f6'],
        legend: { position: 'bottom', labels: { colors: '#475569' } },
        dataLabels: { enabled: true, style: { fontSize: '12px', fontFamily: 'Plus Jakarta Sans' } },
        plotOptions: {
            pie: {
                donut: { size: '65%', labels: { show: true, total: { show: true, label: 'Total Loans', formatter: () => stats.total_loans } } }
            }
        },
        responsive: [{ breakpoint: 480, options: { chart: { width: 300 }, legend: { position: 'bottom' } } }]
    };
    
    const chart = new ApexCharts(document.querySelector("#loanDonutChart"), options);
    chart.render();
}

// Premium Groups Page
async function loadPremiumGroups(container) {
    container.innerHTML = `
        <div class="fade-up">
            <div class="row g-4">
                <div class="col-lg-8" data-aos="fade-right">
                    <div class="table-wrapper">
                        <div style="padding: 20px 24px; border-bottom: 1px solid var(--gray-100);">
                            <h6 class="mb-0"><i class="fas fa-users"></i> Active Chama Groups</h6>
                        </div>
                        <div id="groupsList">Loading...</div>
                    </div>
                </div>
                <div class="col-lg-4" data-aos="fade-left">
                    <div class="form-premium">
                        <h6 class="mb-3"><i class="fas fa-plus-circle"></i> Create New Chama</h6>
                        <form id="groupForm">
                            <div class="mb-3">
                                <label class="form-label">Group Name</label>
                                <input type="text" class="form-control" id="groupName" required placeholder="e.g., Premier Investment Chama">
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Contribution Amount (KSh)</label>
                                <input type="number" class="form-control" id="contributionAmount" required placeholder="5000">
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Description</label>
                                <textarea class="form-control" id="groupDescription" rows="3" placeholder="Optional description..."></textarea>
                            </div>
                            <button type="submit" class="btn-premium w-100">
                                <i class="fas fa-check"></i> Create Group
                            </button>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    await refreshGroupsList();
    
    document.getElementById('groupForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        await fetch(`${API_URL}/groups/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                name: document.getElementById('groupName').value,
                contribution_amount: document.getElementById('contributionAmount').value,
                description: document.getElementById('groupDescription').value,
                admin_id: 1
            })
        });
        await refreshGroupsList();
        e.target.reset();
    });
}

async function refreshGroupsList() {
    const response = await fetch(`${API_URL}/groups/`);
    const data = await response.json();
    const groupsList = document.getElementById('groupsList');
    
    if (data.groups && data.groups.length > 0) {
        groupsList.innerHTML = `
            <div class="table-responsive">
                <table class="table table-custom">
                    <thead>
                        <tr><th>Group Name</th><th>Contribution</th><th>Members</th><th>Created</th><th></th></tr>
                    </thead>
                    <tbody>
                        ${data.groups.map(g => `
                            <tr>
                                <td><strong>${g.name}</strong><br><small class="text-muted">${g.description || 'No description'}</small></td>
                                <td><span class="badge-custom badge-info">KSh ${parseInt(g.contribution_amount).toLocaleString()}</span></td>
                                <td><i class="fas fa-users"></i> ${g.members_count}</td>
                                <td>${new Date(g.created_at).toLocaleDateString()}</td>
                                <td><button class="btn btn-sm btn-outline-primary rounded-pill">Manage</button></td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
        `;
    } else {
        groupsList.innerHTML = '<div class="text-center p-5"><i class="fas fa-inbox fa-3x text-muted mb-3"></i><p>No groups yet. Create your first Chama!</p></div>';
    }
}

// Premium Predictor
function loadPremiumPredictor(container) {
    container.innerHTML = `
        <div class="fade-up">
            <div class="row g-4">
                <div class="col-lg-5" data-aos="fade-right">
                    <div class="form-premium">
                        <div class="text-center mb-4">
                            <div class="stat-icon mx-auto" style="width: 60px; height: 60px;">
                                <i class="fas fa-microchip fa-2x"></i>
                            </div>
                            <h5 class="mt-3">AI Loan Risk Predictor</h5>
                            <p class="text-muted small">Powered by Machine Learning - Random Forest Classifier</p>
                        </div>
                        <form id="predictForm">
                            <div class="mb-3">
                                <label class="form-label">Contribution History</label>
                                <select class="form-control" id="contributionHistory">
                                    <option value="good">Excellent - Always on time</option>
                                    <option value="average">Average - Occasionally late</option>
                                    <option value="poor">Poor - Frequently late</option>
                                </select>
                            </div>
                            <div class="row">
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">Months Active</label>
                                    <input type="number" class="form-control" id="monthsActive" value="12">
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">Previous Loans</label>
                                    <input type="number" class="form-control" id="previousLoans" value="2">
                                </div>
                            </div>
                            <div class="row">
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">Late Payments</label>
                                    <input type="number" class="form-control" id="latePayments" value="1">
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">Loan Amount (KSh)</label>
                                    <input type="number" class="form-control" id="loanAmount" value="50000">
                                </div>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Monthly Income (KSh)</label>
                                <input type="number" class="form-control" id="monthlyIncome" value="50000">
                            </div>
                            <button type="submit" class="btn-premium w-100">
                                <i class="fas fa-chart-line"></i> Analyze Risk
                            </button>
                        </form>
                    </div>
                </div>
                <div class="col-lg-7" data-aos="fade-left">
                    <div class="form-premium" id="predictionResult" style="min-height: 500px;">
                        <div class="text-center py-5">
                            <i class="fas fa-robot fa-4x text-muted mb-3"></i>
                            <p>Enter loan details to see AI-powered risk analysis</p>
                            <small class="text-muted">Our ML model analyzes multiple factors to predict default probability</small>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    document.getElementById('predictForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        const resultDiv = document.getElementById('predictionResult');
        resultDiv.innerHTML = '<div class="text-center p-5"><div class="loader-spinner mx-auto"></div><p class="mt-3">Analyzing with AI...</p></div>';
        
        const response = await fetch(`${API_URL}/predict-risk/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                contribution_history: document.getElementById('contributionHistory').value,
                months_active: parseInt(document.getElementById('monthsActive').value),
                previous_loans: parseInt(document.getElementById('previousLoans').value),
                late_payments: parseInt(document.getElementById('latePayments').value),
                loan_amount: parseFloat(document.getElementById('loanAmount').value),
                monthly_income: parseFloat(document.getElementById('monthlyIncome').value),
                group_size: 10
            })
        });
        const result = await response.json();
        
        const riskClass = result.risk_level === 'low' ? 'risk-low' : (result.risk_level === 'medium' ? 'risk-medium' : 'risk-high');
        const riskIcon = result.risk_level === 'low' ? 'fa-check-circle' : (result.risk_level === 'medium' ? 'fa-exclamation-triangle' : 'fa-times-circle');
        
        resultDiv.innerHTML = `
            <div class="text-center">
                <div class="mb-4">
                    <div class="position-relative d-inline-block">
                        <canvas id="riskGauge" width="200" height="200"></canvas>
                        <div class="position-absolute top-50 start-50 translate-middle text-center">
                            <div class="fs-1 fw-bold" style="color: ${result.risk_score > 70 ? '#ef4444' : (result.risk_score > 30 ? '#f59e0b' : '#10b981')}">${result.risk_score}%</div>
                            <div class="small text-muted">Risk Score</div>
                        </div>
                    </div>
                </div>
                <div class="mb-3">
                    <span class="${riskClass} fs-6 px-4 py-2"><i class="${riskIcon} me-2"></i> ${result.risk_level.toUpperCase()} RISK</span>
                </div>
                <div class="alert ${result.risk_level === 'low' ? 'alert-success' : (result.risk_level === 'medium' ? 'alert-warning' : 'alert-danger')}">
                    <strong>AI Decision:</strong> ${result.decision}<br>
                    <strong>Confidence Level:</strong> ${(result.confidence * 100).toFixed(1)}%<br>
                    <small class="text-muted mt-2 d-block">Based on Random Forest classification model</small>
                </div>
                <div class="progress mt-3" style="height: 10px; border-radius: 10px;">
                    <div class="progress-bar ${result.risk_level === 'low' ? 'bg-success' : (result.risk_level === 'medium' ? 'bg-warning' : 'bg-danger')}" 
                         style="width: ${result.risk_score}%; border-radius: 10px;"></div>
                </div>
            </div>
        `;
        
        // Draw risk gauge (simple canvas)
        const canvas = document.getElementById('riskGauge');
        if (canvas) {
            const ctx = canvas.getContext('2d');
            const angle = (result.risk_score / 100) * Math.PI * 2;
            ctx.clearRect(0, 0, 200, 200);
            ctx.beginPath();
            ctx.arc(100, 100, 80, 0, Math.PI * 2);
            ctx.strokeStyle = '#e2e8f0';
            ctx.lineWidth = 15;
            ctx.stroke();
            ctx.beginPath();
            ctx.arc(100, 100, 80, 0, angle);
            ctx.strokeStyle = result.risk_level === 'low' ? '#10b981' : (result.risk_level === 'medium' ? '#f59e0b' : '#ef4444');
            ctx.stroke();
        }
    });
}

// Simplified versions for members, contributions, loans
async function loadPremiumMembers(container) {
    container.innerHTML = '<div class="loader-wrapper"><div class="premium-loader"><div class="loader-spinner"></div></div></div>';
    const response = await fetch(`${API_URL}/members/`);
    const data = await response.json();
    container.innerHTML = `
        <div class="fade-up">
            <div class="table-wrapper">
                <div style="padding: 20px 24px; border-bottom: 1px solid var(--gray-100);">
                    <h6 class="mb-0"><i class="fas fa-users"></i> All Members</h6>
                </div>
                <div class="table-responsive">
                    <table class="table table-custom">
                        <thead><tr><th>Member</th><th>Contact</th><th>Occupation</th><th>Income</th><th>Joined</th></tr></thead>
                        <tbody>
                            ${data.members && data.members.length > 0 ? data.members.map(m => `
                                <tr>
                                    <td><strong>${m.full_name || m.username}</strong></td>
                                    <td><i class="fas fa-phone"></i> ${m.phone}</td>
                                    <td>${m.occupation || '-'}</td>
                                    <td><span class="badge-custom badge-success">KSh ${parseInt(m.monthly_income).toLocaleString()}</span></td>
                                    <td>${new Date(m.joined_date).toLocaleDateString()}</td>
                                </tr>
                            `).join('') : '<tr><td colspan="5" class="text-center">No members yet</td></tr>'}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    `;
}

async function loadPremiumContributions(container) {
    container.innerHTML = '<div class="loader-wrapper"><div class="premium-loader"><div class="loader-spinner"></div></div></div>';
    const response = await fetch(`${API_URL}/contributions/`);
    const data = await response.json();
    container.innerHTML = `
        <div class="fade-up">
            <div class="table-wrapper">
                <div style="padding: 20px 24px; border-bottom: 1px solid var(--gray-100);">
                    <h6 class="mb-0"><i class="fas fa-history"></i> Contribution History</h6>
                </div>
                <div class="table-responsive">
                    <table class="table table-custom">
                        <thead><tr><th>Member</th><th>Group</th><th>Amount</th><th>Status</th><th>Due Date</th></tr></thead>
                        <tbody>
                            ${data.contributions && data.contributions.length > 0 ? data.contributions.map(c => `
                                <tr>
                                    <td>${c.member_name}</td>
                                    <td>${c.group_name}</td>
                                    <td>KSh ${parseInt(c.amount).toLocaleString()}</td>
                                    <td>${c.status === 'paid' ? '<span class="badge-custom badge-success">Paid</span>' : '<span class="badge-custom badge-warning">Pending</span>'}</td>
                                    <td>${new Date(c.due_date).toLocaleDateString()}</td>
                                </tr>
                            `).join('') : '<tr><td colspan="5" class="text-center">No contributions yet</td></tr>'}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    `;
}

async function loadPremiumLoans(container) {
    container.innerHTML = '<div class="loader-wrapper"><div class="premium-loader"><div class="loader-spinner"></div></div></div>';
    const response = await fetch(`${API_URL}/loans/`);
    const data = await response.json();
    container.innerHTML = `
        <div class="fade-up">
            <div class="table-wrapper">
                <div style="padding: 20px 24px; border-bottom: 1px solid var(--gray-100);">
                    <h6 class="mb-0"><i class="fas fa-hand-holding-usd"></i> Loan Applications</h6>
                </div>
                <div class="table-responsive">
                    <table class="table table-custom">
                        <thead><tr><th>Member</th><th>Amount</th><th>Risk Score</th><th>AI Decision</th><th>Status</th></tr></thead>
                        <tbody>
                            ${data.loans && data.loans.length > 0 ? data.loans.map(l => `
                                <tr>
                                    <td>${l.member_name}</td>
                                    <td>KSh ${parseInt(l.amount).toLocaleString()}</td>
                                    <td>${l.risk_score ? l.risk_score + '%' : 'Pending'}</td>
                                    <td><span class="risk-${l.ml_decision}">${(l.ml_decision || 'pending').toUpperCase()}</span></td>
                                    <td>${l.status === 'pending' ? '<span class="badge-custom badge-warning">Pending</span>' : (l.status === 'approved' ? '<span class="badge-custom badge-success">Approved</span>' : '<span class="badge-custom badge-info">Repaid</span>')}</td>
                                </tr>
                            `).join('') : '<tr><td colspan="5" class="text-center">No loan applications yet</td></tr>'}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    `;
}

// Load initial page
loadPage('dashboard');