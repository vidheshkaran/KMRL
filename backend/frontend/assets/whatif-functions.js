// What If Analysis Functions
let currentScenario = null;
let scenarioHistory = [];

async function loadWhatIf() {
  console.log('🔮 Loading What If Analysis...');
  
  try {
    // Load current metrics
    await loadCurrentMetrics();
    
    // Load scenario history
    loadScenarioHistory();
    
    // Setup scenario type selector
    setupScenarioTypeSelector();
    
    console.log('✅ What If Analysis loaded successfully');
  } catch (error) {
    console.error('❌ Error loading What If Analysis:', error);
  }
}

async function loadCurrentMetrics() {
  try {
    // Fetch current system metrics from What If API
    const response = await fetch(`${API_ROOT}/api/whatif/current-metrics`);
    const data = await response.json();
    
    if (data.status === 'success') {
      displayCurrentMetrics(data.metrics);
    } else {
      throw new Error('Failed to load current metrics');
    }
  } catch (error) {
    console.error('Error loading current metrics:', error);
    // Fallback to mock data
    const fallbackMetrics = {
      fleet: { operational_trains: 23, efficiency_score: 87.5 },
      demand: { daily_passengers: 45000, satisfaction_score: 4.2 },
      energy: { daily_consumption: 125000, cost_per_day: 45000 },
      weather: { temperature: 28.5, humidity: 75, impact_factor: 1.02 }
    };
    displayCurrentMetrics(fallbackMetrics);
  }
}

function displayCurrentMetrics(metrics) {
  const container = document.getElementById('currentMetrics');
  if (!container) return;
  
  console.log('🔄 Updating Current State with new layout (label above, value below) -', new Date().toLocaleTimeString());
  
  // Ensure all metrics have fallback values
  const safeMetrics = {
    fleet: {
      operational_trains: metrics.fleet?.operational_trains ?? 19,
      efficiency_score: metrics.fleet?.efficiency_score ?? 87.5
    },
    demand: {
      daily_passengers: metrics.demand?.daily_passengers ?? 40608,
      satisfaction_score: metrics.demand?.satisfaction_score ?? 4.2
    },
    energy: {
      daily_consumption: metrics.energy?.daily_consumption ?? 125471,
      cost_per_day: metrics.energy?.cost_per_day ?? 48686
    }
  };
  
  container.innerHTML = `
    <div class="metric-card" style="display: flex; flex-direction: column; text-align: center;">
      <div class="metric-label" style="font-size: 0.8rem; color: #4a5568; font-weight: 500; margin-bottom: 8px;">Operational Trains</div>
      <div class="metric-value" style="font-size: 1.5rem; font-weight: 700; color: var(--accent);">${safeMetrics.fleet.operational_trains}</div>
    </div>
    <div class="metric-card" style="display: flex; flex-direction: column; text-align: center;">
      <div class="metric-label" style="font-size: 0.8rem; color: #4a5568; font-weight: 500; margin-bottom: 8px;">Daily Passengers</div>
      <div class="metric-value" style="font-size: 1.5rem; font-weight: 700; color: var(--accent);">${safeMetrics.demand.daily_passengers.toLocaleString()}</div>
    </div>
    <div class="metric-card" style="display: flex; flex-direction: column; text-align: center;">
      <div class="metric-label" style="font-size: 0.8rem; color: #4a5568; font-weight: 500; margin-bottom: 8px;">Energy (kWh)</div>
      <div class="metric-value" style="font-size: 1.5rem; font-weight: 700; color: var(--accent);">${safeMetrics.energy.daily_consumption.toLocaleString()}</div>
    </div>
    <div class="metric-card" style="display: flex; flex-direction: column; text-align: center;">
      <div class="metric-label" style="font-size: 0.8rem; color: #4a5568; font-weight: 500; margin-bottom: 8px;">Daily Cost</div>
      <div class="metric-value" style="font-size: 1.5rem; font-weight: 700; color: var(--accent);">₹${safeMetrics.energy.cost_per_day.toLocaleString()}</div>
    </div>
    <div class="metric-card" style="display: flex; flex-direction: column; text-align: center;">
      <div class="metric-label" style="font-size: 0.8rem; color: #4a5568; font-weight: 500; margin-bottom: 8px;">Efficiency Score</div>
      <div class="metric-value" style="font-size: 1.5rem; font-weight: 700; color: var(--accent);">${safeMetrics.fleet.efficiency_score}%</div>
    </div>
    <div class="metric-card" style="display: flex; flex-direction: column; text-align: center;">
      <div class="metric-label" style="font-size: 0.8rem; color: #4a5568; font-weight: 500; margin-bottom: 8px;">Satisfaction</div>
      <div class="metric-value" style="font-size: 1.5rem; font-weight: 700; color: var(--accent);">${safeMetrics.demand.satisfaction_score.toFixed(1)}/5</div>
    </div>
  `;
}

function setupScenarioTypeSelector() {
  const scenarioType = document.getElementById('scenarioType');
  if (scenarioType) {
    scenarioType.addEventListener('change', loadScenarioTemplate);
  }
}

function loadScenarioTemplate() {
  const scenarioType = document.getElementById('scenarioType').value;
  const parametersContainer = document.getElementById('scenarioParameters');
  
  if (!parametersContainer) return;
  
  const templates = {
    fleet: {
      title: 'Fleet Operations Scenario',
      parameters: [
        { name: 'trains_added', label: 'Additional Trains', type: 'number', min: 0, max: 10, default: 2 },
        { name: 'maintenance_schedule', label: 'Maintenance Schedule', type: 'select', options: ['Current', 'Aggressive', 'Conservative'], default: 'Current' },
        { name: 'efficiency_target', label: 'Efficiency Target (%)', type: 'number', min: 70, max: 95, default: 90 }
      ]
    },
    demand: {
      title: 'Passenger Demand Scenario',
      parameters: [
        { name: 'demand_increase', label: 'Demand Increase (%)', type: 'number', min: 0, max: 50, default: 15 },
        { name: 'peak_hour_factor', label: 'Peak Hour Factor', type: 'number', min: 1.0, max: 2.0, step: 0.1, default: 1.3 },
        { name: 'service_frequency', label: 'Service Frequency (min)', type: 'number', min: 2, max: 15, default: 5 }
      ]
    },
    weather: {
      title: 'Weather Impact Scenario',
      parameters: [
        { name: 'temperature_change', label: 'Temperature Change (°C)', type: 'number', min: -10, max: 10, default: 5 },
        { name: 'humidity_change', label: 'Humidity Change (%)', type: 'number', min: -30, max: 30, default: 10 },
        { name: 'weather_condition', label: 'Weather Condition', type: 'select', options: ['Sunny', 'Rainy', 'Stormy', 'Foggy'], default: 'Rainy' }
      ]
    },
    maintenance: {
      title: 'Maintenance Schedule Scenario',
      parameters: [
        { name: 'maintenance_frequency', label: 'Maintenance Frequency', type: 'select', options: ['Current', 'Weekly', 'Bi-weekly', 'Monthly'], default: 'Current' },
        { name: 'preventive_ratio', label: 'Preventive Maintenance (%)', type: 'number', min: 50, max: 90, default: 75 },
        { name: 'budget_increase', label: 'Budget Increase (%)', type: 'number', min: 0, max: 100, default: 20 }
      ]
    },
    energy: {
      title: 'Energy Consumption Scenario',
      parameters: [
        { name: 'renewable_target', label: 'Renewable Energy Target (%)', type: 'number', min: 20, max: 80, default: 40 },
        { name: 'efficiency_improvement', label: 'Efficiency Improvement (%)', type: 'number', min: 0, max: 30, default: 10 },
        { name: 'peak_shaving', label: 'Peak Shaving Strategy', type: 'select', options: ['None', 'Moderate', 'Aggressive'], default: 'Moderate' }
      ]
    },
    timetable: {
      title: 'Timetable Changes Scenario',
      parameters: [
        { name: 'frequency_change', label: 'Frequency Change (%)', type: 'number', min: -30, max: 30, default: 10 },
        { name: 'operating_hours', label: 'Operating Hours Extension', type: 'select', options: ['Current', '+1 Hour', '+2 Hours', '+3 Hours'], default: 'Current' },
        { name: 'weekend_service', label: 'Weekend Service Level', type: 'select', options: ['Current', 'Enhanced', 'Reduced'], default: 'Current' }
      ]
    },
    scheduled_maintenance: {
      title: 'Scheduled Track/Route Maintenance',
      parameters: [
        { name: 'section', label: 'Section/Route ID', type: 'text', default: 'Aluva–Edappally' },
        { name: 'duration_hours', label: 'Duration (hours)', type: 'number', min: 1, max: 24, default: 8 },
        { name: 'demand_impact', label: 'Demand Impact', type: 'select', options: ['Low', 'Medium', 'High'], default: 'Medium' }
      ]
    },
    custom: {
      title: 'Custom Scenario',
      parameters: [
        { name: 'custom_parameter_1', label: 'Custom Parameter 1', type: 'text', default: '' },
        { name: 'custom_parameter_2', label: 'Custom Parameter 2', type: 'number', default: 0 },
        { name: 'custom_parameter_3', label: 'Custom Parameter 3', type: 'select', options: ['Option A', 'Option B', 'Option C'], default: 'Option A' }
      ]
    }
  };
  
  if (!scenarioType || !templates[scenarioType]) {
    parametersContainer.innerHTML = '<p style="text-align: center; color: #4a5568; padding: 20px;">Select a scenario type to configure parameters</p>';
    return;
  }
  
  const template = templates[scenarioType];
  
  parametersContainer.innerHTML = `
    <h4 style="margin: 0 0 16px 0; color: #1a202c;">${template.title}</h4>
    ${template.parameters.map(param => `
      <div class="parameter-group">
        <label for="${param.name}">${param.label}:</label>
        ${param.type === 'select' ? `
          <select id="${param.name}" name="${param.name}">
            ${param.options.map(option => `<option value="${option}" ${option === param.default ? 'selected' : ''}>${option}</option>`).join('')}
          </select>
        ` : param.type === 'number' ? `
          <input type="number" id="${param.name}" name="${param.name}" 
                 ${param.min !== undefined ? `min="${param.min}"` : ''} 
                 ${param.max !== undefined ? `max="${param.max}"` : ''} 
                 ${param.step !== undefined ? `step="${param.step}"` : ''} 
                 value="${param.default}" />
        ` : `
          <input type="text" id="${param.name}" name="${param.name}" value="${param.default}" />
        `}
      </div>
    `).join('')}
  `;
}

async function runScenarioAnalysis() {
  const scenarioType = document.getElementById('scenarioType').value;
  if (!scenarioType) {
    showNotification('Please select a scenario type first', 'warning');
    return;
  }
  
  showLoading('scenarioImpact');
  
  try {
    // Collect scenario parameters
    const parameters = {};
    const parameterInputs = document.querySelectorAll('#scenarioParameters input, #scenarioParameters select');
    parameterInputs.forEach(input => {
      parameters[input.name] = input.type === 'number' ? parseFloat(input.value) : input.value;
    });
    
    // Create scenario object
    currentScenario = {
      type: scenarioType,
      parameters: parameters,
      timestamp: new Date().toISOString(),
      id: Date.now().toString()
    };
    
    // Run scenario analysis
    const results = await analyzeScenario(currentScenario);
    
    // Display results
    displayScenarioResults(results);
    
    // Generate AI scenario impact analysis
    await generateAIScenarioImpact();
    
    // Add to history
    scenarioHistory.unshift(currentScenario);
    loadScenarioHistory();
    
    showNotification('Scenario analysis completed successfully', 'success');
    
  } catch (error) {
    console.error('Error running scenario analysis:', error);
    showNotification('Failed to run scenario analysis', 'error');
  }
}

async function analyzeScenario(scenario) {
  try {
    // Call the backend What If API
    const response = await fetch(`${API_ROOT}/api/whatif/analyze-scenario`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(scenario)
    });
    
    const data = await response.json();
    
    if (data.status === 'success') {
      return data.results;
    } else {
      throw new Error('Failed to analyze scenario');
    }
  } catch (error) {
    console.error('Error analyzing scenario:', error);
    // Fallback to mock analysis
    return await analyzeScenarioMock(scenario);
  }
}

async function analyzeScenarioMock(scenario) {
  // Fallback mock analysis
  await new Promise(resolve => setTimeout(resolve, 1000));
  
  const baseMetrics = {
    fleet: { operational_trains: 23, efficiency_score: 87.5, daily_passengers: 45000 },
    demand: { daily_passengers: 45000, peak_hour_passengers: 8500, satisfaction_score: 4.2 },
    energy: { daily_consumption: 125000, cost_per_day: 45000, efficiency: 0.85 },
    weather: { temperature: 28.5, humidity: 75, impact_factor: 1.02 }
  };
  
  const results = { ...baseMetrics };
  
  // Apply scenario-specific changes
  switch (scenario.type) {
    case 'fleet':
      results.fleet.operational_trains += scenario.parameters.trains_added || 0;
      results.fleet.efficiency_score += (scenario.parameters.efficiency_target - 87.5) * 0.3;
      results.demand.daily_passengers *= 1 + (scenario.parameters.trains_added * 0.05);
      break;
      
    case 'demand':
      results.demand.daily_passengers *= 1 + (scenario.parameters.demand_increase / 100);
      results.demand.peak_hour_passengers *= scenario.parameters.peak_hour_factor;
      results.energy.daily_consumption *= 1 + (scenario.parameters.demand_increase / 200);
      break;
      
    case 'weather':
      results.weather.temperature += scenario.parameters.temperature_change || 0;
      results.weather.humidity += scenario.parameters.humidity_change || 0;
      results.weather.impact_factor = 1 + (Math.abs(scenario.parameters.temperature_change) * 0.01);
      results.energy.daily_consumption *= results.weather.impact_factor;
      break;
      
    case 'maintenance':
      results.fleet.efficiency_score += scenario.parameters.budget_increase * 0.1;
      results.energy.cost_per_day *= 1 + (scenario.parameters.budget_increase / 100);
      break;
      
    case 'energy':
      results.energy.efficiency += scenario.parameters.efficiency_improvement / 100;
      results.energy.daily_consumption *= 1 - (scenario.parameters.efficiency_improvement / 200);
      results.energy.cost_per_day *= 1 - (scenario.parameters.efficiency_improvement / 300);
      break;
      
    case 'timetable':
      results.demand.daily_passengers *= 1 + (scenario.parameters.frequency_change / 100);
      results.energy.daily_consumption *= 1 + (scenario.parameters.frequency_change / 200);
      break;
      
    case 'scheduled_maintenance':
      // Simulate maintenance impact
      const duration = scenario.parameters.duration_hours || 8;
      const impact = scenario.parameters.demand_impact || 'medium';
      const impactFactor = impact === 'high' ? 0.15 : impact === 'medium' ? 0.10 : 0.05;
      
      results.fleet.efficiency_score -= impactFactor * duration * 0.5;
      results.demand.daily_passengers *= 1 - (impactFactor * duration * 0.02);
      results.energy.daily_consumption *= 1 + (impactFactor * duration * 0.01);
      results.energy.cost_per_day *= 1 + (impactFactor * duration * 0.005);
      break;
  }
  
  return results;
}

function displayScenarioResults(results) {
  const container = document.getElementById('scenarioImpact');
  if (!container) return;
  
  // Check if this is a scheduled maintenance scenario
  if (results.maintenance) {
    displayScheduledMaintenanceResults(results);
    return;
  }
  
  const currentMetrics = {
    operational_trains: 23,
    daily_passengers: 45000,
    daily_consumption: 125000,
    cost_per_day: 45000,
    efficiency_score: 87.5,
    satisfaction_score: 4.2
  };
  
  container.innerHTML = `
    <div class="metric-card">
      <div class="metric-value">${Math.round(results.fleet.operational_trains)}</div>
      <div class="metric-label">Operational Trains</div>
      <div class="metric-change ${results.fleet.operational_trains > currentMetrics.operational_trains ? 'positive' : 'negative'}">
        ${results.fleet.operational_trains > currentMetrics.operational_trains ? '+' : ''}${Math.round(results.fleet.operational_trains - currentMetrics.operational_trains)}
      </div>
    </div>
    <div class="metric-card">
      <div class="metric-value">${Math.round(results.demand.daily_passengers).toLocaleString()}</div>
      <div class="metric-label">Daily Passengers</div>
      <div class="metric-change ${results.demand.daily_passengers > currentMetrics.daily_passengers ? 'positive' : 'negative'}">
        ${results.demand.daily_passengers > currentMetrics.daily_passengers ? '+' : ''}${Math.round(results.demand.daily_passengers - currentMetrics.daily_passengers).toLocaleString()}
      </div>
    </div>
    <div class="metric-card">
      <div class="metric-value">${Math.round(results.energy.daily_consumption).toLocaleString()}</div>
      <div class="metric-label">Energy (kWh)</div>
      <div class="metric-change ${results.energy.daily_consumption < currentMetrics.daily_consumption ? 'positive' : 'negative'}">
        ${results.energy.daily_consumption < currentMetrics.daily_consumption ? '-' : '+'}${Math.round(Math.abs(results.energy.daily_consumption - currentMetrics.daily_consumption)).toLocaleString()}
      </div>
    </div>
    <div class="metric-card">
      <div class="metric-value">₹${Math.round(results.energy.cost_per_day).toLocaleString()}</div>
      <div class="metric-label">Daily Cost</div>
      <div class="metric-change ${results.energy.cost_per_day < currentMetrics.cost_per_day ? 'positive' : 'negative'}">
        ${results.energy.cost_per_day < currentMetrics.cost_per_day ? '-' : '+'}₹${Math.round(Math.abs(results.energy.cost_per_day - currentMetrics.cost_per_day)).toLocaleString()}
      </div>
    </div>
    <div class="metric-card">
      <div class="metric-value">${Math.round(results.fleet.efficiency_score)}%</div>
      <div class="metric-label">Efficiency Score</div>
      <div class="metric-change ${results.fleet.efficiency_score > currentMetrics.efficiency_score ? 'positive' : 'negative'}">
        ${results.fleet.efficiency_score > currentMetrics.efficiency_score ? '+' : ''}${Math.round(results.fleet.efficiency_score - currentMetrics.efficiency_score)}%
      </div>
    </div>
    <div class="metric-card">
      <div class="metric-value">${results.demand.satisfaction_score.toFixed(1)}/5</div>
      <div class="metric-label">Satisfaction</div>
      <div class="metric-change ${results.demand.satisfaction_score > currentMetrics.satisfaction_score ? 'positive' : 'negative'}">
        ${results.demand.satisfaction_score > currentMetrics.satisfaction_score ? '+' : ''}${(results.demand.satisfaction_score - currentMetrics.satisfaction_score).toFixed(1)}
      </div>
    </div>
  `;
}

function updateAnalysisOverview(results) {
  const container = document.getElementById('analysisOverview');
  if (!container) return;
  
  // Check if this is a maintenance scenario
  if (results.maintenance) {
    const maintenance = results.maintenance;
    container.innerHTML = `
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px;">
        <div style="text-align: center; padding: 16px; background: var(--card); border-radius: 12px;">
          <h4 style="margin: 0 0 8px 0; color: var(--accent);">Maintenance Impact</h4>
          <p style="margin: 0; color: #4a5568;">${maintenance.affected_section} maintenance for ${maintenance.duration_hours} hours will reduce service coverage.</p>
        </div>
        <div style="text-align: center; padding: 16px; background: var(--card); border-radius: 12px;">
          <h4 style="margin: 0 0 8px 0; color: var(--accent);">Service Changes</h4>
          <p style="margin: 0; color: #4a5568;">Service coverage drops from ${maintenance.baseline_service_coverage} to ${maintenance.adjusted_service_coverage}.</p>
        </div>
        <div style="text-align: center; padding: 16px; background: var(--card); border-radius: 12px;">
          <h4 style="margin: 0 0 8px 0; color: var(--accent);">Operational Response</h4>
          <p style="margin: 0; color: #4a5568;">${maintenance.extra_rakes_deployed} additional rakes deployed to maintain service levels.</p>
        </div>
      </div>
    `;
    return;
  }
  
  container.innerHTML = `
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px;">
      <div style="text-align: center; padding: 16px; background: var(--card); border-radius: 12px;">
        <h4 style="margin: 0 0 8px 0; color: var(--accent);">Scenario Impact</h4>
        <p style="margin: 0; color: #4a5568;">This scenario shows the potential impact of the selected changes on metro operations.</p>
      </div>
      <div style="text-align: center; padding: 16px; background: var(--card); border-radius: 12px;">
        <h4 style="margin: 0 0 8px 0; color: var(--accent);">Key Changes</h4>
        <p style="margin: 0; color: #4a5568;">Most significant changes are in passenger capacity and energy consumption.</p>
      </div>
      <div style="text-align: center; padding: 16px; background: var(--card); border-radius: 12px;">
        <h4 style="margin: 0 0 8px 0; color: var(--accent);">Recommendations</h4>
        <p style="margin: 0; color: #4a5568;">Consider implementing changes gradually to monitor impact.</p>
      </div>
    </div>
  `;
}

function updateMetricsComparison(results) {
  const container = document.getElementById('metricsComparison');
  if (!container) return;
  
  // Check if this is a maintenance scenario
  if (results.maintenance) {
    const maintenance = results.maintenance;
    const comparisons = [
      { name: 'Service Coverage', current: '100%', scenario: maintenance.adjusted_service_coverage },
      { name: 'Headway', current: maintenance.baseline_headway, scenario: maintenance.adjusted_headway },
      { name: 'Extra Rakes', current: '0', scenario: maintenance.extra_rakes_deployed },
      { name: 'Passenger Load Shift', current: '0%', scenario: maintenance.passenger_load_shift },
      { name: 'Cost Impact', current: '0%', scenario: maintenance.cost_impact },
      { name: 'Duration', current: '0h', scenario: `${maintenance.duration_hours}h` }
    ];
    
    container.innerHTML = comparisons.map(comp => `
      <div class="comparison-item">
        <h4>${comp.name}</h4>
        <div class="comparison-values">
          <span class="current-value">Current: ${comp.current}</span>
          <span class="scenario-value">Scenario: ${comp.scenario}</span>
        </div>
        <div class="comparison-change ${comp.name === 'Service Coverage' ? 'negative' : comp.name === 'Extra Rakes' || comp.name === 'Duration' ? 'positive' : 'neutral'}">
          ${comp.name === 'Service Coverage' ? '-' : comp.name === 'Extra Rakes' || comp.name === 'Duration' ? '+' : ''}${comp.scenario}
        </div>
      </div>
    `).join('');
    return;
  }
  
  const comparisons = [
    { name: 'Operational Trains', current: 23, scenario: Math.round(results.fleet.operational_trains) },
    { name: 'Daily Passengers', current: 45000, scenario: Math.round(results.demand.daily_passengers) },
    { name: 'Energy Consumption', current: 125000, scenario: Math.round(results.energy.daily_consumption) },
    { name: 'Daily Cost', current: 45000, scenario: Math.round(results.energy.cost_per_day) },
    { name: 'Efficiency Score', current: 87.5, scenario: Math.round(results.fleet.efficiency_score) },
    { name: 'Satisfaction Score', current: 4.2, scenario: results.demand.satisfaction_score.toFixed(1) }
  ];
  
  container.innerHTML = comparisons.map(comp => `
    <div class="comparison-item">
      <h4>${comp.name}</h4>
      <div class="comparison-values">
        <span class="current-value">Current: ${comp.current.toLocaleString()}</span>
        <span class="scenario-value">Scenario: ${comp.scenario.toLocaleString()}</span>
      </div>
      <div class="comparison-change ${comp.scenario > comp.current ? 'positive' : comp.scenario < comp.current ? 'negative' : 'neutral'}">
        ${comp.scenario > comp.current ? '+' : ''}${(comp.scenario - comp.current).toLocaleString()}
      </div>
    </div>
  `).join('');
}

function updateScenarioRecommendations(results) {
  const container = document.getElementById('scenarioRecommendations');
  if (!container) return;
  
  // Check if this is a maintenance scenario
  if (results.maintenance) {
    const maintenance = results.maintenance;
    const recommendations = [
      {
        icon: 'fas fa-tools',
        title: 'Deploy Additional Rakes',
        description: `Deploy ${maintenance.extra_rakes_deployed} additional rakes on unaffected corridors to maintain service levels.`
      },
      {
        icon: 'fas fa-clock',
        title: 'Adjust Headway',
        description: `Reduce headway to ${maintenance.adjusted_headway} on alternate routes during maintenance window.`
      },
      {
        icon: 'fas fa-users',
        title: 'Manage Passenger Flow',
        description: `Expect ${maintenance.passenger_load_shift} passenger load shift; increase staff at alternate stations.`
      },
      {
        icon: 'fas fa-chart-line',
        title: 'Monitor Impact',
        description: `Track ${maintenance.cost_impact} cost impact and service coverage changes throughout maintenance.`
      }
    ];
    
    container.innerHTML = recommendations.map(rec => `
      <div class="recommendation-item">
        <div class="recommendation-icon">
          <i class="${rec.icon}"></i>
        </div>
        <div class="recommendation-content">
          <div class="recommendation-title">${rec.title}</div>
          <div class="recommendation-description">${rec.description}</div>
        </div>
      </div>
    `).join('');
    return;
  }
  
  const recommendations = [
    {
      icon: 'fas fa-chart-line',
      title: 'Monitor Key Metrics',
      description: 'Track operational efficiency and passenger satisfaction closely during implementation.'
    },
    {
      icon: 'fas fa-clock',
      title: 'Gradual Implementation',
      description: 'Consider phased rollout to minimize disruption and allow for adjustments.'
    },
    {
      icon: 'fas fa-users',
      title: 'Staff Training',
      description: 'Ensure staff are properly trained on new procedures and systems.'
    },
    {
      icon: 'fas fa-shield-alt',
      title: 'Risk Mitigation',
      description: 'Develop contingency plans for potential issues identified in the analysis.'
    }
  ];
  
  container.innerHTML = recommendations.map(rec => `
    <div class="recommendation-item">
      <div class="recommendation-icon">
        <i class="${rec.icon}"></i>
      </div>
      <div class="recommendation-content">
        <div class="recommendation-title">${rec.title}</div>
        <div class="recommendation-description">${rec.description}</div>
      </div>
    </div>
  `).join('');
}

function setupWhatIfTabs() {
  const tabButtons = document.querySelectorAll('.tab-btn');
  const tabPanels = document.querySelectorAll('.tab-panel');
  
  tabButtons.forEach(button => {
    button.addEventListener('click', () => {
      const targetTab = button.getAttribute('data-tab');
      
      // Remove active class from all buttons and panels
      tabButtons.forEach(btn => btn.classList.remove('active'));
      tabPanels.forEach(panel => panel.classList.remove('active'));
      
      // Add active class to clicked button and corresponding panel
      button.classList.add('active');
      document.getElementById(targetTab).classList.add('active');
    });
  });
}

function displayScheduledMaintenanceResults(results) {
  const container = document.getElementById('scenarioImpact');
  const maintenance = results.maintenance;
  
  container.innerHTML = `
    <div class="maintenance-results">
      <div class="maintenance-header">
        <h4><i class="fas fa-tools"></i> Scheduled Maintenance Impact Analysis</h4>
        <div class="maintenance-info">
          <span class="section-badge">${maintenance.affected_section}</span>
          <span class="duration-badge">${maintenance.duration_hours}h</span>
          <span class="impact-badge ${maintenance.demand_impact_level.toLowerCase()}">${maintenance.demand_impact_level} Impact</span>
        </div>
      </div>
      
      <div class="maintenance-metrics-grid">
        <div class="maintenance-metric">
          <div class="metric-label">Service Coverage</div>
          <div class="metric-comparison">
            <span class="baseline">${maintenance.baseline_service_coverage}</span>
            <i class="fas fa-arrow-right"></i>
            <span class="adjusted">${maintenance.adjusted_service_coverage}</span>
          </div>
        </div>
        
        <div class="maintenance-metric">
          <div class="metric-label">Headway</div>
          <div class="metric-comparison">
            <span class="baseline">${maintenance.baseline_headway}</span>
            <i class="fas fa-arrow-right"></i>
            <span class="adjusted">${maintenance.adjusted_headway}</span>
          </div>
        </div>
        
        <div class="maintenance-metric">
          <div class="metric-label">Extra Rakes Deployed</div>
          <div class="metric-value">${maintenance.extra_rakes_deployed}</div>
        </div>
        
        <div class="maintenance-metric">
          <div class="metric-label">Passenger Load Shift</div>
          <div class="metric-value">${maintenance.passenger_load_shift}</div>
        </div>
        
        <div class="maintenance-metric">
          <div class="metric-label">Cost Impact</div>
          <div class="metric-value cost-impact">${maintenance.cost_impact}</div>
        </div>
        
        <div class="maintenance-metric">
          <div class="metric-label">Estimated Delay Impact</div>
          <div class="metric-value delay-impact">${maintenance.estimated_delay_impact}</div>
        </div>
      </div>
      
      <div class="maintenance-details">
        <div class="detail-section">
          <h5><i class="fas fa-map-marker-alt"></i> Affected Stations</h5>
          <div class="stations-list">
            ${maintenance.affected_stations.map(station => `<span class="station-badge">${station}</span>`).join('')}
          </div>
        </div>
        
        <div class="detail-section">
          <h5><i class="fas fa-route"></i> Alternative Routes</h5>
          <ul class="routes-list">
            ${maintenance.alternative_routes.map(route => `<li>${route}</li>`).join('')}
          </ul>
        </div>
        
        <div class="detail-section">
          <h5><i class="fas fa-chart-line"></i> Additional Impact</h5>
          <div class="additional-metrics">
            <div class="additional-metric">
              <span class="label">Passenger Satisfaction:</span>
              <span class="value negative">${maintenance.passenger_satisfaction_impact}</span>
            </div>
            <div class="additional-metric">
              <span class="label">Daily Revenue:</span>
              <span class="value negative">${maintenance.revenue_impact}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  `;
}

function loadScenarioHistory() {
  const container = document.getElementById('scenarioHistory');
  if (!container) return;
  
  if (scenarioHistory.length === 0) {
    container.innerHTML = '<p style="text-align: center; color: #4a5568; padding: 20px;">No scenarios run yet</p>';
    return;
  }
  
  container.innerHTML = scenarioHistory.map(scenario => `
    <div class="history-item">
      <div class="history-info">
        <div class="history-title">${scenario.type.charAt(0).toUpperCase() + scenario.type.slice(1)} Scenario</div>
        <div class="history-date">${new Date(scenario.timestamp).toLocaleString()}</div>
      </div>
      <div class="history-actions">
        <button onclick="loadScenarioFromHistory('${scenario.id}')">Load</button>
        <button onclick="deleteScenarioFromHistory('${scenario.id}')">Delete</button>
      </div>
    </div>
  `).join('');
}

function loadScenarioFromHistory(scenarioId) {
  const scenario = scenarioHistory.find(s => s.id === scenarioId);
  if (!scenario) return;
  
  // Load scenario parameters
  document.getElementById('scenarioType').value = scenario.type;
  loadScenarioTemplate();
  
  // Set parameter values
  setTimeout(() => {
    Object.entries(scenario.parameters).forEach(([key, value]) => {
      const input = document.getElementById(key);
      if (input) input.value = value;
    });
  }, 100);
  
  showNotification('Scenario loaded from history', 'success');
}

function deleteScenarioFromHistory(scenarioId) {
  scenarioHistory = scenarioHistory.filter(s => s.id !== scenarioId);
  loadScenarioHistory();
  showNotification('Scenario deleted from history', 'success');
}

function resetScenario() {
  document.getElementById('scenarioType').value = '';
  document.getElementById('scenarioParameters').innerHTML = '<p style="text-align: center; color: #4a5568; padding: 20px;">Select a scenario type to configure parameters</p>';
  document.getElementById('scenarioImpact').innerHTML = '<p style="text-align: center; color: #4a5568; padding: 20px;">Run a scenario analysis to see results</p>';
  currentScenario = null;
  showNotification('Scenario reset', 'success');
}

function saveScenario() {
  if (!currentScenario) {
    showNotification('No scenario to save', 'warning');
    return;
  }
  
  // In a real implementation, this would save to backend
  const scenarioName = prompt('Enter a name for this scenario:');
  if (scenarioName) {
    currentScenario.name = scenarioName;
    scenarioHistory.unshift(currentScenario);
    loadScenarioHistory();
    showNotification('Scenario saved successfully', 'success');
  }
}

function exportScenarioReport() {
  if (!currentScenario) {
    showNotification('No scenario to export', 'warning');
    return;
  }
  
  // In a real implementation, this would generate and download a PDF
  showNotification('PDF report generation started', 'info');
}

function exportScenarioData() {
  if (!currentScenario) {
    showNotification('No scenario to export', 'warning');
    return;
  }
  
  // In a real implementation, this would export CSV data
  showNotification('CSV data export started', 'info');
}

function shareScenario() {
  if (!currentScenario) {
    showNotification('No scenario to share', 'warning');
    return;
  }
  
  // In a real implementation, this would generate a shareable link
  showNotification('Scenario sharing link generated', 'info');
}

// Helper function to get display name for scenario type
function getScenarioDisplayName(scenarioType) {
  const displayNames = {
    'fleet': 'Fleet Operations',
    'demand': 'Passenger Demand',
    'weather': 'Weather Impact',
    'maintenance': 'Maintenance Schedule',
    'energy': 'Energy Consumption',
    'timetable': 'Timetable Changes',
    'scheduled_maintenance': 'Scheduled Track/Route Maintenance',
    'custom': 'Custom Scenario'
  };
  
  return displayNames[scenarioType] || scenarioType;
}

// New AI Scenario Impact Analysis Functions
async function generateAIScenarioImpact() {
  console.log('🤖 Starting AI Scenario Impact Analysis...');
  
  if (!currentScenario) {
    console.log('❌ No current scenario found');
    showNotification('Please run a scenario analysis first', 'warning');
    return;
  }
  
  console.log('📊 Current scenario:', currentScenario);
  
  const impactLoadingNew = document.getElementById('impactLoadingNew');
  const impactResultsNew = document.getElementById('impactResultsNew');
  
  console.log('🔍 Elements found:', { impactLoadingNew, impactResultsNew });
  
  // Show loading state
  if (impactLoadingNew) {
    impactLoadingNew.style.display = 'block';
    console.log('⏳ Loading state shown');
  }
  if (impactResultsNew) {
    impactResultsNew.style.display = 'none';
    console.log('📋 Results hidden');
  }
  
  try {
    // Prepare scenario data for AI impact analysis
    const scenarioData = {
      scenario: getScenarioDisplayName(currentScenario.type),
      parameters: currentScenario.parameters || {},
      results: currentScenario.results || {}
    };
    
    console.log('📤 Sending scenario data:', scenarioData);
    
    // Call the backend AI impact analysis endpoint
    const response = await fetch(`${API_ROOT}/api/whatif/ai_scenario_impact`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(scenarioData)
    });
    
    console.log('📡 Response status:', response.status);
    
    const data = await response.json();
    console.log('📥 Response data:', data);
    
    if (data.status === 'success') {
      console.log('✅ AI impact analysis successful');
      // Display AI impact analysis results
      displayAIScenarioImpactNew(data);
      
      // Hide loading, show results
      if (impactLoadingNew) {
        impactLoadingNew.style.display = 'none';
        console.log('⏳ Loading hidden');
      }
      if (impactResultsNew) {
        impactResultsNew.style.display = 'block';
        console.log('📋 Results shown');
      }
      
      showNotification('AI scenario impact analysis completed', 'success');
    } else {
      console.log('❌ AI impact analysis failed:', data);
      throw new Error('Failed to generate AI scenario impact analysis');
    }
    
  } catch (error) {
    console.error('💥 Error generating AI scenario impact:', error);
    
    // Hide loading, show error
    if (impactLoadingNew) {
      impactLoadingNew.style.display = 'none';
      console.log('⏳ Loading hidden due to error');
    }
    
    showNotification('Failed to generate AI scenario impact analysis', 'error');
  }
}

function displayAIScenarioImpactNew(data) {
  console.log('🎨 Displaying AI scenario impact:', data);
  
  const overviewContent = document.getElementById('overviewContent');
  const metricsGridNew = document.getElementById('metricsGridNew');
  const recommendationsContent = document.getElementById('recommendationsContent');
  const aiConfidenceScore = document.getElementById('aiConfidenceScore');
  
  console.log('🔍 Display elements found:', {
    overviewContent,
    metricsGridNew,
    recommendationsContent,
    aiConfidenceScore
  });
  
  // Display impact overview
  if (overviewContent) {
    overviewContent.innerHTML = data.impact_overview || 'Analysis completed successfully.';
  }
  
  // Display metrics in new format
  if (metricsGridNew && data.fleet_metrics) {
    metricsGridNew.innerHTML = '';
    data.fleet_metrics.forEach(metric => {
      const metricElement = document.createElement('div');
      metricElement.className = 'metric-card-new';
      metricElement.innerHTML = `
        <div class="metric-label-new">${metric.label}</div>
        <div class="metric-value-new">${metric.value}</div>
        <div class="metric-change-new ${metric.change_type}">${metric.change}</div>
      `;
      metricsGridNew.appendChild(metricElement);
    });
  }
  
  // Display recommendations in new format
  if (recommendationsContent && data.operational_impact) {
    // Extract recommendations from operational impact
    const recommendations = extractRecommendations(data.operational_impact);
    recommendationsContent.innerHTML = '';
    
    recommendations.forEach((rec, index) => {
      const recElement = document.createElement('div');
      recElement.className = 'recommendation-item-new';
      recElement.innerHTML = `
        <div class="recommendation-icon">
          <i class="fas fa-${getRecommendationIcon(index)}"></i>
        </div>
        <div class="recommendation-text">${rec}</div>
      `;
      recommendationsContent.appendChild(recElement);
    });
  }
  
  // Display confidence score
  if (aiConfidenceScore && data.confidence_score) {
    const confidencePercent = Math.round(data.confidence_score * 100);
    aiConfidenceScore.textContent = `${confidencePercent}%`;
  }
}

function extractRecommendations(operationalImpact) {
  // Extract actionable recommendations from the operational impact HTML
  const recommendations = [];
  const tempDiv = document.createElement('div');
  tempDiv.innerHTML = operationalImpact;
  
  // Look for list items that contain actionable recommendations
  const listItems = tempDiv.querySelectorAll('li');
  listItems.forEach(li => {
    const text = li.textContent.trim();
    if (text && text.length > 10) { // Filter out very short items
      recommendations.push(text);
    }
  });
  
  // If no list items found, create some default recommendations
  if (recommendations.length === 0) {
    recommendations.push(
      'Monitor system performance continuously during scenario execution',
      'Implement dynamic scheduling adjustments based on real-time conditions',
      'Deploy additional staff at key stations during peak impact periods',
      'Activate contingency plans for alternative transportation options'
    );
  }
  
  return recommendations.slice(0, 4); // Limit to 4 recommendations
}

function getRecommendationIcon(index) {
  const icons = ['chart-line', 'cogs', 'users', 'shield-alt'];
  return icons[index] || 'lightbulb';
}

// AI Scenario Impact Analysis Functions
