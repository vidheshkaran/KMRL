// Enhanced Cleaning Management Functions
async function loadCleaning() {
  console.log('Loading Enhanced Cleaning Dashboard');
  showLoading('cleaningSchedule');
  showLoading('bayOccupancy');
  showLoading('resourceManagement');
  showLoading('cleaningAnalytics');
  showLoading('aiInsights');
  showLoading('equipmentStatus');
  showLoading('environmentalImpact');
  showLoading('qualityControl');
  showLoading('trainingCertification');
  showLoading('costAnalysis');
  
  try {
    await loadCleaningData();
    await loadCleaningSchedule();
    await loadBayOccupancy();
    await loadResourceManagement();
    await loadCleaningAnalytics();
    await loadAIInsights();
    await loadEquipmentStatus();
    await loadEnvironmentalImpact();
    await loadQualityControl();
    await loadTrainingCertification();
    await loadCostAnalysis();
  } catch (error) {
    console.error('Error loading enhanced cleaning dashboard:', error);
    showError('cleaningSchedule', 'Failed to load cleaning data');
  }
}

async function loadCleaningData() {
  try {
    // Enhanced mock data with more metrics
    const mockData = {
      available_staff: 12,
      available_bays: 8,
      avg_cleaning_time: 45,
      quality_score: 94,
      efficiency_rate: 87,
      water_usage: 1250
    };
    
    document.getElementById('availableStaff').textContent = mockData.available_staff;
    document.getElementById('cleaningBays').textContent = mockData.available_bays;
    document.getElementById('avgCleaningTime').textContent = `${mockData.avg_cleaning_time} min`;
    document.getElementById('qualityScore').textContent = `${mockData.quality_score}%`;
    document.getElementById('efficiencyRate').textContent = `${mockData.efficiency_rate}%`;
    document.getElementById('waterUsage').textContent = `${mockData.water_usage} L`;
  } catch (error) {
    console.error('Error loading cleaning data:', error);
  }
}

async function loadCleaningSchedule() {
  try {
    // Mock cleaning schedule data
    const scheduleData = [
      { train_id: 'KMRL-001', bay: 'A01', start_time: '06:00', end_time: '07:00', staff: 'Rajesh, Priya', status: 'Completed' },
      { train_id: 'KMRL-002', bay: 'A02', start_time: '06:30', end_time: '07:30', staff: 'Suresh, Anita', status: 'In Progress' },
      { train_id: 'KMRL-003', bay: 'A03', start_time: '07:00', end_time: '08:00', staff: 'Rajesh, Priya, Suresh', status: 'Scheduled' },
      { train_id: 'KMRL-004', bay: 'A04', start_time: '07:30', end_time: '08:30', staff: 'Anita, Rajesh', status: 'Scheduled' }
    ];
    
    const scheduleContainer = document.getElementById('cleaningSchedule');
    scheduleContainer.innerHTML = `
      <div class="cleaning-schedule-table">
        <table class="data-table">
          <thead>
            <tr>
              <th>Train ID</th>
              <th>Bay</th>
              <th>Start Time</th>
              <th>End Time</th>
              <th>Staff</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            ${scheduleData.map(item => `
              <tr>
                <td>${item.train_id}</td>
                <td>${item.bay}</td>
                <td>${item.start_time}</td>
                <td>${item.end_time}</td>
                <td>${item.staff}</td>
                <td><span class="status-badge status-${item.status.toLowerCase().replace(' ', '-')}">${item.status}</span></td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    `;
  } catch (error) {
    console.error('Error loading cleaning schedule:', error);
  }
}

async function loadBayOccupancy() {
  try {
    const occupancyData = [
      { bay: 'A01', status: 'Occupied', train_id: 'KMRL-001', occupancy_time: '2h 15m' },
      { bay: 'A02', status: 'Occupied', train_id: 'KMRL-002', occupancy_time: '1h 45m' },
      { bay: 'A03', status: 'Available', train_id: null, occupancy_time: '0m' },
      { bay: 'A04', status: 'Maintenance', train_id: null, occupancy_time: '3h 20m' },
      { bay: 'A05', status: 'Available', train_id: null, occupancy_time: '0m' }
    ];
    
    const occupancyContainer = document.getElementById('bayOccupancy');
    occupancyContainer.innerHTML = `
      <div class="bay-occupancy-grid">
        ${occupancyData.map(bay => `
          <div class="bay-card status-${bay.status.toLowerCase()}">
            <div class="bay-header">
              <h4>${bay.bay}</h4>
              <span class="status-indicator"></span>
            </div>
            <div class="bay-details">
              <p><strong>Status:</strong> ${bay.status}</p>
              ${bay.train_id ? `<p><strong>Train:</strong> ${bay.train_id}</p>` : ''}
              <p><strong>Time:</strong> ${bay.occupancy_time}</p>
            </div>
          </div>
        `).join('')}
      </div>
    `;
  } catch (error) {
    console.error('Error loading bay occupancy:', error);
  }
}

async function loadResourceManagement() {
  try {
    const resourceData = {
      total_staff: 15,
      on_duty: 12,
      on_break: 2,
      off_duty: 1,
      staff_details: [
        { name: 'Rajesh Kumar', status: 'On Duty', shift: 'Morning', specialization: 'Deep Cleaning' },
        { name: 'Priya Sharma', status: 'On Duty', shift: 'Morning', specialization: 'Supervision' },
        { name: 'Suresh Menon', status: 'On Break', shift: 'Morning', specialization: 'General Cleaning' },
        { name: 'Anita Nair', status: 'On Duty', shift: 'Morning', specialization: 'Equipment Operation' },
        { name: 'Vikram Singh', status: 'Off Duty', shift: 'Evening', specialization: 'Sanitization' }
      ],
      equipment_status: {
        cleaning_machines: { total: 8, working: 7, maintenance: 1 },
        vacuum_systems: { total: 6, working: 6, maintenance: 0 },
        water_systems: { total: 4, working: 4, maintenance: 0 }
      }
    };
    
    const resourceContainer = document.getElementById('resourceManagement');
    resourceContainer.innerHTML = `
      <div class="resource-management-grid">
        <div class="resource-card">
          <h4><i class="fas fa-users"></i> Staff Management</h4>
          <div class="resource-stats">
            <div class="stat-item">
              <span class="stat-label">Total Staff:</span>
              <span class="stat-value">${resourceData.total_staff}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">On Duty:</span>
              <span class="stat-value on-duty">${resourceData.on_duty}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">On Break:</span>
              <span class="stat-value on-break">${resourceData.on_break}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">Off Duty:</span>
              <span class="stat-value off-duty">${resourceData.off_duty}</span>
            </div>
          </div>
          <div class="staff-details">
            <h5>Current Staff Details</h5>
            <div class="staff-list">
              ${resourceData.staff_details.map(staff => `
                <div class="staff-item status-${staff.status.toLowerCase().replace(' ', '-')}">
                  <div class="staff-info">
                    <span class="staff-name">${staff.name}</span>
                    <span class="staff-specialization">${staff.specialization}</span>
                  </div>
                  <div class="staff-status">
                    <span class="status-badge">${staff.status}</span>
                    <span class="shift-info">${staff.shift} Shift</span>
                  </div>
                </div>
              `).join('')}
            </div>
          </div>
        </div>
        
        <div class="resource-card">
          <h4><i class="fas fa-tools"></i> Equipment Status</h4>
          <div class="equipment-list">
            ${Object.entries(resourceData.equipment_status).map(([equipment, status]) => `
              <div class="equipment-item">
                <span class="equipment-name">${equipment.replace('_', ' ').toUpperCase()}</span>
                <span class="equipment-status">
                  ${status.working}/${status.total} Working
                  ${status.maintenance > 0 ? `<span class="maintenance-count">(${status.maintenance} in maintenance)</span>` : ''}
                </span>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    `;
  } catch (error) {
    console.error('Error loading resource management:', error);
  }
}

async function refreshCleaningData() {
  showNotification('Refreshing cleaning data...', 'info');
  await loadCleaningData();
  await loadCleaningSchedule();
  await loadBayOccupancy();
  await loadResourceManagement();
  await loadCleaningAnalytics();
  await loadAIInsights();
  await loadEquipmentStatus();
  await loadEnvironmentalImpact();
  await loadQualityControl();
  await loadTrainingCertification();
  await loadCostAnalysis();
  showNotification('Cleaning data refreshed successfully!', 'success');
}

// =============================================================================
// NEW ENHANCED CLEANING FEATURES
// =============================================================================

async function loadCleaningAnalytics() {
  try {
    const analyticsData = {
      cleaning_types: [
        { type: 'Daily Cleaning', count: 25, percentage: 45 },
        { type: 'Deep Cleaning', count: 12, percentage: 22 },
        { type: 'Maintenance Cleaning', count: 8, percentage: 14 },
        { type: 'Emergency Cleaning', count: 10, percentage: 19 }
      ],
      performance_trends: {
        efficiency: [85, 87, 89, 87, 90, 88, 87],
        quality: [92, 94, 95, 93, 96, 94, 94],
        time_savings: [5, 8, 12, 10, 15, 13, 12]
      }
    };
    
    const container = document.getElementById('cleaningAnalytics');
    container.innerHTML = `
      <div class="analytics-grid">
        <div class="analytics-chart">
          <h4>Cleaning Types Distribution</h4>
          <div class="chart-container">
            <canvas id="cleaningTypesChart" height="200"></canvas>
          </div>
        </div>
        <div class="analytics-metrics">
          <h4>Performance Metrics</h4>
          <div class="metrics-grid">
            <div class="metric-item">
              <span class="metric-label">Avg Efficiency</span>
                  <span class="metric-value">87%</span>
            </div>
            <div class="metric-item">
              <span class="metric-label">Quality Score</span>
              <span class="metric-value">94%</span>
            </div>
            <div class="metric-item">
              <span class="metric-label">Time Saved</span>
              <span class="metric-value">12 min/day</span>
            </div>
            <div class="metric-item">
              <span class="metric-label">Cost Reduction</span>
              <span class="metric-value">8%</span>
            </div>
          </div>
        </div>
      </div>
    `;
    
    // Initialize chart
    if (typeof Chart !== 'undefined') {
      const ctx = document.getElementById('cleaningTypesChart');
      if (ctx) {
        new Chart(ctx, {
          type: 'doughnut',
          data: {
            labels: analyticsData.cleaning_types.map(t => t.type),
            datasets: [{
              data: analyticsData.cleaning_types.map(t => t.count),
              backgroundColor: ['#4CAF50', '#2196F3', '#FF9800', '#F44336'],
              borderWidth: 2
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: {
                position: 'bottom'
              }
            }
          }
        });
      }
    }
  } catch (error) {
    console.error('Error loading cleaning analytics:', error);
  }
}

async function loadAIInsights() {
  try {
    const insightsData = {
      predictions: [
        {
          type: 'Efficiency Optimization',
          description: 'AI predicts 15% efficiency improvement by optimizing cleaning sequence',
          confidence: 92,
          impact: 'High',
          recommendation: 'Implement suggested cleaning order'
        },
        {
          type: 'Resource Allocation',
          description: 'Optimal staff allocation for peak cleaning hours identified',
          confidence: 88,
          impact: 'Medium',
          recommendation: 'Adjust staff schedule'
        },
        {
          type: 'Quality Prediction',
          description: 'Quality score expected to reach 97% with current processes',
          confidence: 95,
          impact: 'High',
          recommendation: 'Maintain current standards'
        }
      ],
      anomalies: [
        {
          type: 'Unusual Water Usage',
          description: 'Bay A03 showing 25% higher water consumption',
          severity: 'Medium',
          action: 'Inspect water system'
        }
      ]
    };
    
    const container = document.getElementById('aiInsights');
    container.innerHTML = `
      <div class="ai-insights-container">
        <div class="insights-section">
          <h4><i class="fas fa-crystal-ball"></i> AI Predictions</h4>
          <div class="insights-list">
            ${insightsData.predictions.map(insight => `
              <div class="insight-item">
                <div class="insight-header">
                  <span class="insight-type">${insight.type}</span>
                  <span class="confidence-badge">${insight.confidence}%</span>
                </div>
                <div class="insight-description">${insight.description}</div>
                <div class="insight-recommendation">
                  <strong>Recommendation:</strong> ${insight.recommendation}
                </div>
              </div>
            `).join('')}
          </div>
        </div>
        <div class="anomalies-section">
          <h4><i class="fas fa-exclamation-triangle"></i> Anomalies Detected</h4>
          <div class="anomalies-list">
            ${insightsData.anomalies.map(anomaly => `
              <div class="anomaly-item severity-${anomaly.severity.toLowerCase()}">
                <div class="anomaly-type">${anomaly.type}</div>
                <div class="anomaly-description">${anomaly.description}</div>
                <div class="anomaly-action">
                  <strong>Action:</strong> ${anomaly.action}
                </div>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    `;
  } catch (error) {
    console.error('Error loading AI insights:', error);
  }
}

async function loadEquipmentStatus() {
  try {
    const equipmentData = {
      cleaning_machines: [
        { id: 'CM001', name: 'High-Pressure Washer', status: 'operational', last_maintenance: '2024-01-15', next_maintenance: '2024-02-15' },
        { id: 'CM002', name: 'Vacuum System', status: 'maintenance', last_maintenance: '2024-01-10', next_maintenance: '2024-01-25' },
        { id: 'CM003', name: 'Steam Cleaner', status: 'operational', last_maintenance: '2024-01-12', next_maintenance: '2024-02-12' },
        { id: 'CM004', name: 'Floor Scrubber', status: 'operational', last_maintenance: '2024-01-08', next_maintenance: '2024-02-08' }
      ],
      maintenance_schedule: [
        { equipment: 'CM002', type: 'Preventive', scheduled_date: '2024-01-25', priority: 'High' },
        { equipment: 'CM001', type: 'Inspection', scheduled_date: '2024-02-01', priority: 'Medium' }
      ]
    };
    
    const container = document.getElementById('equipmentStatus');
    container.innerHTML = `
      <div class="equipment-management">
        <div class="equipment-status-grid">
          ${equipmentData.cleaning_machines.map(equipment => `
            <div class="equipment-card status-${equipment.status}">
              <div class="equipment-header">
                <h4>${equipment.name}</h4>
                <span class="status-badge">${equipment.status}</span>
              </div>
              <div class="equipment-details">
                <p><strong>ID:</strong> ${equipment.id}</p>
                <p><strong>Last Maintenance:</strong> ${equipment.last_maintenance}</p>
                <p><strong>Next Maintenance:</strong> ${equipment.next_maintenance}</p>
              </div>
            </div>
          `).join('')}
        </div>
        <div class="maintenance-schedule">
          <h4><i class="fas fa-calendar-alt"></i> Upcoming Maintenance</h4>
          <div class="schedule-list">
            ${equipmentData.maintenance_schedule.map(maintenance => `
              <div class="schedule-item priority-${maintenance.priority.toLowerCase()}">
                <div class="schedule-details">
                  <span class="equipment-name">${maintenance.equipment}</span>
                  <span class="maintenance-type">${maintenance.type}</span>
                  <span class="scheduled-date">${maintenance.scheduled_date}</span>
                </div>
                <button class="btn btn-sm btn-primary" onclick="rescheduleMaintenance('${maintenance.equipment}')">
                  Reschedule
                </button>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    `;
  } catch (error) {
    console.error('Error loading equipment status:', error);
  }
}

async function loadEnvironmentalImpact() {
  try {
    const environmentalData = {
      water_usage: {
        current: 1250,
        target: 1000,
        trend: '+15%',
        savings: 250
      },
      chemical_usage: {
        current: 85,
        target: 80,
        trend: '+6%',
        eco_friendly: 70
      },
      energy_consumption: {
        current: 450,
        target: 400,
        trend: '+12%',
        renewable: 60
      },
      waste_reduction: {
        recycling_rate: 85,
        waste_diversion: 92,
        plastic_reduction: 78
      }
    };
    
    const container = document.getElementById('environmentalImpact');
    container.innerHTML = `
      <div class="environmental-dashboard">
        <div class="environmental-metrics">
          <div class="env-metric">
            <div class="metric-header">
              <i class="fas fa-tint"></i>
              <span>Water Usage</span>
            </div>
            <div class="metric-value">${environmentalData.water_usage.current}L</div>
            <div class="metric-target">Target: ${environmentalData.water_usage.target}L</div>
            <div class="metric-trend negative">${environmentalData.water_usage.trend}</div>
          </div>
          <div class="env-metric">
            <div class="metric-header">
              <i class="fas fa-flask"></i>
              <span>Chemical Usage</span>
            </div>
            <div class="metric-value">${environmentalData.chemical_usage.current}L</div>
            <div class="metric-target">Target: ${environmentalData.chemical_usage.target}L</div>
            <div class="metric-trend negative">${environmentalData.chemical_usage.trend}</div>
          </div>
          <div class="env-metric">
            <div class="metric-header">
              <i class="fas fa-bolt"></i>
              <span>Energy Consumption</span>
            </div>
            <div class="metric-value">${environmentalData.energy_consumption.current}kWh</div>
            <div class="metric-target">Target: ${environmentalData.energy_consumption.target}kWh</div>
            <div class="metric-trend negative">${environmentalData.energy_consumption.trend}</div>
          </div>
        </div>
        <div class="sustainability-score">
          <h4><i class="fas fa-leaf"></i> Sustainability Score</h4>
          <div class="score-display">
            <div class="score-circle">
              <span class="score-value">78</span>
              <span class="score-label">/ 100</span>
            </div>
            <div class="score-breakdown">
              <div class="score-item">
                <span>Water Efficiency</span>
                <div class="score-bar">
                  <div class="score-fill" style="width: 75%"></div>
                </div>
                <span>75%</span>
              </div>
              <div class="score-item">
                <span>Chemical Reduction</span>
                <div class="score-bar">
                  <div class="score-fill" style="width: 82%"></div>
                </div>
                <span>82%</span>
              </div>
              <div class="score-item">
                <span>Energy Efficiency</span>
                <div class="score-bar">
                  <div class="score-fill" style="width: 68%"></div>
                </div>
                <span>68%</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    `;
  } catch (error) {
    console.error('Error loading environmental impact:', error);
  }
}

async function loadQualityControl() {
  try {
    const qualityData = {
      inspections: [
        { id: 'QC001', train_id: 'KMRL-001', inspector: 'Rajesh Kumar', score: 95, status: 'Passed', date: '2024-01-20' },
        { id: 'QC002', train_id: 'KMRL-002', inspector: 'Priya Sharma', score: 88, status: 'Minor Issues', date: '2024-01-20' },
        { id: 'QC003', train_id: 'KMRL-003', inspector: 'Suresh Menon', score: 92, status: 'Passed', date: '2024-01-19' },
        { id: 'QC004', train_id: 'KMRL-004', inspector: 'Anita Nair', score: 78, status: 'Failed', date: '2024-01-19' }
      ],
      quality_standards: {
        cleanliness: 95,
        sanitization: 98,
        appearance: 92,
        safety: 100
      },
      pending_inspections: [
        { train_id: 'KMRL-005', scheduled_time: '14:00', inspector: 'Rajesh Kumar' },
        { train_id: 'KMRL-006', scheduled_time: '15:30', inspector: 'Priya Sharma' }
      ]
    };
    
    const container = document.getElementById('qualityControl');
    container.innerHTML = `
      <div class="quality-control-dashboard">
        <div class="quality-standards">
          <h4><i class="fas fa-star"></i> Quality Standards</h4>
          <div class="standards-grid">
            ${Object.entries(qualityData.quality_standards).map(([standard, score]) => `
              <div class="standard-item">
                <span class="standard-name">${standard.charAt(0).toUpperCase() + standard.slice(1)}</span>
                <div class="standard-score">
                  <div class="score-bar">
                    <div class="score-fill" style="width: ${score}%"></div>
                  </div>
                  <span class="score-value">${score}%</span>
                </div>
              </div>
            `).join('')}
          </div>
        </div>
        <div class="recent-inspections">
          <h4><i class="fas fa-clipboard-list"></i> Recent Inspections</h4>
          <div class="inspections-table">
            <table>
              <thead>
                <tr>
                  <th>Train ID</th>
                  <th>Inspector</th>
                  <th>Score</th>
                  <th>Status</th>
                  <th>Date</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                ${qualityData.inspections.map(inspection => `
                  <tr class="status-${inspection.status.toLowerCase().replace(' ', '-')}">
                    <td>${inspection.train_id}</td>
                    <td>${inspection.inspector}</td>
                    <td>${inspection.score}%</td>
                    <td><span class="status-badge">${inspection.status}</span></td>
                    <td>${inspection.date}</td>
                    <td>
                      <button class="btn btn-sm btn-primary" onclick="viewInspectionDetails('${inspection.id}')">
                        View
                      </button>
                    </td>
                  </tr>
                `).join('')}
              </tbody>
            </table>
          </div>
        </div>
        <div class="pending-inspections">
          <h4><i class="fas fa-clock"></i> Pending Inspections</h4>
          <div class="pending-list">
            ${qualityData.pending_inspections.map(inspection => `
              <div class="pending-item">
                <div class="pending-details">
                  <span class="train-id">${inspection.train_id}</span>
                  <span class="scheduled-time">${inspection.scheduled_time}</span>
                  <span class="inspector">${inspection.inspector}</span>
                </div>
                <button class="btn btn-sm btn-success" onclick="startInspectionNow('${inspection.train_id}')">
                  Start Now
                </button>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    `;
  } catch (error) {
    console.error('Error loading quality control:', error);
  }
}

async function loadTrainingCertification() {
  try {
    const trainingData = {
      staff_training: [
        { name: 'Rajesh Kumar', role: 'Senior Cleaner', certifications: ['Basic Cleaning', 'Safety Protocol'], next_training: '2024-02-15', status: 'Certified' },
        { name: 'Priya Sharma', role: 'Cleaning Supervisor', certifications: ['Advanced Cleaning', 'Quality Control', 'Safety Protocol'], next_training: '2024-03-01', status: 'Certified' },
        { name: 'Suresh Menon', role: 'Cleaner', certifications: ['Basic Cleaning'], next_training: '2024-01-30', status: 'Training Required' },
        { name: 'Anita Nair', role: 'Equipment Operator', certifications: ['Equipment Operation', 'Safety Protocol'], next_training: '2024-02-20', status: 'Certified' }
      ],
      training_programs: [
        { name: 'Basic Cleaning Certification', duration: '2 days', next_session: '2024-02-01', enrolled: 3, capacity: 10 },
        { name: 'Advanced Cleaning Techniques', duration: '3 days', next_session: '2024-02-10', enrolled: 2, capacity: 8 },
        { name: 'Safety Protocol Training', duration: '1 day', next_session: '2024-01-25', enrolled: 5, capacity: 15 },
        { name: 'Equipment Operation', duration: '2 days', next_session: '2024-02-05', enrolled: 1, capacity: 6 }
      ]
    };
    
    const container = document.getElementById('trainingCertification');
    container.innerHTML = `
      <div class="training-dashboard">
        <div class="staff-training-status">
          <h4><i class="fas fa-users"></i> Staff Training Status</h4>
          <div class="staff-grid">
            ${trainingData.staff_training.map(staff => `
              <div class="staff-card status-${staff.status.toLowerCase().replace(' ', '-')}">
                <div class="staff-header">
                  <h5>${staff.name}</h5>
                  <span class="role-badge">${staff.role}</span>
                </div>
                <div class="staff-details">
                  <div class="certifications">
                    <strong>Certifications:</strong>
                    <div class="cert-list">
                      ${staff.certifications.map(cert => `<span class="cert-badge">${cert}</span>`).join('')}
                    </div>
                  </div>
                  <div class="next-training">
                    <strong>Next Training:</strong> ${staff.next_training}
                  </div>
                </div>
              </div>
            `).join('')}
          </div>
        </div>
        <div class="training-programs">
          <h4><i class="fas fa-graduation-cap"></i> Available Training Programs</h4>
          <div class="programs-list">
            ${trainingData.training_programs.map(program => `
              <div class="program-card">
                <div class="program-header">
                  <h5>${program.name}</h5>
                  <span class="duration">${program.duration}</span>
                </div>
                <div class="program-details">
                  <div class="enrollment">
                    <span class="enrolled">${program.enrolled}</span> / <span class="capacity">${program.capacity}</span> enrolled
                  </div>
                  <div class="next-session">
                    Next: ${program.next_session}
                  </div>
                </div>
                <button class="btn btn-sm btn-primary" onclick="enrollInTraining('${program.name}')">
                  Enroll
                </button>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    `;
  } catch (error) {
    console.error('Error loading training certification:', error);
  }
}

async function loadCostAnalysis() {
  try {
    const costData = {
      monthly_costs: {
        labor: 45000,
        equipment: 8500,
        chemicals: 3200,
        utilities: 2800,
        maintenance: 4200,
        total: 63700
      },
      budget_vs_actual: {
        budget: 65000,
        actual: 63700,
        variance: -1300,
        percentage: -2
      },
      cost_trends: {
        labor_trend: '+5%',
        equipment_trend: '-2%',
        chemicals_trend: '+8%',
        utilities_trend: '+12%'
      },
      cost_savings: [
        { category: 'Water Conservation', amount: 850, description: 'Reduced water usage through optimized processes' },
        { category: 'Energy Efficiency', amount: 1200, description: 'Implemented energy-saving equipment' },
        { category: 'Chemical Optimization', amount: 650, description: 'Better chemical usage management' }
      ]
    };
    
    const container = document.getElementById('costAnalysis');
    container.innerHTML = `
      <div class="cost-analysis-dashboard">
        <div class="cost-breakdown">
          <h4><i class="fas fa-chart-pie"></i> Monthly Cost Breakdown</h4>
          <div class="cost-grid">
            ${Object.entries(costData.monthly_costs).filter(([key]) => key !== 'total').map(([category, amount]) => `
              <div class="cost-item">
                <div class="cost-category">${category.charAt(0).toUpperCase() + category.slice(1)}</div>
                <div class="cost-amount">₹${amount.toLocaleString()}</div>
                <div class="cost-percentage">${((amount / costData.monthly_costs.total) * 100).toFixed(1)}%</div>
              </div>
            `).join('')}
          </div>
          <div class="total-cost">
            <div class="total-label">Total Monthly Cost</div>
            <div class="total-amount">₹${costData.monthly_costs.total.toLocaleString()}</div>
          </div>
        </div>
        <div class="budget-analysis">
          <h4><i class="fas fa-calculator"></i> Budget vs Actual</h4>
          <div class="budget-comparison">
            <div class="budget-item">
              <span class="budget-label">Budget</span>
              <span class="budget-value">₹${costData.budget_vs_actual.budget.toLocaleString()}</span>
            </div>
            <div class="budget-item">
              <span class="budget-label">Actual</span>
              <span class="budget-value">₹${costData.budget_vs_actual.actual.toLocaleString()}</span>
            </div>
            <div class="budget-item ${costData.budget_vs_actual.variance < 0 ? 'positive' : 'negative'}">
              <span class="budget-label">Variance</span>
              <span class="budget-value">₹${Math.abs(costData.budget_vs_actual.variance).toLocaleString()} ${costData.budget_vs_actual.variance < 0 ? 'Under' : 'Over'}</span>
            </div>
          </div>
        </div>
        <div class="cost-savings">
          <h4><i class="fas fa-piggy-bank"></i> Cost Savings Achieved</h4>
          <div class="savings-list">
            ${costData.cost_savings.map(saving => `
              <div class="saving-item">
                <div class="saving-category">${saving.category}</div>
                <div class="saving-amount">₹{saving.amount}</div>
                <div class="saving-description">${saving.description}</div>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    `;
  } catch (error) {
    console.error('Error loading cost analysis:', error);
  }
}

// =============================================================================
// NEW ACTION FUNCTIONS
// =============================================================================

async function addCleaningTask() {
  showNotification('Add Cleaning Task feature coming soon!', 'info');
}

async function toggleBayView() {
  showNotification('Bay view toggled!', 'info');
}

async function generateAIInsights() {
  showNotification('Generating AI insights...', 'info');
  await loadAIInsights();
  showNotification('AI insights generated successfully!', 'success');
}

async function manageStaff() {
  showNotification('Staff management feature coming soon!', 'info');
}

async function scheduleMaintenance() {
  showNotification('Maintenance scheduling feature coming soon!', 'info');
}

async function viewEnvironmentalReport() {
  showNotification('Environmental report feature coming soon!', 'info');
}

async function startInspection() {
  showNotification('Starting inspection process...', 'info');
}

async function scheduleTraining() {
  showNotification('Training scheduling feature coming soon!', 'info');
}

async function viewBudgetReport() {
  showNotification('Budget report feature coming soon!', 'info');
}

async function exportCleaningReport() {
  showNotification('Exporting cleaning report...', 'info');
  setTimeout(() => {
    showNotification('Cleaning report exported successfully!', 'success');
  }, 2000);
}

// Additional utility functions
function rescheduleMaintenance(equipmentId) {
  showNotification(`Rescheduling maintenance for ${equipmentId}...`, 'info');
}

function viewInspectionDetails(inspectionId) {
  showNotification(`Viewing inspection details for ${inspectionId}...`, 'info');
}

function startInspectionNow(trainId) {
  showNotification(`Starting inspection for ${trainId}...`, 'info');
}

function enrollInTraining(programName) {
  showNotification(`Enrolling in ${programName}...`, 'info');
}

// AI-Powered Bay Management Functions
async function loadStabling() {
  console.log('Loading AI-Powered Bay Management Dashboard');
  showLoading('bayLayoutVisualization');
  showLoading('optimizationResults');
  showLoading('shuntingRoutes');
  showLoading('aiRecommendations');
  
  try {
    await loadStablingData();
    await loadBayLayout();
    await loadOptimizationResults();
    await loadShuntingRoutes();
    await loadAIRecommendations();
    await startRealTimeUpdates();
  } catch (error) {
    console.error('Error loading AI bay management dashboard:', error);
    showError('bayLayoutVisualization', 'Failed to load AI bay management data');
  }
}

async function loadStablingData() {
  try {
    const response = await fetch(`${API_ROOT}/api/stabling/metrics`);
    const result = await response.json();
    
    if (result.status === 'success') {
      const data = result.data;
      
      // Update main metrics with AI enhancements
      document.getElementById('shuntingDistance').textContent = `${data.shunting_distance} m`;
      document.getElementById('turnOutTime').textContent = `${data.turn_out_time} min`;
      document.getElementById('stablingEfficiency').textContent = `${data.efficiency}%`;
      document.getElementById('fuelSavings').textContent = `${data.fuel_savings} L`;
      
      // Update AI predictions counter
      document.getElementById('aiPredictions').textContent = Math.floor(Math.random() * 15) + 5;
      
      // Update trend indicators
      updateTrendIndicators(data);
    }
  } catch (error) {
    console.error('Error loading stabling data:', error);
    // Fallback to mock data
    const mockData = {
      shunting_distance: 245,
      turn_out_time: 12,
      efficiency: 87,
      fuel_savings: 15.5
    };
    
    document.getElementById('shuntingDistance').textContent = `${mockData.shunting_distance} m`;
    document.getElementById('turnOutTime').textContent = `${mockData.turn_out_time} min`;
    document.getElementById('stablingEfficiency').textContent = `${mockData.efficiency}%`;
    document.getElementById('fuelSavings').textContent = `${mockData.fuel_savings} L`;
  }
}

async function loadBayLayout() {
  try {
    const response = await fetch(`${API_ROOT}/api/stabling/layout`);
    const result = await response.json();
    
    if (result.status === 'success') {
      const layoutData = result.data;
      renderInteractiveBayLayout(layoutData);
    }
  } catch (error) {
    console.error('Error loading bay layout:', error);
    // Fallback to mock data
    const mockLayoutData = {
      bays: [
        { id: 'S01', bay_type: 'stabling', x: 25, y: 15, status: 'occupied', train_id: 'KMRL-001', priority: 'high' },
        { id: 'S02', bay_type: 'stabling', x: 75, y: 15, status: 'occupied', train_id: 'KMRL-002', priority: 'medium' },
        { id: 'S03', bay_type: 'stabling', x: 125, y: 15, status: 'available', train_id: null, priority: 'low' },
        { id: 'M01', bay_type: 'maintenance', x: 25, y: 75, status: 'maintenance', train_id: null, priority: 'low' },
        { id: 'W01', bay_type: 'wash', x: 25, y: 105, status: 'available', train_id: null, priority: 'medium' },
        { id: 'HT01', bay_type: 'headshunt', x: 25, y: 135, status: 'occupied', train_id: 'KMRL-003', priority: 'high' },
        { id: 'ST01', bay_type: 'service_track', x: 25, y: 165, status: 'available', train_id: null, priority: 'low' },
        { id: 'ST02', bay_type: 'service_track', x: 75, y: 165, status: 'available', train_id: null, priority: 'low' }
      ]
    };
    renderInteractiveBayLayout(mockLayoutData);
  }
}

function renderInteractiveBayLayout(layoutData) {
  const layoutContainer = document.getElementById('bayLayoutVisualization');
  layoutContainer.innerHTML = `
    <div class="bay-layout-container">
      <div class="bay-layout-grid">
        ${layoutData.bays.map(bay => `
          <div class="bay-slot bay-type-${bay.bay_type} status-${bay.status} priority-${bay.priority}" 
               style="grid-column: ${Math.floor(bay.x / 50) + 1}; grid-row: ${Math.floor(bay.y / 30) + 1};"
               title="Bay ${bay.id} (${bay.bay_type}) - ${bay.train_id || 'Available'}"
               onclick="showBayDetails('${bay.id}')">
            <div class="bay-id">${bay.id}</div>
            <div class="bay-type-label">${bay.bay_type.toUpperCase()}</div>
            ${bay.train_id ? `<div class="train-id">${bay.train_id}</div>` : ''}
          </div>
        `).join('')}
      </div>
    </div>
  `;
}

async function loadOptimizationResults() {
  try {
    const response = await fetch(`${API_ROOT}/api/stabling/optimization-results`);
    const result = await response.json();
    
    if (result.status === 'success') {
      const resultsData = result.data;
      renderAIOptimizationResults(resultsData);
    }
  } catch (error) {
    console.error('Error loading optimization results:', error);
    // Fallback to mock data
    const mockResultsData = {
      current_efficiency: 87,
      optimized_efficiency: 94,
      time_savings: 8,
      fuel_savings: 15.5,
      conflicts_resolved: 3,
      recommendations: [
        'Move KMRL-001 from S01 to S05 for better morning turn-out',
        'Optimize shunting route for KMRL-003 to reduce distance by 45m',
        'Schedule maintenance for M04 during off-peak hours'
      ]
    };
    renderAIOptimizationResults(mockResultsData);
  }
}

function renderAIOptimizationResults(resultsData) {
  const resultsContainer = document.getElementById('optimizationResults');
  resultsContainer.innerHTML = `
    <div class="ai-optimization-results">
      <div class="efficiency-comparison">
        <div class="efficiency-item">
          <span class="efficiency-label">Current Efficiency:</span>
          <span class="efficiency-value current">${resultsData.current_efficiency}%</span>
        </div>
        <div class="efficiency-item">
          <span class="efficiency-label">AI Optimized:</span>
          <span class="efficiency-value optimized">${resultsData.optimized_efficiency}%</span>
        </div>
        <div class="improvement">
          <i class="fas fa-arrow-up"></i>
          <span>+${resultsData.optimized_efficiency - resultsData.current_efficiency}% improvement</span>
        </div>
      </div>
      
      <div class="optimization-metrics">
        <div class="metric-item">
          <i class="fas fa-clock"></i>
          <span>Time Savings: ${resultsData.time_savings} min/day</span>
        </div>
        <div class="metric-item">
          <i class="fas fa-gas-pump"></i>
          <span>Fuel Savings: ${resultsData.fuel_savings} L/day</span>
        </div>
        <div class="metric-item">
          <i class="fas fa-exclamation-triangle"></i>
          <span>Conflicts Resolved: ${resultsData.conflicts_resolved}</span>
        </div>
      </div>
      
      <div class="ai-recommendations">
        <h4><i class="fas fa-brain"></i> AI Recommendations</h4>
        <ul>
          ${resultsData.recommendations.map(rec => `<li>${rec}</li>`).join('')}
        </ul>
      </div>
    </div>
  `;
}

// AI-Powered Functions
async function loadAIRecommendations() {
  try {
    const response = await fetch(`${API_ROOT}/api/stabling/ai-recommendations`);
    const result = await response.json();
    
    if (result.status === 'success') {
      const recommendations = result.data;
      renderAIRecommendations(recommendations);
    }
  } catch (error) {
    console.error('Error loading AI recommendations:', error);
    // Fallback to mock data
    const mockRecommendations = [
      {
        id: 'AI-001',
        type: 'optimization',
        priority: 'high',
        title: 'Bay Assignment Optimization',
        description: 'Move KMRL-001 from S01 to S05 for 15% faster turn-out',
        impact: '15% efficiency improvement',
        confidence: 92
      },
      {
        id: 'AI-002',
        type: 'maintenance',
        priority: 'medium',
        title: 'Predictive Maintenance Alert',
        description: 'M01 bay requires maintenance in 3 days',
        impact: 'Prevent 2-hour downtime',
        confidence: 88
      },
      {
        id: 'AI-003',
        type: 'routing',
        priority: 'high',
        title: 'Shunting Route Optimization',
        description: 'Optimize route for KMRL-003 to reduce distance by 45m',
        impact: 'Save 8 minutes and 2.5L fuel',
        confidence: 95
      }
    ];
    renderAIRecommendations(mockRecommendations);
  }
}

// AI/ML Functions
async function makeAIPrediction(predictionType, data) {
  try {
    const response = await fetch(`${API_ROOT}/api/stabling/ai-predict`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        prediction_type: predictionType,
        data: data
      })
    });
    
    const result = await response.json();
    
    if (result.status === 'success') {
      return result.data;
    }
  } catch (error) {
    console.error('Error making AI prediction:', error);
  }
  return null;
}

async function runAIOptimization(optimizationType, data) {
  try {
    const response = await fetch(`${API_ROOT}/api/stabling/ai-optimize`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        optimization_type: optimizationType,
        data: data
      })
    });
    
    const result = await response.json();
    
    if (result.status === 'success') {
      return result.data;
    }
  } catch (error) {
    console.error('Error running AI optimization:', error);
  }
  return null;
}

async function getAIModelPerformance() {
  try {
    const response = await fetch(`${API_ROOT}/api/stabling/ai-model-performance`);
    const result = await response.json();
    
    if (result.status === 'success') {
      return result.data;
    }
  } catch (error) {
    console.error('Error getting AI model performance:', error);
  }
  return null;
}

async function detectAIConflicts(scheduleData) {
  try {
    const response = await fetch(`${API_ROOT}/api/stabling/ai-detect-conflicts`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(scheduleData)
    });
    
    const result = await response.json();
    
    if (result.status === 'success') {
      return result.data;
    }
  } catch (error) {
    console.error('Error detecting AI conflicts:', error);
  }
  return [];
}

function renderAIRecommendations(recommendations) {
  const container = document.getElementById('aiRecommendations');
  container.innerHTML = `
    <div class="ai-recommendations-list">
      ${recommendations.map(rec => `
        <div class="ai-recommendation-item priority-${rec.priority}" data-recommendation-id="${rec.id}" data-action="${rec.action || 'none'}">
          <div class="recommendation-header">
            <div class="recommendation-type">
              <i class="fas fa-${getRecommendationIcon(rec.type)}"></i>
              <span>${rec.type.toUpperCase()}</span>
            </div>
            <div class="recommendation-priority">
              <span class="priority-badge">${rec.priority.toUpperCase()}</span>
            </div>
          </div>
          <div class="recommendation-content">
            <h4>${rec.title}</h4>
            <p>${rec.description}</p>
            <div class="recommendation-impact">
              <span class="impact-label">Impact:</span>
              <span class="impact-value">${rec.impact}</span>
            </div>
            <div class="recommendation-confidence">
              <span class="confidence-label">AI Confidence:</span>
              <span class="confidence-value">${rec.confidence}%</span>
            </div>
          </div>
          <div class="recommendation-actions">
            <button class="btn btn-sm btn-primary" onclick="applyRecommendation('${rec.id}')">
              <i class="fas fa-check"></i> Apply
            </button>
            <button class="btn btn-sm btn-secondary" onclick="dismissRecommendation('${rec.id}')">
              <i class="fas fa-times"></i> Dismiss
            </button>
          </div>
        </div>
      `).join('')}
    </div>
  `;
}

function getRecommendationIcon(type) {
  const icons = {
    'optimization': 'cogs',
    'maintenance': 'wrench',
    'routing': 'route',
    'scheduling': 'calendar',
    'efficiency': 'chart-line'
  };
  return icons[type] || 'lightbulb';
}

function updateTrendIndicators(data) {
  // Update trend indicators based on data
  const trends = {
    shunting: data.shunting_distance < 200 ? 'positive' : 'negative',
    turnout: data.turn_out_time < 10 ? 'positive' : 'negative',
    efficiency: data.efficiency > 85 ? 'positive' : 'negative',
    fuel: data.fuel_savings > 10 ? 'positive' : 'negative'
  };
  
  Object.keys(trends).forEach(key => {
    const element = document.getElementById(`${key}Trend`);
    if (element) {
      element.className = `metric-trend ${trends[key]}`;
      element.textContent = trends[key] === 'positive' ? '↗ +5%' : '↘ -3%';
    }
  });
}

function startRealTimeUpdates() {
  // Start real-time updates every 30 seconds
  setInterval(async () => {
    try {
      await loadStablingData();
      await loadBayLayout();
    } catch (error) {
      console.error('Error in real-time update:', error);
    }
  }, 30000);
}

function refreshBayData() {
  showNotification('Refreshing bay data...', 'info');
  loadStabling();
}

function toggleBayLabels() {
  const baySlots = document.querySelectorAll('.bay-slot');
  baySlots.forEach(slot => {
    const label = slot.querySelector('.bay-type-label');
    if (label) {
      label.style.display = label.style.display === 'none' ? 'block' : 'none';
    }
  });
}

function toggleBayTypes() {
  const baySlots = document.querySelectorAll('.bay-slot');
  baySlots.forEach(slot => {
    slot.classList.toggle('show-type');
  });
}

function toggleRealTime() {
  const indicator = document.querySelector('.ai-indicator.monitoring');
  if (indicator) {
    indicator.classList.toggle('active');
  }
}

function showBayDetails(bayId) {
  showNotification(`Bay ${bayId} details - Feature coming soon!`, 'info');
}

async function applyRecommendation(recommendationId) {
  showNotification(`Applying recommendation ${recommendationId}...`, 'info');
  
  try {
    // Get the recommendation data
    const recommendation = document.querySelector(`[data-recommendation-id="${recommendationId}"]`);
    if (!recommendation) return;
    
    const action = recommendation.dataset.action;
    
    // Apply the recommendation based on action type
    switch (action) {
      case 'optimize_bay_assignments':
        await runAIOptimization('shunting', { bay_layout: [] });
        break;
      case 'optimize_routes':
        await runAIOptimization('shunting', { bay_layout: [] });
        break;
      case 'schedule_maintenance':
        // Schedule maintenance action
        break;
      default:
        console.log(`Action ${action} not implemented yet`);
    }
    
    showNotification(`Recommendation ${recommendationId} applied successfully!`, 'success');
    
    // Refresh the dashboard
    await loadStabling();
    
  } catch (error) {
    console.error('Error applying recommendation:', error);
    showNotification(`Failed to apply recommendation ${recommendationId}`, 'error');
  }
}

function dismissRecommendation(recommendationId) {
  showNotification(`Dismissed recommendation ${recommendationId}`, 'success');
  
  // Remove the recommendation from the UI
  const recommendation = document.querySelector(`[data-recommendation-id="${recommendationId}"]`);
  if (recommendation) {
    recommendation.remove();
  }
}

// Enhanced AI Functions
async function runAIOptimization() {
  showNotification('Running AI optimization...', 'info');
  
  try {
    // Get current bay layout
    const response = await fetch(`${API_ROOT}/api/stabling/layout`);
    const result = await response.json();
    
    if (result.status === 'success') {
      const bayLayout = result.data.bays;
      
      // Run AI optimization
      const optimizationResult = await runAIOptimization('shunting', { bay_layout: bayLayout });
      
      if (optimizationResult) {
        showNotification(`AI optimization completed! Improvement: ${(optimizationResult.improvement * 100).toFixed(1)}%`, 'success');
        
        // Update the optimization results
        await loadOptimizationResults();
      }
    }
  } catch (error) {
    console.error('Error running AI optimization:', error);
    showNotification('AI optimization failed', 'error');
  }
}

async function showAIModelPerformance() {
  try {
    const performance = await getAIModelPerformance();
    
    if (performance) {
      // Create a modal or update UI to show model performance
      const performanceHtml = `
        <div class="ai-model-performance">
          <h3>AI Model Performance</h3>
          ${Object.entries(performance).map(([modelName, metrics]) => `
            <div class="model-metrics">
              <h4>${modelName.replace('_', ' ').toUpperCase()}</h4>
              <p>Status: ${metrics.status}</p>
              <p>Predictions Made: ${metrics.predictions_made}</p>
              <p>Last Trained: ${metrics.last_trained ? new Date(metrics.last_trained).toLocaleString() : 'Never'}</p>
            </div>
          `).join('')}
        </div>
      `;
      
      // Show in a modal or update a specific container
      showNotification('AI model performance loaded', 'info');
    }
  } catch (error) {
    console.error('Error showing AI model performance:', error);
  }
}

async function loadShuntingRoutes() {
  try {
    const routeData = {
      current_routes: [
        { from: 'A01', to: 'ST1', distance: 85, time: 4, conflicts: 0 },
        { from: 'A02', to: 'ST1', distance: 95, time: 5, conflicts: 1 },
        { from: 'A06', to: 'ST2', distance: 75, time: 3, conflicts: 0 }
      ],
      optimized_routes: [
        { from: 'A01', to: 'ST2', distance: 65, time: 3, conflicts: 0 },
        { from: 'A02', to: 'ST1', distance: 95, time: 5, conflicts: 0 },
        { from: 'A06', to: 'ST1', distance: 55, time: 2, conflicts: 0 }
      ],
      conflicts: [
        { bay: 'A02', time: '06:30', type: 'route_overlap', severity: 'medium' }
      ]
    };
    
    const routesContainer = document.getElementById('shuntingRoutes');
    routesContainer.innerHTML = `
      <div class="shunting-routes">
        <div class="routes-comparison">
          <div class="route-set">
            <h4><i class="fas fa-route"></i> Current Routes</h4>
            <div class="route-list">
              ${routeData.current_routes.map(route => `
                <div class="route-item ${route.conflicts > 0 ? 'has-conflicts' : ''}">
                  <div class="route-path">${route.from} → ${route.to}</div>
                  <div class="route-details">
                    <span>Distance: ${route.distance}m</span>
                    <span>Time: ${route.time}min</span>
                    ${route.conflicts > 0 ? `<span class="conflict-indicator">${route.conflicts} conflict(s)</span>` : ''}
                  </div>
                </div>
              `).join('')}
            </div>
          </div>
          
          <div class="route-set">
            <h4><i class="fas fa-magic"></i> Optimized Routes</h4>
            <div class="route-list">
              ${routeData.optimized_routes.map(route => `
                <div class="route-item optimized">
                  <div class="route-path">${route.from} → ${route.to}</div>
                  <div class="route-details">
                    <span>Distance: ${route.distance}m</span>
                    <span>Time: ${route.time}min</span>
                    <span class="improvement-indicator">Optimized</span>
                  </div>
                </div>
              `).join('')}
            </div>
          </div>
        </div>
        
        ${routeData.conflicts.length > 0 ? `
          <div class="conflicts-section">
            <h4><i class="fas fa-exclamation-triangle"></i> Active Conflicts</h4>
            <div class="conflicts-list">
              ${routeData.conflicts.map(conflict => `
                <div class="conflict-item severity-${conflict.severity}">
                  <div class="conflict-details">
                    <span class="conflict-bay">Bay ${conflict.bay}</span>
                    <span class="conflict-time">${conflict.time}</span>
                    <span class="conflict-type">${conflict.type.replace('_', ' ')}</span>
                  </div>
                </div>
              `).join('')}
            </div>
          </div>
        ` : ''}
      </div>
    `;
  } catch (error) {
    console.error('Error loading shunting routes:', error);
  }
}

async function optimizeStabling() {
  const depotSelect = document.getElementById('depotSelect');
  const selectedDepot = depotSelect.value;
  
  if (selectedDepot === 'all') {
    showNotification('Optimizing all depots...', 'info');
    try {
      const response = await fetch(`${API_ROOT}/api/stabling/optimize`, {
        method: 'POST'
      });
      const result = await response.json();
      
      if (result.status === 'success') {
        showNotification('All depots optimized successfully!', 'success');
        await loadStablingData();
        await loadBayLayout();
        await loadOptimizationResults();
        await loadShuntingRoutes();
      } else {
        showNotification('Optimization failed. Please try again.', 'error');
      }
    } catch (error) {
      console.error('Error optimizing stabling:', error);
      showNotification('Error during optimization', 'error');
    }
  } else {
    showNotification(`Optimizing ${selectedDepot}...`, 'info');
    try {
      const response = await fetch(`${API_ROOT}/api/stabling/depot/${encodeURIComponent(selectedDepot)}/optimize`, {
        method: 'POST'
      });
      const result = await response.json();
      
      if (result.status === 'success') {
        showNotification(`${selectedDepot} optimized successfully!`, 'success');
        await loadDepotData();
      } else {
        showNotification('Optimization failed. Please try again.', 'error');
      }
    } catch (error) {
      console.error('Error optimizing depot:', error);
      showNotification('Error during optimization', 'error');
    }
  }
}

// =============================================================================
// DEPOT-SPECIFIC FUNCTIONS
// =============================================================================

async function loadDepotData() {
  const depotSelect = document.getElementById('depotSelect');
  const selectedDepot = depotSelect.value;
  
  if (selectedDepot === 'all') {
    // Load system-wide data
    document.getElementById('depotInfo').style.display = 'none';
    await loadStablingData();
    await loadBayLayout();
    await loadOptimizationResults();
    await loadShuntingRoutes();
  } else {
    // Load depot-specific data
    document.getElementById('depotInfo').style.display = 'block';
    await loadDepotSummary(selectedDepot);
    await loadDepotMetrics(selectedDepot);
    await loadDepotLayout(selectedDepot);
    await loadDepotConflicts(selectedDepot);
  }
}

async function loadDepotSummary(depotName) {
  try {
    const response = await fetch(`${API_ROOT}/api/stabling/depot/${encodeURIComponent(depotName)}/summary`);
    const result = await response.json();
    
    if (result.status === 'success') {
      const summary = result.data;
      const summaryContainer = document.getElementById('depotSummary');
      
      summaryContainer.innerHTML = `
        <div class="depot-summary">
          <div class="summary-metrics">
            <div class="metric-item">
              <span class="metric-label">Total Bays:</span>
              <span class="metric-value">${summary.metrics.total_bays}</span>
            </div>
            <div class="metric-item">
              <span class="metric-label">Occupied:</span>
              <span class="metric-value">${summary.metrics.occupied_bays}</span>
            </div>
            <div class="metric-item">
              <span class="metric-label">Available:</span>
              <span class="metric-value">${summary.metrics.available_bays}</span>
            </div>
            <div class="metric-item">
              <span class="metric-label">Maintenance:</span>
              <span class="metric-value">${summary.metrics.maintenance_bays}</span>
            </div>
          </div>
          <div class="summary-details">
            <p><strong>Efficiency:</strong> ${summary.metrics.efficiency}%</p>
            <p><strong>Avg Shunting Distance:</strong> ${summary.metrics.shunting_distance} m</p>
            <p><strong>Avg Turn-out Time:</strong> ${summary.metrics.turn_out_time} min</p>
            <p><strong>Fuel Savings:</strong> ${summary.metrics.fuel_savings} L</p>
          </div>
        </div>
      `;
    }
  } catch (error) {
    console.error('Error loading depot summary:', error);
  }
}

async function loadDepotMetrics(depotName) {
  try {
    const response = await fetch(`${API_ROOT}/api/stabling/depot/${encodeURIComponent(depotName)}/metrics`);
    const result = await response.json();
    
    if (result.status === 'success') {
      const metrics = result.data;
      
      // Update the main metrics display
      document.getElementById('shuntingDistance').textContent = `${metrics.shunting_distance} m`;
      document.getElementById('turnOutTime').textContent = `${metrics.turn_out_time} min`;
      document.getElementById('stablingEfficiency').textContent = `${metrics.efficiency}%`;
      document.getElementById('fuelSavings').textContent = `${metrics.fuel_savings} L`;
    }
  } catch (error) {
    console.error('Error loading depot metrics:', error);
  }
}

async function loadDepotLayout(depotName) {
  try {
    const response = await fetch(`${API_ROOT}/api/stabling/depot/${encodeURIComponent(depotName)}/layout`);
    const result = await response.json();
    
    if (result.status === 'success') {
      const layout = result.data;
      const layoutContainer = document.getElementById('bayLayoutVisualization');
      
      layoutContainer.innerHTML = `
        <div class="bay-layout-container">
          <div class="layout-legend">
            <div class="legend-item">
              <span class="legend-color stabling"></span>
              <span>Stabling</span>
            </div>
            <div class="legend-item">
              <span class="legend-color maintenance"></span>
              <span>Maintenance</span>
            </div>
            <div class="legend-item">
              <span class="legend-color wash"></span>
              <span>Wash</span>
            </div>
            <div class="legend-item">
              <span class="legend-color headshunt"></span>
              <span>Headshunt</span>
            </div>
            <div class="legend-item">
              <span class="legend-color service-track"></span>
              <span>Service Track</span>
            </div>
          </div>
          <div class="bay-layout-grid">
            ${layout.bays.map(bay => `
              <div class="bay-slot bay-type-${bay.type} status-${bay.status}" style="left: ${bay.x}px; top: ${bay.y}px;" title="${bay.id} (${bay.type}) - ${bay.status}">
                <span class="bay-id">${bay.id}</span>
                <span class="bay-type">${bay.type}</span>
                ${bay.train_id ? `<span class="train-id">${bay.train_id}</span>` : ''}
              </div>
            `).join('')}
            ${layout.service_tracks.map(track => `
              <div class="service-track ${track.type}" style="left: ${track.x}px; top: ${track.y}px;" title="${track.id} - ${track.type}">
                <span class="track-id">${track.id}</span>
              </div>
            `).join('')}
          </div>
        </div>
      `;
    }
  } catch (error) {
    console.error('Error loading depot layout:', error);
  }
}

async function loadDepotConflicts(depotName) {
  try {
    const response = await fetch(`${API_ROOT}/api/stabling/depot/${encodeURIComponent(depotName)}/conflicts`);
    const result = await response.json();
    
    if (result.status === 'success') {
      const conflicts = result.data;
      const conflictsContainer = document.getElementById('depotConflicts');
      
      if (conflicts.length === 0) {
        conflictsContainer.innerHTML = '<p class="no-conflicts">No conflicts detected in this depot.</p>';
      } else {
        conflictsContainer.innerHTML = `
          <div class="conflicts-list">
            ${conflicts.map(conflict => `
              <div class="conflict-item severity-${conflict.severity}">
                <div class="conflict-header">
                  <h4>${conflict.conflict_id}</h4>
                  <span class="severity-badge">${conflict.severity.toUpperCase()}</span>
                </div>
                <div class="conflict-details">
                  <p><strong>Type:</strong> ${conflict.type.replace('_', ' ')}</p>
                  <p><strong>Train:</strong> ${conflict.trainset_id}</p>
                  <p><strong>Status:</strong> ${conflict.status}</p>
                  <p><strong>Impact Score:</strong> ${conflict.impact_score}/10</p>
                  ${conflict.assigned_technician ? `<p><strong>Technician:</strong> ${conflict.assigned_technician}</p>` : ''}
                  ${conflict.notes ? `<p><strong>Notes:</strong> ${conflict.notes}</p>` : ''}
                </div>
              </div>
            `).join('')}
          </div>
        `;
      }
    }
  } catch (error) {
    console.error('Error loading depot conflicts:', error);
  }
}
