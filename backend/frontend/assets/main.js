
const API_ROOT = ''  // when served from the same origin, empty is fine.

// Global state
let charts = {};
let realtimeData = {};
let expandedCards = new Set();

document.addEventListener('DOMContentLoaded', () => {
  setupNav();
  setupThemeToggle();
  setupMobileMenu();
  setupAIOptimization();
  loadSection('dashboard');
  initRealtime();
  startDataRefresh();
});

// Theme toggle functionality
function setupThemeToggle() {
  const themeToggle = document.getElementById('themeToggle');
  const isDark = localStorage.getItem('theme') === 'dark';
  
  if (isDark) {
    document.body.classList.add('dark-theme');
    themeToggle.innerHTML = '<i class="fas fa-sun"></i>';
  }
  
  themeToggle.addEventListener('click', () => {
    document.body.classList.toggle('dark-theme');
    const isDarkNow = document.body.classList.contains('dark-theme');
    localStorage.setItem('theme', isDarkNow ? 'dark' : 'light');
    themeToggle.innerHTML = isDarkNow ? '<i class="fas fa-sun"></i>' : '<i class="fas fa-moon"></i>';
  });
}

// Mobile menu functionality
function setupMobileMenu() {
  const hamburger = document.getElementById('hamburger');
  const sidebar = document.getElementById('sidebar');
  
  hamburger.addEventListener('click', () => {
    sidebar.classList.toggle('open');
  });
  
  // Close sidebar when clicking outside on mobile
  document.addEventListener('click', (e) => {
    if (window.innerWidth <= 768 && !sidebar.contains(e.target) && !hamburger.contains(e.target)) {
      sidebar.classList.remove('open');
    }
  });
}

// AI Optimization functionality
function setupAIOptimization() {
  const runOptimizationBtn = document.getElementById('runOptimization');
  
  if (runOptimizationBtn) {
    runOptimizationBtn.addEventListener('click', runAIOptimization);
  }
}

async function runAIOptimization() {
  const runBtn = document.getElementById('runOptimization');
  const statusDiv = document.getElementById('optimizationStatus');
  const statusContent = document.getElementById('statusContent');
  const resultsDiv = document.getElementById('optimizationResults');
  
  try {
    // Show loading state with animation
    runBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Running AI Optimization...';
    runBtn.disabled = true;
    runBtn.style.background = 'rgba(76, 175, 80, 0.3)';
    
    statusDiv.style.display = 'block';
    statusContent.innerHTML = `
      <div style="color: #4CAF50; margin-bottom: 16px;">
        <i class="fas fa-spinner fa-spin"></i> AI models are training on your datasets...
      </div>
      <div style="background: rgba(255,255,255,0.1); padding: 12px; border-radius: 8px; margin-bottom: 12px;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
          <span>Loading Passenger Data...</span>
          <span style="color: #4CAF50;"><i class="fas fa-check"></i></span>
        </div>
        <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
          <span>Training ML Models...</span>
          <span style="color: #f39c12;"><i class="fas fa-spinner fa-spin"></i></span>
        </div>
        <div style="display: flex; justify-content: space-between;">
          <span>Generating Recommendations...</span>
          <span style="color: #666;"><i class="fas fa-clock"></i></span>
        </div>
      </div>
    `;
    
    // Simulate AI processing with visual updates
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    statusContent.innerHTML = `
      <div style="color: #4CAF50; margin-bottom: 16px;">
        <i class="fas fa-spinner fa-spin"></i> AI models are training on your datasets...
      </div>
      <div style="background: rgba(255,255,255,0.1); padding: 12px; border-radius: 8px; margin-bottom: 12px;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
          <span>Loading Passenger Data...</span>
          <span style="color: #4CAF50;"><i class="fas fa-check"></i></span>
        </div>
        <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
          <span>Training ML Models...</span>
          <span style="color: #4CAF50;"><i class="fas fa-check"></i></span>
        </div>
        <div style="display: flex; justify-content: space-between;">
          <span>Generating Recommendations...</span>
          <span style="color: #f39c12;"><i class="fas fa-spinner fa-spin"></i></span>
        </div>
      </div>
    `;
    
    await new Promise(resolve => setTimeout(resolve, 1500));
    
    // Call the optimization API
    const response = await fetch(`${API_ROOT}/api/optimization/run`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      }
    });
    
    if (!response.ok) {
      throw new Error('Optimization failed');
    }
    
    const result = await response.json();
    
    // Show success status with enhanced visuals
    statusContent.innerHTML = `
      <div style="color: #4CAF50; margin-bottom: 16px; font-size: 1.1rem;">
        <i class="fas fa-check-circle"></i> AI Optimization Completed Successfully!
      </div>
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; font-size: 0.9rem;">
        <div style="background: rgba(76, 175, 80, 0.2); padding: 8px; border-radius: 6px;">
          <strong>Overall Accuracy:</strong><br>${result.results.performance_metrics.overall_accuracy}
        </div>
        <div style="background: rgba(52, 152, 219, 0.2); padding: 8px; border-radius: 6px;">
          <strong>Models Trained:</strong><br>${result.results.performance_metrics.models_trained}
        </div>
        <div style="background: rgba(155, 89, 182, 0.2); padding: 8px; border-radius: 6px;">
          <strong>Data Points:</strong><br>${result.results.performance_metrics.data_points_processed.toLocaleString()}
        </div>
        <div style="background: rgba(241, 196, 15, 0.2); padding: 8px; border-radius: 6px;">
          <strong>Last Run:</strong><br>${new Date(result.results.last_run).toLocaleString()}
        </div>
      </div>
    `;
    
    // Show recommendations with enhanced styling
    resultsDiv.style.display = 'block';
    const recommendationsList = document.getElementById('recommendationsList');
    recommendationsList.innerHTML = '';
    
    result.results.recommendations.forEach((rec, index) => {
      setTimeout(() => {
        const recDiv = document.createElement('div');
        recDiv.style.cssText = 'background: rgba(255,255,255,0.1); padding: 16px; border-radius: 12px; margin-bottom: 12px; border-left: 4px solid #4CAF50; animation: slideIn 0.5s ease-out;';
        
        const priorityColor = rec.priority === 'High' ? '#e74c3c' : rec.priority === 'Medium' ? '#f39c12' : '#3498db';
        
        recDiv.innerHTML = `
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
            <strong style="color: white; font-size: 1.1rem;">${rec.type}</strong>
            <div style="display: flex; gap: 8px;">
              <span style="background: ${priorityColor}; color: white; padding: 4px 12px; border-radius: 16px; font-size: 0.8rem; font-weight: bold;">${rec.priority}</span>
              <span style="background: rgba(255,255,255,0.3); color: white; padding: 4px 12px; border-radius: 16px; font-size: 0.8rem; font-weight: bold;">${rec.confidence}</span>
            </div>
          </div>
          <div style="color: rgba(255,255,255,0.9); font-size: 1rem; margin-bottom: 12px; line-height: 1.4;">${rec.message}</div>
          <div style="color: #4CAF50; font-size: 0.9rem; font-weight: bold;">
            <i class="fas fa-chart-line"></i> Expected Impact: ${rec.impact}
          </div>
        `;
        
        recommendationsList.appendChild(recDiv);
      }, index * 200);
    });
    
    // Update dashboard metrics with AI improvements
    updateDashboardWithAIResults(result.results);
    
  } catch (error) {
    console.error('Optimization error:', error);
    statusContent.innerHTML = `
      <div style="color: #e74c3c; background: rgba(231, 76, 60, 0.1); padding: 12px; border-radius: 8px;">
        <i class="fas fa-exclamation-triangle"></i> Optimization failed: ${error.message}
      </div>
    `;
  } finally {
    // Reset button with success styling
    runBtn.innerHTML = '<i class="fas fa-check"></i> Optimization Complete';
    runBtn.disabled = false;
    runBtn.style.background = 'rgba(76, 175, 80, 0.3)';
    
    // Reset button after 3 seconds
    setTimeout(() => {
      runBtn.innerHTML = '<i class="fas fa-brain"></i> Run AI Optimization';
      runBtn.style.background = 'rgba(255,255,255,0.2)';
    }, 3000);
  }
}

function updateDashboardWithAIResults(results) {
  // Update dashboard metrics with AI improvements
  const metricsRow = document.getElementById('dashboardMetrics');
  if (metricsRow && results.improvements) {
    // Add AI enhancement indicators to existing metrics
    const cards = metricsRow.querySelectorAll('.card');
    cards.forEach((card, index) => {
      if (index < 3) { // Update first 3 cards
        const valueDiv = card.querySelector('.value');
        if (valueDiv) {
          valueDiv.style.background = 'linear-gradient(135deg, #4CAF50 0%, #45a049 100%)';
          valueDiv.style.animation = 'pulse 2s infinite';
        }
      }
    });
  }
}


// Auto-refresh data every 30 seconds
function startDataRefresh() {
  setInterval(() => {
    const activeSection = document.querySelector('.section.active');
    if (activeSection) {
      const sectionId = activeSection.id;
      loadSection(sectionId);
    }
  }, 30000);
}

// Utility functions
function showLoading(elementId) {
  const element = document.getElementById(elementId);
  if (element) {
    element.innerHTML = '<div class="loading">Loading...</div>';
  }
}

function showError(elementId, message) {
  const element = document.getElementById(elementId);
  if (element) {
    element.innerHTML = `<div style="color: var(--danger); text-align: center; padding: 20px;">${message}</div>`;
  }
}

function toggleCardExpansion(cardId) {
  const card = document.getElementById(cardId);
  const expandedContent = card.querySelector('.expanded-content');
  
  if (expandedCards.has(cardId)) {
    expandedCards.delete(cardId);
    expandedContent.classList.remove('show');
  } else {
    expandedCards.add(cardId);
    expandedContent.classList.add('show');
  }
}

function setupNav(){
  document.querySelectorAll('.nav-item').forEach(btn=>{
    btn.addEventListener('click', e=>{
      document.querySelectorAll('.nav-item').forEach(x=>x.classList.remove('active'));
      btn.classList.add('active');
      const s = btn.getAttribute('data-section');
      document.getElementById('pageTitle').textContent = btn.textContent.trim();
      loadSection(s);
    });
  });
}

async function loadSection(name){
  document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
  const section = document.getElementById(name);
  if(!section) return;
  section.classList.add('active');
  switch(name){
    case 'dashboard': return loadDashboard();
    case 'fleet': return loadFleet();
    case 'maintenance': return loadMaintenance();
    case 'branding': return loadBranding();
    case 'alerts': return loadAlerts();
    case 'analytics': return loadAnalytics();
    case 'maps': return loadMaps();
    case 'timetable': return loadTimetable();
    case 'passenger-demand': return loadPassengerDemand();
    case 'train-tracking': return loadTrainTracking();
    case 'maximo': return loadMaximo();
  }
}

/* Dashboard */
async function loadDashboard(){
  showLoading('dashboardMetrics');
  
  try {
    const res = await fetch(`${API_ROOT}/api/metrics`).then(r=>r.json()).catch(()=>null);
    const metricsRow = document.getElementById('dashboardMetrics');
    metricsRow.innerHTML = '';
    
    const metrics = res?.metrics ?? [
      {label:'Total Trains', value:30, icon:'fas fa-train', color:'var(--gradient-primary)'},
      {label:'Service Ready', value:18, icon:'fas fa-check-circle', color:'var(--gradient-success)'},
      {label:'Standby', value:7, icon:'fas fa-pause-circle', color:'var(--gradient-warning)'},
      {label:'Fitness Valid', value:25, icon:'fas fa-shield-alt', color:'var(--gradient-info)'},
      {label:'Avg AI Score', value:'87.3%', icon:'fas fa-brain', color:'var(--gradient-primary)'}
    ];
    
    metrics.forEach(m=>{
      const el = document.createElement('div');
      el.className = 'card';
      el.innerHTML = `
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
          <i class="${m.icon}" style="color: ${m.color}; font-size: 1.2rem;"></i>
          <span style="font-size: 0.8rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px;">${m.label}</span>
        </div>
        <div class="value" style="background: ${m.color}; -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;">${m.value}</div>
      `;
      metricsRow.appendChild(el);
    });

    // Enhanced Fleet Status Chart
    const fs = res?.fleetDistribution ?? [18,7,5];
    const ctx = document.getElementById('fleetStatusChart').getContext('2d');
    if(charts.fleetStatus) charts.fleetStatus.destroy();
    charts.fleetStatus = new Chart(ctx, {
      type:'doughnut',
      data:{ 
        labels:['Service Ready','Standby','Maintenance'], 
        datasets:[{
          data:fs,
          backgroundColor: ['#27ae60', '#f39c12', '#e74c3c'],
          borderWidth: 0,
          hoverOffset: 10
        }]
      },
      options:{
        responsive: true,
        maintainAspectRatio: false,
        aspectRatio: 1.5,
        plugins: {
          legend: {
            position: 'bottom',
            labels: {
              padding: 20,
              usePointStyle: true
            }
          }
        }
      }
    });

    // Enhanced Top Performers
    document.getElementById('topPerformers').innerHTML = '';
    (res?.topPerformers ?? [
      {id:'KMRL-001',ai:94,performance:'98%',punctuality:'99%'},
      {id:'KMRL-003',ai:92,performance:'96%',punctuality:'97%'},
      {id:'KMRL-007',ai:89,performance:'94%',punctuality:'95%'}
    ]).forEach((t,i)=>{
      const div=document.createElement('div');
      div.className='card';
      div.style.marginBottom='12px';
      div.innerHTML=`
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
          <strong>${t.id}</strong>
          <span style="background: var(--gradient-success); color: white; padding: 4px 8px; border-radius: 12px; font-size: 0.8rem;">#${i+1}</span>
        </div>
        <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; font-size: 0.9rem;">
          <div><span style="color: var(--muted);">AI:</span> ${t.ai}</div>
          <div><span style="color: var(--muted);">Perf:</span> ${t.performance}</div>
          <div><span style="color: var(--muted);">Punct:</span> ${t.punctuality}</div>
        </div>
      `;
      document.getElementById('topPerformers').appendChild(div);
    });

    // Enhanced Weather
    const weather = res?.weather ?? {
      temp:28,
      desc:'Sunny',
      humidity:'65%',
      windSpeed:'12 km/h',
      forecast:[27,28,29,30,29,28,27]
    };
    
    document.getElementById('weatherTemp').textContent = `${weather.temp}°C`;
    document.getElementById('weatherDesc').innerHTML = `
      <div style="margin-bottom: 8px;">${weather.desc}</div>
      <div style="font-size: 0.9rem; opacity: 0.8;">
        <div>Humidity: ${weather.humidity}</div>
        <div>Wind: ${weather.windSpeed}</div>
      </div>
    `;
    
    const tctx = document.getElementById('temp7Chart').getContext('2d');
    if(charts.temp7) charts.temp7.destroy();
    charts.temp7 = new Chart(tctx, {
      type:'line',
      data:{
        labels:['Mon','Tue','Wed','Thu','Fri','Sat','Sun'], 
        datasets:[{
          data:weather.forecast,
          fill:true,
          tension:0.4,
          backgroundColor: 'rgba(79, 172, 254, 0.1)',
          borderColor: 'rgba(79, 172, 254, 0.8)',
          borderWidth: 3,
          pointBackgroundColor: 'rgba(79, 172, 254, 1)',
          pointBorderColor: '#fff',
          pointBorderWidth: 2,
          pointRadius: 6
        }]
      },
      options:{
        responsive: true,
        maintainAspectRatio: false,
        aspectRatio: 2.5,
        plugins: {
          legend: { display: false }
        },
        scales: {
          y: {
            beginAtZero: false,
            min: 20,
            max: 35,
            grid: { color: 'rgba(255,255,255,0.1)' },
            ticks: { 
              color: 'rgba(255,255,255,0.8)',
              stepSize: 2
            }
          },
          x: {
            grid: { color: 'rgba(255,255,255,0.1)' },
            ticks: { color: 'rgba(255,255,255,0.8)' }
          }
        }
      }
    });
    
  } catch (error) {
    console.error('Dashboard loading error:', error);
    showError('dashboardMetrics', 'Failed to load dashboard data');
  }
}

/* Fleet */
async function loadFleet(){
  showLoading('fleetMetrics');
  
  try {
    const res = await fetch(`${API_ROOT}/api/fleet`).then(r=>r.json()).catch(()=>null);
    const metricsRow = document.getElementById('fleetMetrics'); 
    metricsRow.innerHTML='';
    
    const metrics = [
      {label:'Total Trains', value:30, icon:'fas fa-train', color:'var(--gradient-primary)'},
      {label:'Avg Performance', value:'92.4%', icon:'fas fa-chart-line', color:'var(--gradient-success)'},
      {label:'High Performers', value:12, icon:'fas fa-star', color:'var(--gradient-warning)'},
      {label:'Anomalies Detected', value:3, icon:'fas fa-exclamation-triangle', color:'var(--gradient-danger)'},
      {label:'Avg Punctuality', value:'96.8%', icon:'fas fa-clock', color:'var(--gradient-info)'}
    ];
    
    metrics.forEach(m=>{
      const card=document.createElement('div');
      card.className='card';
      card.innerHTML=`
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
          <i class="${m.icon}" style="color: ${m.color}; font-size: 1.2rem;"></i>
          <span style="font-size: 0.8rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px;">${m.label}</span>
        </div>
        <div class="value" style="background: ${m.color}; -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;">${m.value}</div>
      `;
      metricsRow.appendChild(card);
    });

    // Enhanced Fleet Overview with expandable cards
    const overview = document.getElementById('fleetOverview'); 
    overview.innerHTML='';
    
    const trains = res?.trains ?? [
      {id:'KMRL-001', status:'service', aiScore:94, performance:98, punctuality:99, depot:'Aluva', lastMaintenance:'2024-01-15'},
      {id:'KMRL-002', status:'standby', aiScore:87, performance:92, punctuality:95, depot:'Petta', lastMaintenance:'2024-01-10'},
      {id:'KMRL-003', status:'service', aiScore:92, performance:96, punctuality:97, depot:'Aluva', lastMaintenance:'2024-01-12'},
      {id:'KMRL-004', status:'ibl', aiScore:78, performance:85, punctuality:88, depot:'Petta', lastMaintenance:'2024-01-08'},
      {id:'KMRL-005', status:'service', aiScore:89, performance:94, punctuality:96, depot:'Aluva', lastMaintenance:'2024-01-14'}
    ];
    
    trains.forEach(t=>{
      const card=document.createElement('div'); 
      card.className='card expandable-card';
      card.id = `train-${t.id}`;
      
      const statusClass = `status-${t.status}`;
      const statusText = t.status.charAt(0).toUpperCase() + t.status.slice(1);
      
      card.innerHTML=`
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
          <strong>${t.id}</strong>
          <span class="status-indicator ${statusClass}"></span>
          <span style="font-size:0.9rem;color:var(--muted);">${statusText}</span>
        </div>
        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:12px;">
          <div><span style="color:var(--muted);font-size:0.8rem;">AI Score</span><br><strong>${t.aiScore}</strong></div>
          <div><span style="color:var(--muted);font-size:0.8rem;">Performance</span><br><strong>${t.performance}%</strong></div>
          <div><span style="color:var(--muted);font-size:0.8rem;">Punctuality</span><br><strong>${t.punctuality}%</strong></div>
        </div>
        <div class="expanded-content">
          <div style="display:grid;grid-template-columns:repeat(2,1fr);gap:12px;font-size:0.9rem;">
            <div><span style="color:var(--muted);">Depot:</span> ${t.depot}</div>
            <div><span style="color:var(--muted);">Last Maintenance:</span> ${t.lastMaintenance}</div>
          </div>
          <div style="margin-top:12px;">
            <button class="btn" style="font-size:0.8rem;padding:6px 12px;" onclick="viewTrainDetails('${t.id}')">View Details</button>
          </div>
        </div>
      `;
      
      card.addEventListener('click', (e) => {
        if (!e.target.closest('button')) {
          toggleCardExpansion(card.id);
        }
      });
      
      overview.appendChild(card);
    });

    // Enhanced Depot Performance Chart
    const dctx = document.getElementById('depotChart').getContext('2d');
    if(charts.depot) charts.depot.destroy();
    const depLabels = res?.depotLabels ?? ['Aluva','Petta'];
    charts.depot = new Chart(dctx, {
      type:'bar',
      data:{
        labels:depLabels,
        datasets:[{
          data:res?.depotScores ?? [92.4,89.7],
          backgroundColor: ['#3498db', '#e74c3c'],
          borderRadius: 8,
          borderSkipped: false
        }]
      },
      options:{
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false }
        },
        scales: {
          y: {
            beginAtZero: true,
            max: 100,
            grid: { color: 'rgba(0,0,0,0.1)' }
          }
        }
      }
    });

    // Enhanced Punctuality Chart
    const pctx = document.getElementById('punctualityChart').getContext('2d');
    if(charts.punctuality) charts.punctuality.destroy();
    charts.punctuality = new Chart(pctx, {
      type:'line', 
      data:{
        labels:res?.punctLabels ?? ['00:00','04:00','08:00','12:00','16:00','20:00'],
        datasets:[{
          data:res?.punctData ?? [96,95,97,94,96,95],
          borderColor: '#27ae60',
          backgroundColor: 'rgba(39, 174, 96, 0.1)',
          fill: true,
          tension: 0.4,
          borderWidth: 3,
          pointBackgroundColor: '#27ae60',
          pointBorderColor: '#fff',
          pointBorderWidth: 2,
          pointRadius: 6
        }]
      },
      options:{
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false }
        },
        scales: {
          y: {
            beginAtZero: true,
            max: 100,
            grid: { color: 'rgba(0,0,0,0.1)' }
          }
        }
      }
    });
    
  } catch (error) {
    console.error('Fleet loading error:', error);
    showError('fleetMetrics', 'Failed to load fleet data');
  }
}

function viewTrainDetails(trainId) {
  // This would typically open a modal or navigate to a detailed view
  alert(`Viewing detailed information for ${trainId}`);
}

/* Maintenance */
async function loadMaintenance(){
  showLoading('maintenanceMetrics');
  
  try {
    const res = await fetch(`${API_ROOT}/api/maintenance`).then(r=>r.json()).catch(()=>null);
    const metricsRow = document.getElementById('maintenanceMetrics');
    metricsRow.innerHTML='';
    
    const metrics = [
      {label:'Critical Maintenance', value:5, icon:'fas fa-exclamation-triangle', color:'var(--gradient-danger)'},
      {label:'Avg AI Score', value:'78.5%', icon:'fas fa-brain', color:'var(--gradient-primary)'},
      {label:'Immediate Action', value:8, icon:'fas fa-tools', color:'var(--gradient-warning)'},
      {label:'Avg Days to Maintenance', value:'15.2', icon:'fas fa-calendar-alt', color:'var(--gradient-info)'}
    ];
    
    metrics.forEach(m=>{
      const el=document.createElement('div');
      el.className='card';
      el.innerHTML=`
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
          <i class="${m.icon}" style="color: ${m.color}; font-size: 1.2rem;"></i>
          <span style="font-size: 0.8rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px;">${m.label}</span>
        </div>
        <div class="value" style="background: ${m.color}; -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;">${m.value}</div>
      `;
      metricsRow.appendChild(el);
    });
    
    // Enhanced Maintenance Schedule
    const scheduleContainer = document.getElementById('maintenanceSchedule');
    scheduleContainer.innerHTML='';
    
    const schedule = res?.schedule ?? [
      {train:'KMRL-001', type:'Routine', date:'2024-01-20', cost:'₹45,000', duration:'4 hours', priority:'Medium'},
      {train:'KMRL-003', type:'Critical', date:'2024-01-18', cost:'₹85,000', duration:'8 hours', priority:'High'},
      {train:'KMRL-007', type:'Preventive', date:'2024-01-22', cost:'₹35,000', duration:'3 hours', priority:'Low'},
      {train:'KMRL-012', type:'Emergency', date:'2024-01-16', cost:'₹120,000', duration:'12 hours', priority:'Critical'}
    ];
    
    schedule.forEach(item=>{
      const d=document.createElement('div');
      d.className='card';
      d.style.marginBottom='12px';
      
      const priorityClass = `priority-${item.priority.toLowerCase()}`;
      
      d.innerHTML=`
        <div class="${priorityClass}" style="padding-left: 12px;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
            <strong>${item.train}</strong>
            <span style="background: var(--gradient-primary); color: white; padding: 4px 8px; border-radius: 12px; font-size: 0.8rem;">${item.priority}</span>
          </div>
          <div style="display:grid;grid-template-columns:repeat(2,1fr);gap:8px;font-size:0.9rem;">
            <div><span style="color:var(--muted);">Type:</span> ${item.type}</div>
            <div><span style="color:var(--muted);">Date:</span> ${item.date}</div>
            <div><span style="color:var(--muted);">Cost:</span> ${item.cost}</div>
            <div><span style="color:var(--muted);">Duration:</span> ${item.duration}</div>
          </div>
        </div>
      `;
      scheduleContainer.appendChild(d);
    });
    
    // Enhanced Maintenance Distribution Chart
    const mctx = document.getElementById('maintenanceDist').getContext('2d');
    if(charts.maintenanceDist) charts.maintenanceDist.destroy();
    charts.maintenanceDist = new Chart(mctx, {
      type:'line',
      data:{
        labels:res?.distLabels ?? ['Jan','Feb','Mar','Apr','May','Jun'],
        datasets:[{
          label: 'Maintenance Count',
          data:res?.distData ?? [12,15,8,18,14,16],
          borderColor: '#3498db',
          backgroundColor: 'rgba(52, 152, 219, 0.1)',
          fill: true,
          tension: 0.4,
          borderWidth: 3,
          pointBackgroundColor: '#3498db',
          pointBorderColor: '#fff',
          pointBorderWidth: 2,
          pointRadius: 6
        }]
      },
      options:{
        responsive: true,
        maintainAspectRatio: false,
        aspectRatio: 2,
        plugins: {
          legend: { display: false }
        },
        scales: {
          y: {
            beginAtZero: true,
            max: 25,
            grid: { color: 'rgba(0,0,0,0.1)' },
            ticks: {
              stepSize: 5
            }
          },
          x: {
            grid: { color: 'rgba(0,0,0,0.1)' }
          }
        }
      }
    });
    
    // Enhanced Maintenance Cost Trends
    const mc = document.getElementById('maintenanceCost').getContext('2d');
    if(charts.maintenanceCost) charts.maintenanceCost.destroy();
    charts.maintenanceCost = new Chart(mc, {
      type:'bar',
      data:{
        labels:res?.costLabels ?? ['Q1 2023','Q2 2023','Q3 2023','Q4 2023','Q1 2024'],
        datasets:[{
          label: 'Maintenance Cost (₹ Lakhs)',
          data:res?.costData ?? [45,52,48,55,62],
          backgroundColor: [
            'rgba(52, 152, 219, 0.8)',
            'rgba(39, 174, 96, 0.8)',
            'rgba(241, 196, 15, 0.8)',
            'rgba(231, 76, 60, 0.8)',
            'rgba(155, 89, 182, 0.8)'
          ],
          borderRadius: 8,
          borderSkipped: false
        }]
      },
      options:{
        responsive: true,
        maintainAspectRatio: false,
        aspectRatio: 2.5,
        plugins: {
          legend: { display: false }
        },
        scales: {
          y: {
            beginAtZero: true,
            max: 70,
            grid: { color: 'rgba(0,0,0,0.1)' },
            title: {
              display: true,
              text: 'Cost (₹ Lakhs)'
            },
            ticks: {
              stepSize: 10
            }
          },
          x: {
            grid: { color: 'rgba(0,0,0,0.1)' }
          }
        }
      }
    });
    
  } catch (error) {
    console.error('Maintenance loading error:', error);
    showError('maintenanceMetrics', 'Failed to load maintenance data');
  }
}

/* Branding */
async function loadBranding(){
  showLoading('brandingMetrics');
  
  try {
    const res = await fetch(`${API_ROOT}/api/branding`).then(r=>r.json()).catch(()=>null);
    const metricsRow = document.getElementById('brandingMetrics');
    metricsRow.innerHTML='';
    
    const metrics = [
      {label:'ML Model Performance', value:'94.2%', icon:'fas fa-brain', color:'var(--gradient-primary)'},
      {label:'Campaign Accuracy', value:'87.5%', icon:'fas fa-bullseye', color:'var(--gradient-success)'},
      {label:'Revenue R² Score', value:'0.847', icon:'fas fa-chart-line', color:'var(--gradient-info)'},
      {label:'Engagement R² Score', value:'0.723', icon:'fas fa-heart', color:'var(--gradient-warning)'},
      {label:'ROI R² Score', value:'0.692', icon:'fas fa-dollar-sign', color:'var(--gradient-danger)'}
    ];
    
    metrics.forEach(m=>{
      const el=document.createElement('div');
      el.className='card';
      el.innerHTML=`
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
          <i class="${m.icon}" style="color: ${m.color}; font-size: 1.2rem;"></i>
          <span style="font-size: 0.8rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px;">${m.label}</span>
        </div>
        <div class="value" style="background: ${m.color}; -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;">${m.value}</div>
      `;
      metricsRow.appendChild(el);
    });
    
    // Enhanced Revenue Distribution Chart
    const rctx = document.getElementById('revenueChart').getContext('2d');
    if(charts.revenue) charts.revenue.destroy();
    charts.revenue = new Chart(rctx, {
      type:'pie',
      data:{
        labels:res?.revLabels ?? ['Digital Ads','Station Sponsorship','Retail Spaces','Events'],
        datasets:[{
          data:res?.revData ?? [40,30,20,10],
          backgroundColor: [
            '#3498db',
            '#e74c3c',
            '#f39c12',
            '#27ae60'
          ],
          borderWidth: 0,
          hoverOffset: 10
        }]
      },
      options:{
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'bottom',
            labels: {
              padding: 20,
              usePointStyle: true
            }
          }
        }
      }
    });
    
    // Enhanced ROI vs Investment Chart
    const roictx = document.getElementById('roiChart').getContext('2d');
    if(charts.roi) charts.roi.destroy();
    charts.roi = new Chart(roictx, {
      type:'bar',
      data:{
        labels:res?.roiLabels ?? ['Technology','Food & Beverage','Fashion','Automotive','Healthcare'],
        datasets:[{
          label: 'ROI Ratio',
          data:res?.roiData ?? [1.2,0.8,1.5,1.1,0.9],
          backgroundColor: [
            'rgba(52, 152, 219, 0.8)',
            'rgba(231, 76, 60, 0.8)',
            'rgba(241, 196, 15, 0.8)',
            'rgba(39, 174, 96, 0.8)',
            'rgba(155, 89, 182, 0.8)'
          ],
          borderRadius: 8,
          borderSkipped: false
        }]
      },
      options:{
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false }
        },
        scales: {
          y: {
            beginAtZero: true,
            grid: { color: 'rgba(0,0,0,0.1)' },
            title: {
              display: true,
              text: 'ROI Ratio'
            }
          }
        }
      }
    });
    
    // Enhanced Campaign Prediction Form
    const predictBtn = document.getElementById('predictCampaign');
    if (predictBtn) {
      predictBtn.addEventListener('click', async () => {
        const advertiser = document.getElementById('campaignAdvertiser').value;
        const category = document.getElementById('campaignCategory').value;
        const investment = document.getElementById('campaignInvestment').value;
        const duration = document.getElementById('campaignDuration').value;
        
        if (!advertiser || !investment || !duration) {
          alert('Please fill in all required fields');
          return;
        }
        
        const resultDiv = document.getElementById('campaignResult');
        resultDiv.innerHTML = '<div class="loading">Predicting campaign performance...</div>';
        
        // Simulate API call
        setTimeout(() => {
          const predictedROI = (Math.random() * 2 + 0.5).toFixed(2);
          const predictedEngagement = (Math.random() * 20 + 5).toFixed(1);
          const predictedRevenue = (parseFloat(investment) * parseFloat(predictedROI)).toFixed(0);
          
          resultDiv.innerHTML = `
            <div class="card" style="margin-top: 16px;">
              <h4>Campaign Prediction Results</h4>
              <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; margin-top: 12px;">
                <div><strong>Predicted ROI:</strong> ${predictedROI}x</div>
                <div><strong>Expected Revenue:</strong> ₹${predictedRevenue}</div>
                <div><strong>Engagement Rate:</strong> ${predictedEngagement}%</div>
                <div><strong>Success Probability:</strong> ${(Math.random() * 30 + 60).toFixed(1)}%</div>
              </div>
              <div style="margin-top: 12px; padding: 12px; background: rgba(39, 174, 96, 0.1); border-radius: 8px;">
                <strong>Recommendation:</strong> ${predictedROI > 1.2 ? 'High potential campaign - proceed with confidence' : 'Moderate potential - consider optimization'}
              </div>
            </div>
          `;
        }, 2000);
      });
    }
    
  } catch (error) {
    console.error('Branding loading error:', error);
    showError('brandingMetrics', 'Failed to load branding data');
  }
}

/* Alerts */
async function loadAlerts(){
  showLoading('alertsMetrics');
  
  try {
    const res = await fetch(`${API_ROOT}/api/alerts`).then(r=>r.json()).catch(()=>null);
    const metricsRow = document.getElementById('alertsMetrics');
    metricsRow.innerHTML = '';
    
    const alertCounts = res?.alertCounts ?? {critical: 3, high: 7, medium: 12};
    
    const metrics = [
      {label:'Critical Alerts', value:alertCounts.critical, icon:'fas fa-exclamation-triangle', color:'var(--gradient-danger)'},
      {label:'High Priority', value:alertCounts.high, icon:'fas fa-exclamation-circle', color:'var(--gradient-warning)'},
      {label:'Medium Priority', value:alertCounts.medium, icon:'fas fa-info-circle', color:'var(--gradient-info)'},
      {label:'Total Active', value:alertCounts.critical + alertCounts.high + alertCounts.medium, icon:'fas fa-bell', color:'var(--gradient-primary)'}
    ];
    
    metrics.forEach(m=>{
      const el=document.createElement('div');
      el.className='card';
      el.innerHTML=`
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
          <i class="${m.icon}" style="color: ${m.color}; font-size: 1.2rem;"></i>
          <span style="font-size: 0.8rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px;">${m.label}</span>
        </div>
        <div class="value" style="background: ${m.color}; -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;">${m.value}</div>
      `;
      metricsRow.appendChild(el);
    });
    
    // Enhanced Alerts List
    const alertsList = document.getElementById('alertsList');
    alertsList.innerHTML = '';
    
    const alerts = res?.alerts ?? [
      {id:'ALT-001', type:'Critical', message:'Train KMRL-012 requires immediate maintenance - brake system failure detected', time:'2 minutes ago', train:'KMRL-012', action:'Schedule Emergency Maintenance'},
      {id:'ALT-002', type:'High', message:'Depot Aluva power supply fluctuation detected', time:'15 minutes ago', train:'N/A', action:'Check Power Systems'},
      {id:'ALT-003', type:'High', message:'Train KMRL-007 AI score dropped below threshold', time:'32 minutes ago', train:'KMRL-007', action:'Review Performance Data'},
      {id:'ALT-004', type:'Medium', message:'Station Kaloor passenger count exceeded capacity', time:'1 hour ago', train:'N/A', action:'Monitor Passenger Flow'},
      {id:'ALT-005', type:'Medium', message:'Weather alert - Heavy rain expected', time:'2 hours ago', train:'N/A', action:'Prepare Weather Protocols'},
      {id:'ALT-006', type:'Critical', message:'Signal failure at MG Road station', time:'3 hours ago', train:'N/A', action:'Deploy Signal Technician'}
    ];
    
    alerts.forEach(alert => {
      const el = document.createElement('div');
      el.className = `card priority-${alert.type.toLowerCase()}`;
      el.style.marginBottom = '12px';
      
      const priorityIcon = alert.type === 'Critical' ? 'fas fa-exclamation-triangle' : 
                          alert.type === 'High' ? 'fas fa-exclamation-circle' : 'fas fa-info-circle';
      
      el.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px;">
          <div style="display: flex; align-items: center; gap: 8px;">
            <i class="${priorityIcon}" style="color: ${alert.type === 'Critical' ? 'var(--danger)' : alert.type === 'High' ? 'var(--warning)' : 'var(--info)'};"></i>
            <strong>${alert.id}</strong>
            <span style="background: ${alert.type === 'Critical' ? 'var(--gradient-danger)' : alert.type === 'High' ? 'var(--gradient-warning)' : 'var(--gradient-info)'}; color: white; padding: 2px 8px; border-radius: 12px; font-size: 0.7rem;">${alert.type}</span>
          </div>
          <span style="font-size: 0.8rem; color: var(--muted);">${alert.time}</span>
        </div>
        <div style="margin-bottom: 12px; font-size: 0.95rem; line-height: 1.4;">
          ${alert.message}
        </div>
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; font-size: 0.9rem; margin-bottom: 12px;">
          <div><span style="color: var(--muted);">Train:</span> ${alert.train}</div>
          <div><span style="color: var(--muted);">Action:</span> ${alert.action}</div>
        </div>
        <div style="display: flex; gap: 8px;">
          <button class="btn" style="font-size: 0.8rem; padding: 6px 12px; background: var(--gradient-success);" onclick="acknowledgeAlert('${alert.id}')">Acknowledge</button>
          <button class="btn" style="font-size: 0.8rem; padding: 6px 12px; background: var(--gradient-primary);" onclick="viewAlertDetails('${alert.id}')">View Details</button>
        </div>
      `;
      alertsList.appendChild(el);
    });
    
    // Update notification badge
    const notifCount = document.getElementById('notifCount');
    if (notifCount) {
      notifCount.textContent = alertCounts.critical + alertCounts.high;
    }
    
  } catch (error) {
    console.error('Alerts loading error:', error);
    showError('alertsMetrics', 'Failed to load alerts data');
  }
}

function acknowledgeAlert(alertId) {
  // This would typically send an API request to acknowledge the alert
  console.log(`Acknowledging alert: ${alertId}`);
  alert(`Alert ${alertId} has been acknowledged`);
}

function viewAlertDetails(alertId) {
  // This would typically open a modal with detailed alert information
  console.log(`Viewing details for alert: ${alertId}`);
  alert(`Viewing detailed information for alert ${alertId}`);
}

/* Analytics */
async function loadAnalytics(){
  showLoading('analyticsMetrics');
  
  try {
    const res = await fetch(`${API_ROOT}/api/analytics`).then(r=>r.json()).catch(()=>null);
    const metricsRow = document.getElementById('analyticsMetrics');
    metricsRow.innerHTML = '';
    
    const metrics = [
      {label:'Health Distribution Avg', value:'92.1%', icon:'fas fa-heartbeat', color:'var(--gradient-success)'},
      {label:'IoT Sensors Active', value:'156', icon:'fas fa-microchip', color:'var(--gradient-primary)'},
      {label:'Station Health Score', value:'88.5%', icon:'fas fa-building', color:'var(--gradient-info)'},
      {label:'Data Points Collected', value:'2.4M', icon:'fas fa-database', color:'var(--gradient-warning)'}
    ];
    
    metrics.forEach(m=>{
      const el=document.createElement('div');
      el.className='card';
      el.innerHTML=`
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
          <i class="${m.icon}" style="color: ${m.color}; font-size: 1.2rem;"></i>
          <span style="font-size: 0.8rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px;">${m.label}</span>
        </div>
        <div class="value" style="background: ${m.color}; -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;">${m.value}</div>
      `;
      metricsRow.appendChild(el);
    });
    
    // Enhanced Health Distribution Chart
    const hctx = document.getElementById('healthChart').getContext('2d');
    if(charts.health) charts.health.destroy();
    charts.health = new Chart(hctx, {
      type:'doughnut',
      data:{
        labels:res?.healthLabels ?? ['Excellent','Good','Fair','Poor'],
        datasets:[{
          data:res?.healthData ?? [45,25,20,10],
          backgroundColor: ['#27ae60', '#f39c12', '#e67e22', '#e74c3c'],
          borderWidth: 0,
          hoverOffset: 10
        }]
      },
      options:{
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'bottom',
            labels: {
              padding: 20,
              usePointStyle: true
            }
          }
        }
      }
    });
    
    // Enhanced IoT Sensors Chart
    const iotctx = document.getElementById('iotChart').getContext('2d');
    if(charts.iot) charts.iot.destroy();
    charts.iot = new Chart(iotctx, {
      type:'line',
      data:{
        labels:res?.iotLabels ?? ['00:00','04:00','08:00','12:00','16:00','20:00'],
        datasets:[{
          label: 'Sensor Readings',
          data:res?.iotData ?? [12,25,18,22,28,15],
          borderColor: '#3498db',
          backgroundColor: 'rgba(52, 152, 219, 0.1)',
          fill: true,
          tension: 0.4,
          borderWidth: 3,
          pointBackgroundColor: '#3498db',
          pointBorderColor: '#fff',
          pointBorderWidth: 2,
          pointRadius: 6
        }]
      },
      options:{
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false }
        },
        scales: {
          y: {
            beginAtZero: true,
            grid: { color: 'rgba(0,0,0,0.1)' },
            title: {
              display: true,
              text: 'Sensor Count'
            }
          }
        }
      }
    });
    
  } catch (error) {
    console.error('Analytics loading error:', error);
    showError('analyticsMetrics', 'Failed to load analytics data');
  }
}

/* Maps */
let map, markers = [];
async function loadMaps(){
  // Create a fallback station network view without Google Maps
  const res = await fetch(`${API_ROOT}/api/stations`).then(r=>r.json()).catch(()=>null);
  const stations = res?.stations ?? [
    {name:'Aluva', coordinates:{lat:10.1076,lng:76.3518}, dailyPassengers:45000, platforms:2, amenities:['Parking','Food Court','ATM','Restrooms'], accessibility:['Wheelchair Access','Elevator','Audio Announcements']},
    {name:'Pulinchodu', coordinates:{lat:10.09503,lng:76.34658}, dailyPassengers:22102, platforms:2, amenities:['Elevator','Parking','Shop'], accessibility:['Wheelchair Access','Elevator']},
    {name:'Companypady', coordinates:{lat:10.087293,lng:76.34284}, dailyPassengers:12757, platforms:2, amenities:['Elevator','ATM'], accessibility:['Wheelchair Access']},
    {name:'Kaloor', coordinates:{lat:9.9968,lng:76.3018}, dailyPassengers:32000, platforms:2, amenities:['Parking','Food Court','ATM'], accessibility:['Wheelchair Access']},
    {name:'MG Road', coordinates:{lat:9.9768,lng:76.2818}, dailyPassengers:55000, platforms:2, amenities:['Shopping','Food Court','ATM','Restrooms'], accessibility:['Wheelchair Access','Elevator','Audio Announcements']},
    {name:'Maharaja College', coordinates:{lat:9.9568,lng:76.2618}, dailyPassengers:28000, platforms:2, amenities:['Parking','ATM','Restrooms'], accessibility:['Wheelchair Access']},
    {name:'Ernakulam South', coordinates:{lat:9.9368,lng:76.2418}, dailyPassengers:42000, platforms:2, amenities:['Parking','Shopping','Food Court','ATM','Restrooms'], accessibility:['Wheelchair Access','Elevator','Audio Announcements']}
  ];
  
  // Create a custom station network visualization
  const mapContainer = document.getElementById('map');
  mapContainer.innerHTML = `
    <div style="padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 16px; color: white; min-height: 400px;">
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
        <h3 style="margin: 0; color: white;">🚇 KMRL Station Network</h3>
        <div style="display: flex; gap: 8px;">
          <button onclick="showStationList()" style="background: rgba(255,255,255,0.2); color: white; border: none; padding: 8px 16px; border-radius: 8px; cursor: pointer;">Station List</button>
          <button onclick="showRouteMap()" style="background: rgba(255,255,255,0.2); color: white; border: none; padding: 8px 16px; border-radius: 8px; cursor: pointer;">Route Map</button>
        </div>
      </div>
      
      <div id="stationNetwork" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px;">
        ${stations.map((station, index) => `
          <div class="station-card" onclick="showStationInfo('${station.name}')" style="background: rgba(255,255,255,0.1); padding: 16px; border-radius: 12px; cursor: pointer; transition: all 0.3s ease; backdrop-filter: blur(10px);" onmouseover="this.style.background='rgba(255,255,255,0.2)'" onmouseout="this.style.background='rgba(255,255,255,0.1)'">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
              <h4 style="margin: 0; color: white;">${station.name}</h4>
              <span style="background: rgba(255,255,255,0.3); padding: 4px 8px; border-radius: 12px; font-size: 0.8rem;">Station ${index + 1}</span>
            </div>
            <div style="font-size: 0.9rem; line-height: 1.4;">
              <div style="margin-bottom: 8px;"><strong>📍 Coordinates:</strong> ${station.coordinates.lat.toFixed(4)}, ${station.coordinates.lng.toFixed(4)}</div>
              <div style="margin-bottom: 8px;"><strong>👥 Daily Passengers:</strong> ${station.dailyPassengers.toLocaleString()}</div>
              <div style="margin-bottom: 8px;"><strong>🚉 Platforms:</strong> ${station.platforms}</div>
              <div style="margin-bottom: 8px;"><strong>🏪 Amenities:</strong> ${station.amenities.join(', ')}</div>
              <div><strong>♿ Accessibility:</strong> ${station.accessibility.join(', ')}</div>
            </div>
          </div>
        `).join('')}
      </div>
      
      <div style="margin-top: 20px; padding: 16px; background: rgba(255,255,255,0.1); border-radius: 12px;">
        <h4 style="margin: 0 0 12px 0; color: white;">📊 Network Statistics</h4>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; font-size: 0.9rem;">
          <div><strong>Total Stations:</strong> ${stations.length}</div>
          <div><strong>Total Daily Passengers:</strong> ${stations.reduce((sum, s) => sum + s.dailyPassengers, 0).toLocaleString()}</div>
          <div><strong>Total Platforms:</strong> ${stations.reduce((sum, s) => sum + s.platforms, 0)}</div>
          <div><strong>Accessibility Coverage:</strong> ${Math.round((stations.filter(s => s.accessibility.length > 0).length / stations.length) * 100)}%</div>
        </div>
      </div>
    </div>
  `;
  
  // Store stations globally for info display
  window.stationsData = stations;
}

function showStationInfo(stationName){
  const station = window.stationsData?.find(s => s.name === stationName);
  if (!station) return;
  
  const panel = document.getElementById('stationInfo');
  panel.style.display='block';
  panel.innerHTML = `
    <div class="card">
      <h3 style="margin: 0 0 16px 0; color: #2c3e50;">${station.name} Station</h3>
      <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px;">
        <div>
          <h4 style="margin: 0 0 8px 0; color: var(--muted); font-size: 0.9rem;">STATION DETAILS</h4>
          <div style="font-size: 0.95rem; line-height: 1.6;">
            <div><strong>Daily Passengers:</strong> ${station.dailyPassengers.toLocaleString()}</div>
            <div><strong>Platforms:</strong> ${station.platforms}</div>
            <div><strong>Coordinates:</strong> ${station.coordinates.lat.toFixed(4)}, ${station.coordinates.lng.toFixed(4)}</div>
          </div>
        </div>
        <div>
          <h4 style="margin: 0 0 8px 0; color: var(--muted); font-size: 0.9rem;">AMENITIES</h4>
          <div style="font-size: 0.95rem; line-height: 1.6;">
            ${station.amenities.map(amenity => `<div>• ${amenity}</div>`).join('')}
          </div>
        </div>
      </div>
      <div style="margin-top: 16px;">
        <h4 style="margin: 0 0 8px 0; color: var(--muted); font-size: 0.9rem;">ACCESSIBILITY FEATURES</h4>
        <div style="display: flex; flex-wrap: wrap; gap: 8px;">
          ${station.accessibility.map(feature => `
            <span style="background: var(--gradient-success); color: white; padding: 4px 8px; border-radius: 12px; font-size: 0.8rem;">
              ${feature}
            </span>
          `).join('')}
        </div>
      </div>
    </div>
  `;
}

function showStationList() {
  const container = document.getElementById('stationNetwork');
  container.style.display = 'grid';
  container.style.gridTemplateColumns = 'repeat(auto-fit, minmax(300px, 1fr))';
}

function showRouteMap() {
  const container = document.getElementById('stationNetwork');
  container.style.display = 'flex';
  container.style.flexDirection = 'column';
  container.style.gap = '8px';
  
  // Create a simple route visualization
  const stations = window.stationsData || [];
  container.innerHTML = `
    <div style="background: rgba(255,255,255,0.1); padding: 16px; border-radius: 12px; margin-bottom: 16px;">
      <h4 style="margin: 0 0 12px 0; color: white;">🚇 KMRL Route Map</h4>
      <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
        ${stations.map((station, index) => `
          <div style="display: flex; align-items: center; gap: 8px;">
            <div style="background: #3498db; color: white; padding: 8px 12px; border-radius: 20px; font-size: 0.9rem; font-weight: bold;">
              ${station.name}
            </div>
            ${index < stations.length - 1 ? '<div style="color: white; font-size: 1.2rem;">→</div>' : ''}
          </div>
        `).join('')}
      </div>
    </div>
    ${stations.map((station, index) => `
      <div class="station-card" onclick="showStationInfo('${station.name}')" style="background: rgba(255,255,255,0.1); padding: 16px; border-radius: 12px; cursor: pointer; transition: all 0.3s ease; backdrop-filter: blur(10px);" onmouseover="this.style.background='rgba(255,255,255,0.2)'" onmouseout="this.style.background='rgba(255,255,255,0.1)'">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
          <h4 style="margin: 0; color: white;">${station.name}</h4>
          <span style="background: rgba(255,255,255,0.3); padding: 4px 8px; border-radius: 12px; font-size: 0.8rem;">Station ${index + 1}</span>
        </div>
        <div style="font-size: 0.9rem; line-height: 1.4;">
          <div style="margin-bottom: 8px;"><strong>📍 Coordinates:</strong> ${station.coordinates.lat.toFixed(4)}, ${station.coordinates.lng.toFixed(4)}</div>
          <div style="margin-bottom: 8px;"><strong>👥 Daily Passengers:</strong> ${station.dailyPassengers.toLocaleString()}</div>
          <div style="margin-bottom: 8px;"><strong>🚉 Platforms:</strong> ${station.platforms}</div>
          <div style="margin-bottom: 8px;"><strong>🏪 Amenities:</strong> ${station.amenities.join(', ')}</div>
          <div><strong>♿ Accessibility:</strong> ${station.accessibility.join(', ')}</div>
        </div>
      </div>
    `).join('')}
  `;
}

// Legacy functions removed - using custom station network view instead

/* Timetable */
async function loadTimetable(){
  showLoading('timetableMetrics');
  
  try {
    const res = await fetch(`${API_ROOT}/api/timetable`).then(r=>r.json()).catch(()=>null);
    const metricsRow = document.getElementById('timetableMetrics');
    metricsRow.innerHTML = '';
    
    const metrics = [
      {label:'AI Optimization Score', value:'94.7%', icon:'fas fa-brain', color:'var(--gradient-primary)'},
      {label:'Efficiency Improvement', value:'+18.3%', icon:'fas fa-chart-line', color:'var(--gradient-success)'},
      {label:'Peak Hour Coverage', value:'96.2%', icon:'fas fa-clock', color:'var(--gradient-info)'},
      {label:'Energy Savings', value:'12.5%', icon:'fas fa-leaf', color:'var(--gradient-success)'}
    ];
    
    metrics.forEach(m=>{
      const el=document.createElement('div');
      el.className='card';
      el.innerHTML=`
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
          <i class="${m.icon}" style="color: ${m.color}; font-size: 1.2rem;"></i>
          <span style="font-size: 0.8rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px;">${m.label}</span>
        </div>
        <div class="value" style="background: ${m.color}; -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;">${m.value}</div>
      `;
      metricsRow.appendChild(el);
    });
    
    // Enhanced Timetable Display
    const slotDiv = document.getElementById('timetableSlots');
    slotDiv.innerHTML = '';
    
    const timetable = res?.slots ?? [
      {time:'05:30', trains:['KMRL-001','KMRL-003'], frequency:'15 min', passengers:'2,500', efficiency:'92%'},
      {time:'06:00', trains:['KMRL-001','KMRL-003','KMRL-007'], frequency:'10 min', passengers:'4,200', efficiency:'94%'},
      {time:'07:00', trains:['KMRL-001','KMRL-003','KMRL-007','KMRL-012'], frequency:'8 min', passengers:'6,800', efficiency:'96%'},
      {time:'08:00', trains:['KMRL-001','KMRL-003','KMRL-007','KMRL-012','KMRL-015'], frequency:'6 min', passengers:'8,500', efficiency:'98%'},
      {time:'09:00', trains:['KMRL-001','KMRL-003','KMRL-007','KMRL-012'], frequency:'8 min', passengers:'5,200', efficiency:'95%'},
      {time:'12:00', trains:['KMRL-001','KMRL-003','KMRL-007'], frequency:'12 min', passengers:'3,800', efficiency:'93%'},
      {time:'17:00', trains:['KMRL-001','KMRL-003','KMRL-007','KMRL-012'], frequency:'8 min', passengers:'6,200', efficiency:'96%'},
      {time:'18:00', trains:['KMRL-001','KMRL-003','KMRL-007','KMRL-012','KMRL-015'], frequency:'6 min', passengers:'7,800', efficiency:'97%'},
      {time:'20:00', trains:['KMRL-001','KMRL-003','KMRL-007'], frequency:'10 min', passengers:'4,500', efficiency:'94%'},
      {time:'22:00', trains:['KMRL-001','KMRL-003'], frequency:'15 min', passengers:'2,100', efficiency:'91%'}
    ];
    
    timetable.forEach(slot => {
      const d = document.createElement('div');
      d.className = 'card';
      d.style.marginBottom = '12px';
      d.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
          <strong style="font-size: 1.1rem; color: #2c3e50;">${slot.time}</strong>
          <span style="background: var(--gradient-primary); color: white; padding: 4px 8px; border-radius: 12px; font-size: 0.8rem;">${slot.efficiency}</span>
        </div>
        <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 12px; font-size: 0.9rem;">
          <div><span style="color: var(--muted);">Frequency:</span> ${slot.frequency}</div>
          <div><span style="color: var(--muted);">Passengers:</span> ${slot.passengers}</div>
          <div><span style="color: var(--muted);">Trains:</span> ${slot.trains.length}</div>
        </div>
        <div style="font-size: 0.9rem;">
          <span style="color: var(--muted);">Active Trains:</span> ${slot.trains.join(', ')}
        </div>
      `;
      slotDiv.appendChild(d);
    });
    
  } catch (error) {
    console.error('Timetable loading error:', error);
    showError('timetableMetrics', 'Failed to load timetable data');
  }
}

/* Passenger Demand */
async function loadPassengerDemand(){
  showLoading('demandMetrics');
  
  try {
    const res = await fetch(`${API_ROOT}/api/demand`).then(r=>r.json()).catch(()=>null);
    const metricsRow = document.getElementById('demandMetrics');
    metricsRow.innerHTML = '';
    
    const metrics = [
      {label:'Peak Hour Demand', value:'8,500', icon:'fas fa-users', color:'var(--gradient-primary)'},
      {label:'Avg Daily Ridership', value:'45,200', icon:'fas fa-chart-bar', color:'var(--gradient-success)'},
      {label:'Weekend Increase', value:'+23%', icon:'fas fa-calendar-weekend', color:'var(--gradient-info)'},
      {label:'Forecast Accuracy', value:'94.2%', icon:'fas fa-brain', color:'var(--gradient-warning)'}
    ];
    
    metrics.forEach(m=>{
      const el=document.createElement('div');
      el.className='card';
      el.innerHTML=`
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
          <i class="${m.icon}" style="color: ${m.color}; font-size: 1.2rem;"></i>
          <span style="font-size: 0.8rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px;">${m.label}</span>
        </div>
        <div class="value" style="background: ${m.color}; -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;">${m.value}</div>
      `;
      metricsRow.appendChild(el);
    });
    
    // Enhanced Demand Chart
    const dctx = document.getElementById('demandChart').getContext('2d');
    if(charts.demand) charts.demand.destroy();
    charts.demand = new Chart(dctx, {
      type:'line',
      data:{
        labels:res?.labels ?? ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],
        datasets:[
          {
            label: 'Historical Demand',
            data:res?.historicalData ?? [4200,4500,4800,4600,5200,3800,3200],
            borderColor: '#3498db',
            backgroundColor: 'rgba(52, 152, 219, 0.1)',
            fill: true,
            tension: 0.4,
            borderWidth: 3,
            pointBackgroundColor: '#3498db',
            pointBorderColor: '#fff',
            pointBorderWidth: 2,
            pointRadius: 6
          },
          {
            label: 'Forecasted Demand',
            data:res?.forecastData ?? [4400,4700,5000,4800,5400,4000,3400],
            borderColor: '#e74c3c',
            backgroundColor: 'rgba(231, 76, 60, 0.1)',
            fill: false,
            tension: 0.4,
            borderWidth: 3,
            borderDash: [5, 5],
            pointBackgroundColor: '#e74c3c',
            pointBorderColor: '#fff',
            pointBorderWidth: 2,
            pointRadius: 6
          }
        ]
      },
      options:{
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'top',
            labels: {
              padding: 20,
              usePointStyle: true
            }
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            grid: { color: 'rgba(0,0,0,0.1)' },
            title: {
              display: true,
              text: 'Passenger Count'
            }
          }
        }
      }
    });
    
  } catch (error) {
    console.error('Passenger demand loading error:', error);
    showError('demandMetrics', 'Failed to load passenger demand data');
  }
}

/* Train Tracking */
async function loadTrainTracking(){
  showLoading('trackingMetrics');
  
  try {
    const res = await fetch(`${API_ROOT}/api/tracking`).then(r=>r.json()).catch(()=>null);
    const metricsRow = document.getElementById('trackingMetrics');
    metricsRow.innerHTML = '';
    
    const metrics = [
      {label:'Active Trains', value:'18', icon:'fas fa-train', color:'var(--gradient-primary)'},
      {label:'On Time', value:'96.8%', icon:'fas fa-clock', color:'var(--gradient-success)'},
      {label:'Avg Speed', value:'45 km/h', icon:'fas fa-tachometer-alt', color:'var(--gradient-info)'},
      {label:'Next Arrival', value:'2 min', icon:'fas fa-hourglass-half', color:'var(--gradient-warning)'}
    ];
    
    metrics.forEach(m=>{
      const el=document.createElement('div');
      el.className='card';
      el.innerHTML=`
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
          <i class="${m.icon}" style="color: ${m.color}; font-size: 1.2rem;"></i>
          <span style="font-size: 0.8rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px;">${m.label}</span>
        </div>
        <div class="value" style="background: ${m.color}; -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;">${m.value}</div>
      `;
      metricsRow.appendChild(el);
    });
    
    // Enhanced Train Tracking List
    const trackingList = document.getElementById('trackingList');
    trackingList.innerHTML = '';
    
    const trains = res?.trains ?? [
      {id:'KMRL-001', station:'Aluva', eta:'2 min', status:'Approaching', speed:'42 km/h', passengers:85, delay:0},
      {id:'KMRL-003', station:'Petta', eta:'5 min', status:'On Time', speed:'38 km/h', passengers:92, delay:0},
      {id:'KMRL-007', station:'Kaloor', eta:'8 min', status:'On Time', speed:'45 km/h', passengers:78, delay:0},
      {id:'KMRL-012', station:'MG Road', eta:'12 min', status:'Delayed', speed:'35 km/h', passengers:88, delay:3},
      {id:'KMRL-015', station:'Maharaja College', eta:'15 min', status:'On Time', speed:'40 km/h', passengers:95, delay:0}
    ];
    
    trains.forEach(t => {
      const d = document.createElement('div');
      d.className = 'card';
      d.style.marginBottom = '12px';
      
      const statusClass = t.status === 'Delayed' ? 'priority-high' : t.status === 'Approaching' ? 'priority-medium' : '';
      const statusColor = t.status === 'Delayed' ? 'var(--danger)' : t.status === 'Approaching' ? 'var(--warning)' : 'var(--success)';
      
      d.innerHTML = `
        <div class="${statusClass}" style="padding-left: 12px;">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
            <strong style="font-size: 1.1rem;">${t.id}</strong>
            <span style="background: ${statusColor}; color: white; padding: 4px 8px; border-radius: 12px; font-size: 0.8rem;">${t.status}</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; margin-bottom: 12px; font-size: 0.9rem;">
            <div><span style="color: var(--muted);">Station:</span> ${t.station}</div>
            <div><span style="color: var(--muted);">ETA:</span> ${t.eta}</div>
            <div><span style="color: var(--muted);">Speed:</span> ${t.speed}</div>
            <div><span style="color: var(--muted);">Passengers:</span> ${t.passengers}</div>
          </div>
          ${t.delay > 0 ? `<div style="color: var(--danger); font-size: 0.9rem;"><strong>Delay:</strong> ${t.delay} minutes</div>` : ''}
        </div>
      `;
      trackingList.appendChild(d);
    });
    
  } catch (error) {
    console.error('Train tracking loading error:', error);
    showError('trackingMetrics', 'Failed to load train tracking data');
  }
}

/* Maximo */
async function loadMaximo(){
  showLoading('maximoSummary');
  
  try {
    const res = await fetch(`${API_ROOT}/api/maximo`).then(r=>r.json()).catch(()=>null);
    
    // Enhanced Maximo Summary
    const maximoSummary = document.getElementById('maximoSummary');
    maximoSummary.innerHTML = `
      <div class="card" style="margin-bottom: 16px;">
        <h3 style="margin: 0 0 16px 0;">IBM Maximo Integration Status</h3>
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px;">
          <div>
            <h4 style="margin: 0 0 8px 0; color: var(--muted); font-size: 0.9rem;">SYSTEM METRICS</h4>
            <div style="font-size: 0.95rem; line-height: 1.6;">
              <div><strong>Work Orders:</strong> ${res?.workOrders ?? 24}</div>
              <div><strong>Assets Managed:</strong> ${res?.assets ?? 156}</div>
              <div><strong>Preventive Tasks:</strong> ${res?.preventiveTasks ?? 18}</div>
              <div><strong>Last Sync:</strong> ${res?.lastSync ?? '2 minutes ago'}</div>
            </div>
          </div>
          <div>
            <h4 style="margin: 0 0 8px 0; color: var(--muted); font-size: 0.9rem;">PERFORMANCE</h4>
            <div style="font-size: 0.95rem; line-height: 1.6;">
              <div><strong>Sync Success Rate:</strong> ${res?.syncRate ?? '99.2%'}</div>
              <div><strong>Data Accuracy:</strong> ${res?.accuracy ?? '98.7%'}</div>
              <div><strong>Response Time:</strong> ${res?.responseTime ?? '1.2s'}</div>
              <div><strong>Uptime:</strong> ${res?.uptime ?? '99.9%'}</div>
            </div>
          </div>
        </div>
      </div>
    `;
    
    // Enhanced AI Recommendations
    const maximoRecs = document.getElementById('maximoRecs');
    maximoRecs.innerHTML = '';
    
    const recommendations = res?.recs ?? [
      {type:'Predictive Maintenance', message:'Train KMRL-012 shows signs of brake wear. Schedule maintenance within 48 hours.', priority:'High', confidence:'94%'},
      {type:'Energy Optimization', message:'Implement regenerative braking on routes with frequent stops to reduce energy consumption by 15%.', priority:'Medium', confidence:'87%'},
      {type:'Schedule Optimization', message:'Adjust peak hour frequency to 5-minute intervals based on passenger demand patterns.', priority:'Medium', confidence:'91%'},
      {type:'Asset Utilization', message:'Redistribute maintenance resources to focus on high-traffic stations during off-peak hours.', priority:'Low', confidence:'82%'}
    ];
    
    recommendations.forEach(rec => {
      const el = document.createElement('div');
      el.className = 'card';
      el.style.marginBottom = '12px';
      
      const priorityClass = `priority-${rec.priority.toLowerCase()}`;
      const priorityColor = rec.priority === 'High' ? 'var(--danger)' : rec.priority === 'Medium' ? 'var(--warning)' : 'var(--info)';
      
      el.innerHTML = `
        <div class="${priorityClass}" style="padding-left: 12px;">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
            <strong style="font-size: 1rem;">${rec.type}</strong>
            <div style="display: flex; gap: 8px;">
              <span style="background: ${priorityColor}; color: white; padding: 4px 8px; border-radius: 12px; font-size: 0.8rem;">${rec.priority}</span>
              <span style="background: var(--gradient-primary); color: white; padding: 4px 8px; border-radius: 12px; font-size: 0.8rem;">${rec.confidence}</span>
            </div>
          </div>
          <div style="font-size: 0.95rem; line-height: 1.4; margin-bottom: 12px;">
            ${rec.message}
          </div>
          <div style="display: flex; gap: 8px;">
            <button class="btn" style="font-size: 0.8rem; padding: 6px 12px; background: var(--gradient-success);" onclick="implementRecommendation('${rec.type}')">Implement</button>
            <button class="btn" style="font-size: 0.8rem; padding: 6px 12px; background: var(--gradient-primary);" onclick="viewRecommendationDetails('${rec.type}')">Details</button>
          </div>
        </div>
      `;
      maximoRecs.appendChild(el);
    });
    
  } catch (error) {
    console.error('Maximo loading error:', error);
    showError('maximoSummary', 'Failed to load Maximo data');
  }
}

function implementRecommendation(type) {
  console.log(`Implementing recommendation: ${type}`);
  alert(`Implementing recommendation: ${type}`);
}

function viewRecommendationDetails(type) {
  console.log(`Viewing details for recommendation: ${type}`);
  alert(`Viewing detailed information for recommendation: ${type}`);
}

/* Realtime WS */
function initRealtime(){
  const wsUrl = ((location.protocol === 'https:') ? 'wss://' : 'ws://') + location.host + '/ws/tracking';
  try {
    const ws = new WebSocket(wsUrl);
    ws.onopen = ()=>console.log('ws open');
    ws.onmessage = (ev)=> {
      const data = JSON.parse(ev.data);
      const el = document.getElementById('trackingList'); el.innerHTML = '';
      (data?.trains ?? []).forEach(t => {
        const d = document.createElement('div'); d.className='card'; d.innerHTML=`<strong>${t.id}</strong> <div>${t.station} | ETA ${t.eta}</div>`; el.appendChild(d)
      });
    };
    ws.onclose = ()=>console.log('ws closed');
  } catch(e){ console.warn('ws init error',e) }
}

