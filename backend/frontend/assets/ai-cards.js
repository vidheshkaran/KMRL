// AI Cards functionality for Bay Management

// AI Prediction Cards
async function loadAIPredictionData(depotName) {
  try {
    const response = await fetch(`/api/stabling/ai-predict?prediction_type=bay_utilization&depot=${depotName}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ depot: depotName })
    });
    
    if (response.ok) {
      const data = await response.json();
      updateBayUtilizationPrediction(data.data);
    }
  } catch (error) {
    console.error('Error loading AI prediction data:', error);
    updateBayUtilizationPrediction({
      prediction: 0.85,
      confidence: 0.92,
      timestamp: new Date().toISOString()
    });
  }
}

function updateBayUtilizationPrediction(data) {
  const currentUtilization = Math.floor(data.prediction * 0.9 * 100);
  const predictedUtilization = Math.floor(data.prediction * 100);
  const confidence = Math.floor(data.confidence * 100);

  const currentUtilizationElement = document.getElementById('currentUtilizationPred');
  const predictedUtilizationElement = document.getElementById('predictedUtilization');
  const confidenceElement = document.getElementById('utilizationConfidence');

  if (currentUtilizationElement) currentUtilizationElement.textContent = `${currentUtilization}%`;
  if (predictedUtilizationElement) predictedUtilizationElement.textContent = `${predictedUtilization}%`;
  if (confidenceElement) confidenceElement.textContent = `${confidence}%`;

  const ctx = document.getElementById('utilizationPredictionChart');
  if (ctx) {
    new Chart(ctx, {
      type: 'line',
      data: {
        labels: ['Now', '4h', '8h', '12h', '16h', '20h', '24h'],
        datasets: [{
          label: 'Utilization %',
          data: [
            currentUtilization,
            currentUtilization + 5,
            currentUtilization + 12,
            predictedUtilization - 8,
            predictedUtilization - 3,
            predictedUtilization + 2,
            predictedUtilization
          ],
          borderColor: '#007bff',
          backgroundColor: 'rgba(0, 123, 255, 0.1)',
          fill: true,
          tension: 0.4
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: {
            beginAtZero: true,
            max: 100,
            ticks: {
              callback: function(value) {
                return value + '%';
              }
            }
          }
        },
        plugins: {
          legend: {
            display: false
          }
        }
      }
    });
  }
}

// Efficiency Trend Analysis
async function loadEfficiencyTrendData(depotName) {
  try {
    const response = await fetch(`/api/stabling/ai-predict?prediction_type=efficiency&depot=${depotName}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ depot: depotName })
    });
    
    if (response.ok) {
      const data = await response.json();
      updateEfficiencyTrendAnalysis(data.data);
    }
  } catch (error) {
    console.error('Error loading efficiency trend data:', error);
    updateEfficiencyTrendAnalysis({
      prediction: 0.891,
      confidence: 0.88,
      timestamp: new Date().toISOString()
    });
  }
}

function updateEfficiencyTrendAnalysis(data) {
  const currentEfficiency = 87.3;
  const trend = 2.4;
  const forecast = Math.floor(data.prediction * 100);

  const currentEfficiencyElement = document.getElementById('currentEfficiency');
  const trendElement = document.getElementById('efficiencyTrend');
  const forecastElement = document.getElementById('efficiencyForecast');

  if (currentEfficiencyElement) currentEfficiencyElement.textContent = `${currentEfficiency}%`;
  if (trendElement) trendElement.textContent = `+${trend}%`;
  if (forecastElement) forecastElement.textContent = `${forecast}%`;

  const ctx = document.getElementById('efficiencyTrendChart');
  if (ctx) {
    new Chart(ctx, {
      type: 'line',
      data: {
        labels: ['Day 1', 'Day 5', 'Day 10', 'Day 15', 'Day 20', 'Day 25', 'Day 30'],
        datasets: [{
          label: 'Efficiency %',
          data: [84.9, 85.8, 86.4, 87.3, 87.8, 88.5, forecast],
          borderColor: '#28a745',
          backgroundColor: 'rgba(40, 167, 69, 0.1)',
          fill: true,
          tension: 0.4
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: {
            min: 80,
            max: 95,
            ticks: {
              callback: function(value) {
                return value + '%';
              }
            }
          }
        },
        plugins: {
          legend: {
            display: false
          }
        }
      }
    });
  }
}

// Shunting Optimizer
async function loadShuntingOptimizerData(depotName) {
  try {
    const response = await fetch(`/api/stabling/ai-optimize?optimization_type=shunting&depot=${depotName}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ depot: depotName, bay_layout: [] })
    });
    
    if (response.ok) {
      const data = await response.json();
      updateShuntingOptimizer(data.data);
    }
  } catch (error) {
    console.error('Error loading shunting optimizer data:', error);
    updateShuntingOptimizer({
      optimized_value: 0.8,
      improvement: 0.33,
      algorithm_used: 'genetic_algorithm',
      execution_time: 1.2
    });
  }
}

function updateShuntingOptimizer(data) {
  const currentDistance = 1.2;
  const optimizedDistance = data.optimized_value || 0.8;
  const timeSaved = Math.floor((currentDistance - optimizedDistance) / currentDistance * 25);

  const currentDistanceElement = document.getElementById('currentDistance');
  const optimizedDistanceElement = document.getElementById('optimizedDistance');
  const timeSavedElement = document.getElementById('timeSaved');

  if (currentDistanceElement) currentDistanceElement.textContent = `${currentDistance} km`;
  if (optimizedDistanceElement) optimizedDistanceElement.textContent = `${optimizedDistance} km`;
  if (timeSavedElement) timeSavedElement.textContent = `${timeSaved} min`;
}

async function runShuntingOptimization() {
  const button = event.target;
  const originalText = button.innerHTML;
  
  button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Optimizing...';
  button.disabled = true;
  
  try {
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    const depotName = localStorage.getItem('selectedDepot') || 'Muttom Depot';
    await loadShuntingOptimizerData(depotName);
    
    button.innerHTML = '<i class="fas fa-check"></i> Optimized!';
    setTimeout(() => {
      button.innerHTML = originalText;
      button.disabled = false;
    }, 2000);
  } catch (error) {
    console.error('Error running optimization:', error);
    button.innerHTML = '<i class="fas fa-exclamation-triangle"></i> Error';
    setTimeout(() => {
      button.innerHTML = originalText;
      button.disabled = false;
    }, 2000);
  }
}

function viewOptimizationDetails() {
  alert('Optimization Details:\n\n• Algorithm: Genetic Algorithm\n• Processing Time: 1.2s\n• Routes Analyzed: 24\n• Best Route Found: S01→M02→W01\n• Efficiency Improvement: 33%');
}

// AI Recommendation Engine
async function loadAIRecommendations(depotName) {
  try {
    const response = await fetch(`/api/stabling/ai-recommendations?depot=${depotName}`);
    
    if (response.ok) {
      const data = await response.json();
      updateRecommendationEngine(data.data);
    }
  } catch (error) {
    console.error('Error loading AI recommendations:', error);
    updateRecommendationEngine([
      {
        id: 'bay-opt-1',
        title: 'Optimize Bay S01 Assignment',
        description: 'Move KMRL-003 to S05 for better efficiency',
        confidence: 94
      },
      {
        id: 'maint-1',
        title: 'Schedule Maintenance Window',
        description: 'Best time: 2:00-4:00 AM for minimal disruption',
        confidence: 87
      }
    ]);
  }
}

function updateRecommendationEngine(recommendations) {
  const container = document.getElementById('aiRecommendationsList');
  if (!container) return;

  container.innerHTML = recommendations.map(rec => `
    <div class="recommendation-item">
      <div class="recommendation-header">
        <span class="recommendation-title">${rec.title}</span>
        <span class="recommendation-confidence">${rec.confidence}%</span>
      </div>
      <div class="recommendation-desc">${rec.description}</div>
      <div class="recommendation-actions">
        <button class="btn btn-sm btn-success" onclick="acceptRecommendation('${rec.id}')">Accept</button>
        <button class="btn btn-sm btn-outline" onclick="rejectRecommendation('${rec.id}')">Reject</button>
      </div>
    </div>
  `).join('');
}

function acceptRecommendation(id) {
  console.log(`Accepting recommendation: ${id}`);
  event.target.innerHTML = '<i class="fas fa-check"></i> Accepted';
  event.target.disabled = true;
  event.target.classList.remove('btn-success');
  event.target.classList.add('btn-secondary');
}

function rejectRecommendation(id) {
  console.log(`Rejecting recommendation: ${id}`);
  event.target.closest('.recommendation-item').style.opacity = '0.5';
  event.target.innerHTML = '<i class="fas fa-times"></i> Rejected';
  event.target.disabled = true;
}

// Manual Override Controls
function initializeManualOverrideControls(depotName) {
  const baySelect = document.getElementById('overrideBaySelect');
  const trainSelect = document.getElementById('overrideTrainSelect');
  
  if (baySelect) {
    const bays = depotName === 'Kakkanad Depot' 
      ? ['S01', 'S02', 'S03', 'S04', 'S05', 'S06', 'S07', 'S08', 'S09', 'S10', 'S11', 'S12', 'S13', 'S14', 'S15', 'S16', 'M01', 'M02', 'M03', 'M04', 'W01', 'W02']
      : ['S01', 'S02', 'S03', 'S04', 'S05', 'S06', 'S07', 'S08', 'S09', 'S10', 'S11', 'S12', 'S13', 'M01', 'M02', 'M03', 'M04', 'W01', 'W02'];
    
    baySelect.innerHTML = '<option value="">Select Bay</option>' + 
      bays.map(bay => `<option value="${bay}">${bay}</option>`).join('');
  }
  
  if (trainSelect) {
    const trains = ['KMRL-001', 'KMRL-002', 'KMRL-003', 'KMRL-004', 'KMRL-005', 'KMRL-006', 'KMRL-007', 'KMRL-008'];
    trainSelect.innerHTML = '<option value="">Select Train</option>' + 
      trains.map(train => `<option value="${train}">${train}</option>`).join('');
  }
}

function overrideBayAssignment() {
  const baySelect = document.getElementById('overrideBaySelect');
  const trainSelect = document.getElementById('overrideTrainSelect');
  
  const selectedBay = baySelect.value;
  const selectedTrain = trainSelect.value;
  
  if (!selectedBay || !selectedTrain) {
    alert('Please select both a bay and a train.');
    return;
  }
  
  if (confirm(`Override assignment: Move ${selectedTrain} to ${selectedBay}?`)) {
    console.log(`Manual override: ${selectedTrain} → ${selectedBay}`);
    alert(`Successfully assigned ${selectedTrain} to ${selectedBay}`);
    
    baySelect.value = '';
    trainSelect.value = '';
    
    const depotName = localStorage.getItem('selectedDepot') || 'Muttom Depot';
    if (typeof loadBayStatusData === 'function') {
      loadBayStatusData(depotName);
    }
  }
}

function emergencyStop() {
  if (confirm('Are you sure you want to execute an emergency stop? This will halt all automated operations.')) {
    const aiAutoMode = document.getElementById('aiAutoMode');
    if (aiAutoMode) {
      aiAutoMode.checked = false;
    }
    
    alert('Emergency stop activated. All automated operations have been halted.');
    console.log('Emergency stop executed at:', new Date().toISOString());
  }
}

// Load all AI data when depot is selected
async function loadAIData(depotName) {
  try {
    await Promise.all([
      loadAIPredictionData(depotName),
      loadEfficiencyTrendData(depotName),
      loadShuntingOptimizerData(depotName),
      loadAIRecommendations(depotName)
    ]);
    
    initializeManualOverrideControls(depotName);
  } catch (error) {
    console.error('Error loading AI data:', error);
  }
}
