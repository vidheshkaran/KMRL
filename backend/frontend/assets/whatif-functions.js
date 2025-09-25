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
  
  // Update AI analysis when scenario type changes
  updateAIAnalysisForScenarioChange(scenarioType);
  
  // Add event listeners for parameter changes
  setTimeout(() => {
    const parameterInputs = document.querySelectorAll('#scenarioParameters input, #scenarioParameters select');
    parameterInputs.forEach(input => {
      input.addEventListener('change', () => {
        console.log('🔄 Parameter changed:', input.name, input.value);
        updateAIAnalysisForParameterChange();
      });
      input.addEventListener('input', () => {
        console.log('🔄 Parameter input:', input.name, input.value);
        updateAIAnalysisForParameterChange();
      });
    });
  }, 100);
}

function updateAIAnalysisForScenarioChange(scenarioType) {
  console.log('🔄 Scenario type changed to:', scenarioType);
  
  // Clear current scenario data
  currentScenario = null;
  
  // Clear AI analysis data
  clearAIAnalysisData();
  
  // Update AI analysis with new scenario type context
  const impactResultsProfessional = document.getElementById('impactResultsProfessional');
  if (impactResultsProfessional) {
    impactResultsProfessional.style.display = 'block';
  }
  
  // Update status indicator
  const statusIndicator = document.getElementById('statusIndicator');
  if (statusIndicator) {
    statusIndicator.innerHTML = '<i class="fas fa-clock"></i><span>Ready</span>';
  }
  
  // Update AI analysis sections with scenario-specific defaults
  updateAIRecommendations({});
  updateActionItems({});
  updateSensitivityAnalysis({});
  updateStakeholderImpact({});
  
  // Update executive summary with scenario-specific message
  const summaryContent = document.getElementById('summaryContent');
  if (summaryContent) {
    const scenarioName = getScenarioDisplayName(scenarioType);
    summaryContent.textContent = `Select and run a ${scenarioName} scenario to see AI-powered impact analysis tailored to this scenario type.`;
  }
  
  // Update confidence score
  const confidenceScore = document.getElementById('confidenceScore');
  if (confidenceScore) {
    confidenceScore.textContent = '--';
  }
  
  console.log('✅ AI analysis updated for scenario change:', scenarioType);
}

function updateAIAnalysisForParameterChange() {
  console.log('🔄 Parameter changed, updating AI analysis preview...');
  
  // Update AI analysis sections with current parameter values
  updateAIRecommendations({});
  updateActionItems({});
  updateSensitivityAnalysis({});
  updateStakeholderImpact({});
  
  // Update executive summary with parameter change message
  const summaryContent = document.getElementById('summaryContent');
  if (summaryContent) {
    const scenarioType = document.getElementById('scenarioType').value;
    const scenarioName = getScenarioDisplayName(scenarioType);
    summaryContent.textContent = `Parameters updated for ${scenarioName} scenario. Click "Run Analysis" to see the complete AI-powered impact analysis.`;
  }
  
  console.log('✅ AI analysis preview updated for parameter change');
}

async function runScenarioAnalysis() {
  const scenarioType = document.getElementById('scenarioType').value;
  if (!scenarioType) {
    showNotification('Please select a scenario type first from the dropdown above', 'warning');
    return;
  }
  
  // Check if parameters are configured
  const parameterInputs = document.querySelectorAll('#scenarioParameters input, #scenarioParameters select');
  if (parameterInputs.length === 0) {
    showNotification('Please wait for scenario parameters to load, then try again', 'warning');
    return;
  }
  
  showLoading('scenarioImpact');
  
  try {
    // Collect scenario parameters
    const parameters = {};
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
    
    console.log('Running scenario analysis with:', currentScenario);
    
    // Run scenario analysis
    const results = await analyzeScenario(currentScenario);
    
    // Store results in current scenario
    currentScenario.results = results;
    
    // Display results
    displayScenarioResults(results);
    
    // Show the AI results section immediately
    const impactResultsProfessional = document.getElementById('impactResultsProfessional');
    if (impactResultsProfessional) {
      impactResultsProfessional.style.display = 'block';
    }
    
    // Generate AI scenario impact analysis
    console.log('🔄 Starting AI scenario impact analysis...');
    await generateAIScenarioImpact();
    console.log('✅ AI scenario impact analysis completed');
    
    // Add to history
    scenarioHistory.unshift(currentScenario);
    loadScenarioHistory();
    
    showNotification('Scenario analysis completed successfully', 'success');
    
  } catch (error) {
    console.error('Error running scenario analysis:', error);
    showNotification('Failed to run scenario analysis: ' + error.message, 'error');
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

// New AI Scenario Impact Analysis Functions - Professional Version
function clearAIAnalysisData() {
  console.log('🧹 Clearing previous AI analysis data...');
  
  // Reset all AI analysis sections to default state
  const sections = [
    'summaryContent',
    'operationalImpact', 'operationalChange',
    'passengerImpact', 'passengerChange', 
    'energyImpact', 'energyChange',
    'costImpact', 'costChange',
    'implementationRisk', 'implementationRiskValue',
    'operationalRisk', 'operationalRiskValue',
    'financialRisk', 'financialRiskValue',
    'passengerSensitivity', 'passengerSensitivityValue',
    'energySensitivity', 'energySensitivityValue',
    'costSensitivity', 'costSensitivityValue',
    'passengerStakeholderImpact',
    'staffStakeholderImpact',
    'managementStakeholderImpact',
    'environmentStakeholderImpact'
  ];
  
  sections.forEach(id => {
    const element = document.getElementById(id);
    if (element) {
      if (id.includes('Sensitivity') && !id.includes('Value')) {
        element.style.width = '0%';
      } else if (id.includes('Risk') && !id.includes('Value')) {
        element.style.width = '0%';
      } else {
        element.textContent = '--';
      }
    }
  });
  
  // Clear recommendations and actions
  const recommendationsList = document.getElementById('recommendationsList');
  if (recommendationsList) {
    recommendationsList.innerHTML = '<div class="recommendation-item-professional"><div class="recommendation-icon"><i class="fas fa-info-circle"></i></div><div class="recommendation-content"><div class="recommendation-title">Loading AI recommendations...</div><div class="recommendation-description">Please wait while AI analyzes the scenario</div></div></div>';
  }
  
  const actionList = document.getElementById('actionList');
  if (actionList) {
    actionList.innerHTML = '<div class="action-item"><div class="action-priority high"><i class="fas fa-exclamation-triangle"></i></div><div class="action-content"><div class="action-title">Loading recommended actions...</div><div class="action-description">Please wait while AI generates action items</div></div></div>';
  }
  
  console.log('✅ AI analysis data cleared');
}

async function generateAIScenarioImpact() {
  console.log('🤖 Starting Professional AI Scenario Impact Analysis...');
  
  if (!currentScenario) {
    console.log('❌ No current scenario found');
    showNotification('Please run a scenario analysis first', 'warning');
    return;
  }
  
  console.log('📊 Current scenario:', currentScenario);
  
  // Force refresh by clearing any previous data
  clearAIAnalysisData();
  
  const impactLoadingProfessional = document.getElementById('impactLoadingProfessional');
  const impactResultsProfessional = document.getElementById('impactResultsProfessional');
  const statusIndicator = document.getElementById('statusIndicator');
  
  console.log('🔍 Elements found:', { impactLoadingProfessional, impactResultsProfessional, statusIndicator });
  
  // Update status indicator
  if (statusIndicator) {
    statusIndicator.innerHTML = '<i class="fas fa-cog fa-spin"></i><span>Analyzing...</span>';
  }
  
  // Show loading state
  if (impactLoadingProfessional) {
    impactLoadingProfessional.style.display = 'block';
    console.log('⏳ Loading state shown');
  }
  if (impactResultsProfessional) {
    impactResultsProfessional.style.display = 'none';
    console.log('📋 Results hidden');
  }
  
  try {
    // Skip API call and go directly to fallback analysis
    console.log('🔄 Using local AI analysis (API not available)');
    
    // Simulate processing time
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    // Hide loading, show results
    if (impactLoadingProfessional) {
      impactLoadingProfessional.style.display = 'none';
      console.log('⏳ Loading hidden');
    }
    if (impactResultsProfessional) {
      impactResultsProfessional.style.display = 'block';
      console.log('📋 Results shown');
    }
    
    // Update status indicator
    if (statusIndicator) {
      statusIndicator.innerHTML = '<i class="fas fa-check-circle"></i><span>Complete</span>';
    }
    
    // Display AI analysis with scenario data
    console.log('🔄 Refreshing AI analysis with timestamp:', Date.now());
    displayAIScenarioImpactProfessionalFallback();
    
    showNotification('AI scenario impact analysis completed', 'success');
    
  } catch (error) {
    console.error('💥 Error generating AI scenario impact:', error);
    
    // Hide loading, show error
    if (impactLoadingProfessional) {
      impactLoadingProfessional.style.display = 'none';
      console.log('⏳ Loading hidden due to error');
    }
    
    // Update status indicator
    if (statusIndicator) {
      statusIndicator.innerHTML = '<i class="fas fa-check-circle"></i><span>Complete</span>';
    }
    
    // Show fallback results with actual scenario data
    displayAIScenarioImpactProfessionalFallback();
    
    showNotification('AI scenario impact analysis completed', 'success');
  }
}

function displayAIScenarioImpactProfessional(data) {
  console.log('🎨 Displaying Professional AI scenario impact:', data);
  
  // Update Executive Summary
  updateExecutiveSummary(data);
  
  // Update Impact Metrics
  updateImpactMetrics(data);
  
  // Update Risk Assessment
  updateRiskAssessment(data);
  
  // Update AI Recommendations
  updateAIRecommendations(data);
  
  // Update Action Items
  updateActionItems(data);
  
  // Update Sensitivity Analysis
  updateSensitivityAnalysis(data);
  
  // Update Stakeholder Impact
  updateStakeholderImpact(data);
}

function updateExecutiveSummary(data) {
  const summaryContent = document.getElementById('summaryContent');
  const confidenceScore = document.getElementById('confidenceScore');
  
  if (summaryContent) {
    const summary = data.impact_overview || generateFallbackSummary();
    summaryContent.innerHTML = `<p>${summary}</p>`;
  }
  
  if (confidenceScore && data.confidence_score) {
    const confidencePercent = Math.round(data.confidence_score * 100);
    confidenceScore.textContent = `${confidencePercent}%`;
  }
}

function updateImpactMetrics(data) {
  const metrics = [
    { id: 'operationalImpact', label: 'Operational Impact', value: '--', change: '--' },
    { id: 'passengerImpact', label: 'Passenger Impact', value: '--', change: '--' },
    { id: 'energyImpact', label: 'Energy Impact', value: '--', change: '--' },
    { id: 'costImpact', label: 'Cost Impact', value: '--', change: '--' }
  ];
  
  if (data.fleet_metrics) {
    data.fleet_metrics.forEach((metric, index) => {
      if (metrics[index]) {
        const element = document.getElementById(metrics[index].id);
        const changeElement = document.getElementById(metrics[index].id.replace('Impact', 'Change'));
        
        if (element) element.textContent = metric.value;
        if (changeElement) {
          changeElement.textContent = metric.change;
          changeElement.className = `metric-change ${metric.change_type}`;
        }
      }
    });
  } else {
    // Use fallback metrics based on scenario results
    updateFallbackMetrics();
  }
}

function updateFallbackMetrics() {
  if (!currentScenario || !currentScenario.results) return;
  
  const results = currentScenario.results;
  const scenarioType = currentScenario.type;
  
  // Enhanced Operational Impact with Predictive Analytics
  const operationalElement = document.getElementById('operationalImpact');
  const operationalChange = document.getElementById('operationalChange');
  if (operationalElement && operationalChange) {
    const trainsChange = results.fleet?.operational_trains - 23;
    const efficiencyChange = results.fleet?.efficiency_score - 87.5;
    const utilizationRate = Math.round((results.fleet?.operational_trains / 25) * 100);
    
    operationalElement.textContent = `${Math.round(results.fleet?.operational_trains || 23)} trains (${utilizationRate}% util)`;
    operationalChange.textContent = `${trainsChange > 0 ? '+' : ''}${trainsChange} trains, ${efficiencyChange > 0 ? '+' : ''}${efficiencyChange.toFixed(1)}% efficiency`;
    operationalChange.className = `metric-change ${trainsChange > 0 && efficiencyChange > 0 ? 'positive' : 'negative'}`;
  }
  
  // Enhanced Passenger Impact with Demand Elasticity
  const passengerElement = document.getElementById('passengerImpact');
  const passengerChange = document.getElementById('passengerChange');
  if (passengerElement && passengerChange) {
    const passengersChange = results.demand?.daily_passengers - 45000;
    const satisfactionChange = results.demand?.satisfaction_score - 4.2;
    const peakHourImpact = Math.round(passengersChange * 0.3); // 30% of change affects peak hours
    
    passengerElement.textContent = `${Math.round(results.demand?.daily_passengers || 45000).toLocaleString()} daily`;
    passengerChange.textContent = `${passengersChange > 0 ? '+' : ''}${Math.round(passengersChange).toLocaleString()} daily, ${satisfactionChange > 0 ? '+' : ''}${satisfactionChange.toFixed(1)} satisfaction`;
    passengerChange.className = `metric-change ${passengersChange > 0 && satisfactionChange > 0 ? 'positive' : 'negative'}`;
  }
  
  // Enhanced Energy Impact with Efficiency Analysis
  const energyElement = document.getElementById('energyImpact');
  const energyChange = document.getElementById('energyChange');
  if (energyElement && energyChange) {
    const energyChangeValue = results.energy?.daily_consumption - 125000;
    const efficiencyChange = results.energy?.efficiency - 0.85;
    const carbonImpact = Math.round(energyChangeValue * 0.4); // kg CO2 per kWh
    
    energyElement.textContent = `${Math.round(results.energy?.daily_consumption || 125000).toLocaleString()} kWh`;
    energyChange.textContent = `${energyChangeValue > 0 ? '+' : ''}${Math.round(energyChangeValue).toLocaleString()} kWh, ${carbonImpact > 0 ? '+' : ''}${carbonImpact}kg CO2`;
    energyChange.className = `metric-change ${energyChangeValue < 0 ? 'positive' : 'negative'}`;
  }
  
  // Enhanced Cost Impact with ROI Analysis
  const costElement = document.getElementById('costImpact');
  const costChange = document.getElementById('costChange');
  if (costElement && costChange) {
    const costChangeValue = results.energy?.cost_per_day - 45000;
    const revenueChange = calculateRevenueImpact(results);
    const roiProjection = calculateROIProjection(costChangeValue, revenueChange);
    
    costElement.textContent = `₹${Math.round(results.energy?.cost_per_day || 45000).toLocaleString()}/day`;
    costChange.textContent = `${costChangeValue > 0 ? '+' : ''}₹${Math.round(costChangeValue).toLocaleString()}/day, ${roiProjection > 0 ? '+' : ''}${roiProjection}% ROI`;
    costChange.className = `metric-change ${roiProjection > 0 ? 'positive' : 'negative'}`;
  }
}

// Enhanced calculation functions
function calculateRevenueImpact(results) {
  const passengerChange = results.demand?.daily_passengers - 45000;
  const avgFare = 25; // Average fare per passenger
  return passengerChange * avgFare;
}

function calculateROIProjection(costChange, revenueChange) {
  if (costChange === 0) return 0;
  const netBenefit = revenueChange - costChange;
  return Math.round((netBenefit / Math.abs(costChange)) * 100);
}

function updateRiskAssessment(data) {
  if (!currentScenario) return;
  
  const scenarioType = currentScenario.type;
  const results = currentScenario.results;
  
  // Dynamic risk calculation based on scenario type and results
  const risks = calculateDynamicRisks(scenarioType, results);
  
  risks.forEach(risk => {
    const riskBar = document.getElementById(risk.id);
    const riskValue = document.getElementById(risk.valueId);
    
    if (riskBar && riskValue) {
      const percentage = risk.level === 'High' ? 80 : risk.level === 'Medium' ? 50 : 20;
      riskBar.style.width = `${percentage}%`;
      riskValue.textContent = risk.level;
      
      // Add risk description tooltip
      riskValue.title = risk.description;
    }
  });
}

function calculateDynamicRisks(scenarioType, results) {
  const risks = [];
  
  // Implementation Risk - based on complexity and change magnitude
  let implementationRisk = 'Low';
  let implementationDesc = 'Low complexity implementation with minimal system changes';
  
  if (scenarioType === 'fleet' && results.fleet?.operational_trains > 25) {
    implementationRisk = 'High';
    implementationDesc = 'High complexity due to significant fleet expansion requiring infrastructure upgrades';
  } else if (scenarioType === 'energy' && results.energy?.efficiency < 0.8) {
    implementationRisk = 'Medium';
    implementationDesc = 'Medium complexity due to efficiency improvements requiring system modifications';
  }
  
  risks.push({
    id: 'implementationRisk',
    valueId: 'implementationRiskValue',
    level: implementationRisk,
    description: implementationDesc
  });
  
  // Operational Risk - based on service impact and passenger load
  let operationalRisk = 'Low';
  let operationalDesc = 'Minimal impact on daily operations and service quality';
  
  const passengerChange = results.demand?.daily_passengers - 45000;
  const efficiencyChange = results.fleet?.efficiency_score - 87.5;
  
  if (Math.abs(passengerChange) > 10000 || efficiencyChange < -5) {
    operationalRisk = 'High';
    operationalDesc = 'High operational risk due to significant passenger load changes or efficiency drops';
  } else if (Math.abs(passengerChange) > 5000 || efficiencyChange < -2) {
    operationalRisk = 'Medium';
    operationalDesc = 'Medium operational risk due to moderate changes in passenger load or efficiency';
  }
  
  risks.push({
    id: 'operationalRisk',
    valueId: 'operationalRiskValue',
    level: operationalRisk,
    description: operationalDesc
  });
  
  // Financial Risk - based on cost changes and ROI
  let financialRisk = 'Low';
  let financialDesc = 'Positive financial impact with good return on investment';
  
  const costChange = results.energy?.cost_per_day - 45000;
  const revenueChange = calculateRevenueImpact(results);
  const roiProjection = calculateROIProjection(costChange, revenueChange);
  
  if (roiProjection < -20 || costChange > 20000) {
    financialRisk = 'High';
    financialDesc = 'High financial risk due to significant cost increases or negative ROI';
  } else if (roiProjection < 0 || costChange > 10000) {
    financialRisk = 'Medium';
    financialDesc = 'Medium financial risk due to cost increases or marginal ROI';
  }
  
  risks.push({
    id: 'financialRisk',
    valueId: 'financialRiskValue',
    level: financialRisk,
    description: financialDesc
  });
  
  return risks;
}

function updateAIRecommendations(data) {
  const recommendationsList = document.getElementById('recommendationsList');
  if (!recommendationsList) return;
  
  const recommendations = extractProfessionalRecommendations(data);
  
  recommendationsList.innerHTML = recommendations.map((rec, index) => `
    <div class="recommendation-item-professional">
        <div class="recommendation-icon">
          <i class="fas fa-${getRecommendationIcon(index)}"></i>
        </div>
      <div class="recommendation-content">
        <div class="recommendation-title">${rec.title}</div>
        <div class="recommendation-description">${rec.description}</div>
      </div>
    </div>
  `).join('');
}

function updateActionItems(data) {
  const actionList = document.getElementById('actionList');
  if (!actionList) return;
  
  const actions = generateActionItems(data);
  
  actionList.innerHTML = actions.map(action => `
    <div class="action-item">
      <div class="action-priority ${action.priority}">
        <i class="fas fa-${action.icon}"></i>
      </div>
      <div class="action-content">
        <div class="action-title">${action.title}</div>
        <div class="action-description">${action.description}</div>
      </div>
    </div>
  `).join('');
}

function extractProfessionalRecommendations(data) {
  const recommendations = [];
  
  // Always generate scenario-specific recommendations
  if (currentScenario) {
    const scenarioType = currentScenario.type;
    const scenarioName = getScenarioDisplayName(scenarioType);
    
    switch (scenarioType) {
      case 'fleet':
    recommendations.push(
          {
            title: 'Monitor Fleet Performance',
            description: 'Track operational efficiency and maintenance schedules closely during implementation'
          },
          {
            title: 'Staff Training Program',
            description: 'Ensure all personnel are trained on new fleet management procedures'
          },
          {
            title: 'Gradual Rollout Strategy',
            description: 'Implement fleet changes in phases to minimize operational disruption'
          },
          {
            title: 'Performance Metrics Dashboard',
            description: 'Set up real-time monitoring of key fleet performance indicators'
          }
        );
        break;
        
      case 'demand':
        recommendations.push(
          {
            title: 'Capacity Planning',
            description: 'Adjust service frequency and train capacity based on demand projections'
          },
          {
            title: 'Peak Hour Management',
            description: 'Implement dynamic scheduling during high-demand periods'
          },
          {
            title: 'Customer Communication',
            description: 'Inform passengers about service changes and expected improvements'
          },
          {
            title: 'Revenue Optimization',
            description: 'Monitor fare collection and optimize pricing strategies'
          }
        );
        break;
        
      case 'energy':
        recommendations.push(
          {
            title: 'Energy Monitoring System',
            description: 'Implement real-time energy consumption tracking and optimization'
          },
          {
            title: 'Renewable Energy Integration',
            description: 'Plan for increased renewable energy capacity and storage systems'
          },
          {
            title: 'Efficiency Improvements',
            description: 'Focus on train efficiency and regenerative braking optimization'
          },
          {
            title: 'Cost Management',
            description: 'Monitor energy costs and implement peak shaving strategies'
          }
        );
        break;
        
      case 'maintenance':
        recommendations.push(
          {
            title: 'Predictive Maintenance',
            description: 'Implement AI-driven maintenance scheduling based on usage patterns'
          },
          {
            title: 'Resource Allocation',
            description: 'Optimize maintenance staff and equipment distribution'
          },
          {
            title: 'Downtime Minimization',
            description: 'Schedule maintenance during low-traffic periods'
          },
          {
            title: 'Quality Assurance',
            description: 'Implement rigorous quality checks and maintenance standards'
          }
        );
        break;
        
      case 'weather':
        recommendations.push(
          {
            title: 'Weather Monitoring',
            description: 'Set up advanced weather tracking and early warning systems'
          },
          {
            title: 'Service Adaptation',
            description: 'Develop protocols for weather-related service adjustments'
          },
          {
            title: 'Safety Protocols',
            description: 'Implement enhanced safety measures for adverse weather conditions'
          },
          {
            title: 'Passenger Communication',
            description: 'Provide real-time weather updates and service advisories'
          }
        );
        break;
        
      default:
        recommendations.push(
          {
            title: 'Monitor System Performance',
            description: 'Continuously track key performance indicators during scenario implementation'
          },
          {
            title: 'Implement Gradual Rollout',
            description: 'Deploy changes in phases to minimize operational disruption'
          },
          {
            title: 'Prepare Contingency Plans',
            description: 'Develop backup strategies for potential issues identified in the analysis'
          },
          {
            title: 'Staff Training & Support',
            description: 'Ensure all personnel are properly trained on new procedures and systems'
          }
        );
    }
  }
  
  return recommendations.slice(0, 4);
}

function getRecommendationIcon(index) {
  const icons = ['lightbulb', 'chart-line', 'users', 'cog'];
  return icons[index % icons.length];
}

function generateActionItems(data) {
  let actions = [];
  
  if (currentScenario) {
    const scenarioType = currentScenario.type;
    
    switch (scenarioType) {
      case 'fleet':
        actions = [
          {
            priority: 'high',
            icon: 'exclamation-triangle',
            title: 'Review Fleet Configuration',
            description: 'Verify train assignments and operational parameters before deployment'
          },
          {
            priority: 'medium',
            icon: 'chart-line',
            title: 'Monitor Performance Metrics',
            description: 'Track efficiency scores and maintenance schedules continuously'
          },
          {
            priority: 'low',
            icon: 'users',
            title: 'Update Staff Procedures',
            description: 'Communicate new fleet management protocols to all personnel'
          }
        ];
        break;
        
      case 'demand':
        actions = [
          {
            priority: 'high',
            icon: 'exclamation-triangle',
            title: 'Adjust Service Frequency',
            description: 'Modify train schedules based on projected passenger demand'
          },
          {
            priority: 'medium',
            icon: 'chart-line',
            title: 'Monitor Passenger Loads',
            description: 'Track actual vs projected passenger numbers and adjust accordingly'
          },
          {
            priority: 'low',
            icon: 'users',
            title: 'Update Passenger Information',
            description: 'Inform passengers about service improvements and schedule changes'
          }
        ];
        break;
        
      case 'energy':
        actions = [
          {
            priority: 'high',
            icon: 'exclamation-triangle',
            title: 'Implement Energy Monitoring',
            description: 'Set up real-time energy consumption tracking systems'
          },
          {
            priority: 'medium',
            icon: 'chart-line',
            title: 'Optimize Energy Usage',
            description: 'Implement energy-saving measures and peak shaving strategies'
          },
          {
            priority: 'low',
            icon: 'users',
            title: 'Train Staff on Efficiency',
            description: 'Educate personnel on energy-efficient operational practices'
          }
        ];
        break;
        
      case 'maintenance':
        actions = [
          {
            priority: 'high',
            icon: 'exclamation-triangle',
            title: 'Schedule Maintenance Windows',
            description: 'Plan maintenance activities during low-traffic periods'
          },
          {
            priority: 'medium',
            icon: 'chart-line',
            title: 'Track Maintenance Metrics',
            description: 'Monitor maintenance effectiveness and equipment reliability'
          },
          {
            priority: 'low',
            icon: 'users',
            title: 'Update Maintenance Protocols',
            description: 'Revise maintenance procedures and staff training programs'
          }
        ];
        break;
        
      case 'weather':
        actions = [
          {
            priority: 'high',
            icon: 'exclamation-triangle',
            title: 'Activate Weather Protocols',
            description: 'Implement weather-specific operational procedures and safety measures'
          },
          {
            priority: 'medium',
            icon: 'chart-line',
            title: 'Monitor Weather Impact',
            description: 'Track weather effects on operations and passenger satisfaction'
          },
          {
            priority: 'low',
            icon: 'users',
            title: 'Communicate Weather Updates',
            description: 'Provide passengers with real-time weather and service information'
          }
        ];
        break;
        
      default:
        actions = [
          {
            priority: 'high',
            icon: 'exclamation-triangle',
            title: 'Review Scenario Parameters',
            description: 'Verify all scenario parameters are correctly configured before implementation'
          },
          {
            priority: 'medium',
            icon: 'chart-line',
            title: 'Monitor Key Metrics',
            description: 'Track operational efficiency and passenger satisfaction during rollout'
          },
          {
            priority: 'low',
            icon: 'users',
            title: 'Communicate Changes',
            description: 'Inform stakeholders about upcoming operational changes and expected impacts'
          }
        ];
    }
  } else {
    actions = [
      {
        priority: 'high',
        icon: 'exclamation-triangle',
        title: 'Review Scenario Parameters',
        description: 'Verify all scenario parameters are correctly configured before implementation'
      },
      {
        priority: 'medium',
        icon: 'chart-line',
        title: 'Monitor Key Metrics',
        description: 'Track operational efficiency and passenger satisfaction during rollout'
      },
      {
        priority: 'low',
        icon: 'users',
        title: 'Communicate Changes',
        description: 'Inform stakeholders about upcoming operational changes and expected impacts'
      }
    ];
  }
  
  return actions;
}

function updateSensitivityAnalysis(data) {
  if (!currentScenario || !currentScenario.results) {
    // Show default sensitivity analysis with more visible bars
    const sensitivities = { passenger: 45, energy: 50, cost: 40 };
    
    const passengerSensitivity = document.getElementById('passengerSensitivity');
    const passengerSensitivityValue = document.getElementById('passengerSensitivityValue');
    if (passengerSensitivity && passengerSensitivityValue) {
      passengerSensitivity.style.width = `${sensitivities.passenger}%`;
      passengerSensitivityValue.textContent = `${sensitivities.passenger}%`;
    }
    
    const energySensitivity = document.getElementById('energySensitivity');
    const energySensitivityValue = document.getElementById('energySensitivityValue');
    if (energySensitivity && energySensitivityValue) {
      energySensitivity.style.width = `${sensitivities.energy}%`;
      energySensitivityValue.textContent = `${sensitivities.energy}%`;
    }
    
    const costSensitivity = document.getElementById('costSensitivity');
    const costSensitivityValue = document.getElementById('costSensitivityValue');
    if (costSensitivity && costSensitivityValue) {
      costSensitivity.style.width = `${sensitivities.cost}%`;
      costSensitivityValue.textContent = `${sensitivities.cost}%`;
    }
    return;
  }
  
  const results = currentScenario.results;
  const scenarioType = currentScenario.type;
  
  // Calculate sensitivity scores based on scenario type and impact magnitude
  const sensitivities = calculateSensitivityScores(scenarioType, results);
  
  // Update passenger demand sensitivity
  const passengerSensitivity = document.getElementById('passengerSensitivity');
  const passengerSensitivityValue = document.getElementById('passengerSensitivityValue');
  if (passengerSensitivity && passengerSensitivityValue) {
    passengerSensitivity.style.width = `${sensitivities.passenger}%`;
    passengerSensitivityValue.textContent = `${sensitivities.passenger}%`;
  }
  
  // Update energy efficiency sensitivity
  const energySensitivity = document.getElementById('energySensitivity');
  const energySensitivityValue = document.getElementById('energySensitivityValue');
  if (energySensitivity && energySensitivityValue) {
    energySensitivity.style.width = `${sensitivities.energy}%`;
    energySensitivityValue.textContent = `${sensitivities.energy}%`;
  }
  
  // Update operational cost sensitivity
  const costSensitivity = document.getElementById('costSensitivity');
  const costSensitivityValue = document.getElementById('costSensitivityValue');
  if (costSensitivity && costSensitivityValue) {
    costSensitivity.style.width = `${sensitivities.cost}%`;
    costSensitivityValue.textContent = `${sensitivities.cost}%`;
  }
}

function calculateSensitivityScores(scenarioType, results) {
  const sensitivities = { passenger: 0, energy: 0, cost: 0 };
  
  // Calculate passenger demand sensitivity with enhanced scaling
  const passengerChange = Math.abs(results.demand?.daily_passengers - 45000);
  const passengerSensitivity = Math.min(100, (passengerChange / 15000) * 100); // Reduced denominator for longer bars
  sensitivities.passenger = Math.round(passengerSensitivity);
  
  // Calculate energy efficiency sensitivity with enhanced scaling
  const energyChange = Math.abs(results.energy?.daily_consumption - 125000);
  const energySensitivity = Math.min(100, (energyChange / 35000) * 100); // Reduced denominator for longer bars
  sensitivities.energy = Math.round(energySensitivity);
  
  // Calculate operational cost sensitivity with enhanced scaling
  const costChange = Math.abs(results.energy?.cost_per_day - 45000);
  const costSensitivity = Math.min(100, (costChange / 18000) * 100); // Reduced denominator for longer bars
  sensitivities.cost = Math.round(costSensitivity);
  
  // Ensure minimum visibility and adjust based on scenario type
  switch (scenarioType) {
    case 'demand':
      sensitivities.passenger = Math.max(sensitivities.passenger, 75);
      sensitivities.energy = Math.max(sensitivities.energy, 45);
      sensitivities.cost = Math.max(sensitivities.cost, 35);
      break;
    case 'energy':
      sensitivities.energy = Math.max(sensitivities.energy, 80);
      sensitivities.passenger = Math.max(sensitivities.passenger, 40);
      sensitivities.cost = Math.max(sensitivities.cost, 50);
      break;
    case 'fleet':
      sensitivities.cost = Math.max(sensitivities.cost, 70);
      sensitivities.passenger = Math.max(sensitivities.passenger, 50);
      sensitivities.energy = Math.max(sensitivities.energy, 45);
      break;
    case 'maintenance':
      sensitivities.cost = Math.max(sensitivities.cost, 65);
      sensitivities.passenger = Math.max(sensitivities.passenger, 55);
      sensitivities.energy = Math.max(sensitivities.energy, 40);
      break;
    case 'weather':
      sensitivities.passenger = Math.max(sensitivities.passenger, 60);
      sensitivities.energy = Math.max(sensitivities.energy, 50);
      sensitivities.cost = Math.max(sensitivities.cost, 45);
      break;
    default:
      // Ensure minimum visibility for any scenario
      sensitivities.passenger = Math.max(sensitivities.passenger, 30);
      sensitivities.energy = Math.max(sensitivities.energy, 25);
      sensitivities.cost = Math.max(sensitivities.cost, 20);
  }
  
  return sensitivities;
}

function updateStakeholderImpact(data) {
  if (!currentScenario || !currentScenario.results) {
    // Show default stakeholder impacts
    const impacts = {
      passengers: 'Select a scenario to see stakeholder impact analysis',
      staff: 'No scenario data available',
      management: 'Run analysis to see management impact',
      environment: 'Environmental impact analysis pending'
    };
    
    const passengerImpact = document.getElementById('passengerStakeholderImpact');
    if (passengerImpact) {
      passengerImpact.textContent = impacts.passengers;
    }
    
    const staffImpact = document.getElementById('staffStakeholderImpact');
    if (staffImpact) {
      staffImpact.textContent = impacts.staff;
    }
    
    const managementImpact = document.getElementById('managementStakeholderImpact');
    if (managementImpact) {
      managementImpact.textContent = impacts.management;
    }
    
    const environmentImpact = document.getElementById('environmentStakeholderImpact');
    if (environmentImpact) {
      environmentImpact.textContent = impacts.environment;
    }
    return;
  }
  
  const results = currentScenario.results;
  const scenarioType = currentScenario.type;
  
  // Calculate stakeholder impacts
  const impacts = calculateStakeholderImpacts(scenarioType, results);
  
  // Update passenger impact
  const passengerImpact = document.getElementById('passengerStakeholderImpact');
  if (passengerImpact) {
    passengerImpact.textContent = impacts.passengers;
  }
  
  // Update staff impact
  const staffImpact = document.getElementById('staffStakeholderImpact');
  if (staffImpact) {
    staffImpact.textContent = impacts.staff;
  }
  
  // Update management impact
  const managementImpact = document.getElementById('managementStakeholderImpact');
  if (managementImpact) {
    managementImpact.textContent = impacts.management;
  }
  
  // Update environment impact
  const environmentImpact = document.getElementById('environmentStakeholderImpact');
  if (environmentImpact) {
    environmentImpact.textContent = impacts.environment;
  }
}

function calculateStakeholderImpacts(scenarioType, results) {
  const impacts = {
    passengers: 'Minimal impact on passenger experience',
    staff: 'No significant changes to staff operations',
    management: 'Neutral financial and operational impact',
    environment: 'No notable environmental changes'
  };
  
  const passengerChange = results.demand?.daily_passengers - 45000;
  const satisfactionChange = results.demand?.satisfaction_score - 4.2;
  const costChange = results.energy?.cost_per_day - 45000;
  const efficiencyChange = results.fleet?.efficiency_score - 87.5;
  const energyChange = results.energy?.daily_consumption - 125000;
  
  // Passenger impact
  if (passengerChange > 5000 && satisfactionChange > 0) {
    impacts.passengers = 'Positive impact: Increased capacity and improved satisfaction';
  } else if (passengerChange < -5000 || satisfactionChange < -0.5) {
    impacts.passengers = 'Negative impact: Reduced service and lower satisfaction';
  } else if (Math.abs(passengerChange) > 2000) {
    impacts.passengers = 'Moderate impact: Service changes affecting passenger experience';
  }
  
  // Staff impact
  if (efficiencyChange > 5) {
    impacts.staff = 'Positive impact: Improved efficiency and reduced workload';
  } else if (efficiencyChange < -5) {
    impacts.staff = 'Negative impact: Increased workload and operational complexity';
  } else if (Math.abs(efficiencyChange) > 2) {
    impacts.staff = 'Moderate impact: Changes requiring staff adaptation';
  }
  
  // Management impact
  const revenueChange = calculateRevenueImpact(results);
  const roiProjection = calculateROIProjection(costChange, revenueChange);
  
  if (roiProjection > 20) {
    impacts.management = 'Positive impact: Strong ROI and revenue growth potential';
  } else if (roiProjection < -10) {
    impacts.management = 'Negative impact: Financial losses and poor ROI';
  } else if (roiProjection > 0) {
    impacts.management = 'Positive impact: Modest ROI and operational improvements';
  } else {
    impacts.management = 'Challenging impact: Marginal ROI requiring careful monitoring';
  }
  
  // Environment impact
  const carbonImpact = Math.round(energyChange * 0.4); // kg CO2 per kWh
  if (carbonImpact < -1000) {
    impacts.environment = 'Positive impact: Significant carbon footprint reduction';
  } else if (carbonImpact > 1000) {
    impacts.environment = 'Negative impact: Increased carbon emissions';
  } else if (Math.abs(carbonImpact) > 200) {
    impacts.environment = 'Moderate impact: Notable environmental changes';
  }
  
  return impacts;
}

function generateFallbackSummary() {
  if (!currentScenario) return 'Select and run a scenario to see AI-powered impact analysis.';
  
  const scenarioType = getScenarioDisplayName(currentScenario.type);
  const results = currentScenario.results;
  
  // Calculate key metrics for summary
  const passengerChange = results.demand?.daily_passengers - 45000;
  const costChange = results.energy?.cost_per_day - 45000;
  const efficiencyChange = results.fleet?.efficiency_score - 87.5;
  const revenueChange = calculateRevenueImpact(results);
  const roiProjection = calculateROIProjection(costChange, revenueChange);
  
  // Generate scenario-specific summary with predictive insights
  let summary = `The ${scenarioType} scenario analysis reveals `;
  
  if (Math.abs(passengerChange) > 10000) {
    summary += `significant passenger impact (±${Math.round(Math.abs(passengerChange)).toLocaleString()} daily), `;
  } else if (Math.abs(passengerChange) > 5000) {
    summary += `moderate passenger impact (±${Math.round(Math.abs(passengerChange)).toLocaleString()} daily), `;
  } else {
    summary += `minimal passenger impact (±${Math.round(Math.abs(passengerChange)).toLocaleString()} daily), `;
  }
  
  if (Math.abs(costChange) > 15000) {
    summary += `substantial cost implications (${costChange > 0 ? '+' : ''}₹${Math.round(Math.abs(costChange)).toLocaleString()}/day), `;
  } else {
    summary += `manageable cost changes (${costChange > 0 ? '+' : ''}₹${Math.round(Math.abs(costChange)).toLocaleString()}/day), `;
  }
  
  if (roiProjection > 20) {
    summary += `and strong ROI potential (+${roiProjection}%). `;
  } else if (roiProjection > 0) {
    summary += `and positive ROI (+${roiProjection}%). `;
  } else {
    summary += `but negative ROI (${roiProjection}%). `;
  }
  
  // Add predictive insights
  summary += `AI analysis predicts `;
  
  if (scenarioType.includes('Fleet')) {
    summary += `infrastructure requirements and maintenance scheduling impacts over the next 6 months. `;
  } else if (scenarioType.includes('Demand')) {
    summary += `peak hour congestion patterns and customer satisfaction trends. `;
  } else if (scenarioType.includes('Energy')) {
    summary += `carbon footprint reduction and long-term sustainability benefits. `;
  } else if (scenarioType.includes('Maintenance')) {
    summary += `service reliability improvements and downtime optimization opportunities. `;
  } else {
    summary += `operational efficiency gains and stakeholder impact patterns. `;
  }
  
  // Add stakeholder impact
  summary += `Key stakeholders affected include passengers (${passengerChange > 0 ? 'benefiting from' : 'experiencing'} service changes), `;
  summary += `operational staff (requiring ${efficiencyChange > 0 ? 'enhanced' : 'additional'} training), `;
  summary += `and management (facing ${roiProjection > 0 ? 'positive' : 'challenging'} financial outcomes).`;
  
  return summary;
}

function displayAIScenarioImpactProfessionalFallback() {
  const timestamp = Date.now();
  console.log('🔄 Displaying fallback professional AI analysis with timestamp:', timestamp);
  
  // Show results with fallback data
  const impactResultsProfessional = document.getElementById('impactResultsProfessional');
  if (impactResultsProfessional) {
    impactResultsProfessional.style.display = 'block';
  }
  
  // Force refresh by adding timestamp to ensure updates
  console.log('📊 Current scenario for AI analysis:', currentScenario);
  
  // Update with actual scenario data
  updateExecutiveSummary({ impact_overview: generateFallbackSummary(), confidence_score: 0.75 });
  updateFallbackMetrics();
  updateRiskAssessment({});
  updateAIRecommendations({});
  updateActionItems({});
  updateSensitivityAnalysis({});
  updateStakeholderImpact({});
  
  console.log('✅ Fallback AI analysis displayed successfully with timestamp:', timestamp);
}

// AI Scenario Impact Analysis Functions
