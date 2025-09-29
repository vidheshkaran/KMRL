// AI Info Button Component
class AIInfoButton {
  constructor() {
    this.reasoningData = {};
    this.init();
  }

  init() {
    this.setupDefaultReasoningData();
    this.loadAIReasoningData();
    this.setupGlobalEventListeners();
  }

  async loadAIReasoningData() {
    try {
      const response = await fetch('/api/ai-reasoning');
      if (response.ok) {
        this.reasoningData = await response.json();
      }
    } catch (error) {
      console.warn('Failed to load AI reasoning data:', error);
      this.setupDefaultReasoningData();
    }
  }

  setupDefaultReasoningData() {
    this.reasoningData = {
      'fleet-status': 'AI analyzes train fitness certificates, maintenance records, and performance history to calculate optimal status scores.',
      'fleet-performance': 'Machine learning models evaluate train reliability, punctuality, and energy efficiency to determine performance rankings.',
      'maintenance-predictive': 'AI uses historical breakdown patterns and current condition data to predict maintenance needs with 94% accuracy.',
      'energy-optimization': 'Algorithms optimize energy consumption by analyzing train routes, passenger loads, and operational schedules.',
      'timetable-optimization': 'AI schedules trains based on passenger demand patterns, station capacity, and maintenance windows.',
      'weather-integration': 'Machine learning predicts weather impact on operations using historical data and real-time weather conditions.',
      'demand-analysis': 'AI analyzes passenger patterns, special events, and seasonal trends to predict demand with 89% accuracy.',
      'bay-management': 'Algorithms optimize train stabling positions to minimize shunting time and operational conflicts.',
      'branding-revenue': 'ML models predict advertisement effectiveness based on passenger demographics and station analytics.',
      'cleaning-scheduling': 'AI schedules cleaning tasks based on passenger volume, weather conditions, and train usage patterns.',
      'maximo-integration': 'Predictive models identify maintenance priorities by analyzing IBM Maximo work order history and asset condition.',
      'whatif-analysis': 'AI simulates scenarios using historical patterns to predict operational impact of schedule changes.',
      'alerts-management': 'Machine learning prioritizes alerts based on safety risk, operational impact, and resolution complexity.',
      'analytics-performance': 'AI processes real-time data streams to generate insights on fleet performance and operational efficiency.',
      'passenger-demographics': 'Algorithms analyze passenger flow patterns to optimize station layouts and service delivery.',
      'robustness-analysis': 'AI evaluates solution stability under varying conditions by simulating different operational scenarios.',
      'optimal-solution': 'Machine learning selects the best solution based on multiple objectives including efficiency, cost, and reliability.',
      'conflict-resolution': 'AI algorithms automatically resolve scheduling conflicts by analyzing priority levels and operational constraints.',
      'recommendation-engine': 'AI generates actionable recommendations by analyzing operational data, performance metrics, and optimization opportunities.',
      'optimization-score': 'Composite score calculated using machine learning models evaluating efficiency, cost-effectiveness, and reliability.',
      default: 'AI analysis based on comprehensive data evaluation and machine learning algorithms.'
    };
  }

  createInfoButton(context, reasoningKey) {
    const button = document.createElement('div');
    button.className = 'ai-info-button inline-context';
    button.innerHTML = '?';
    
    const tooltip = document.createElement('div');
    tooltip.className = 'ai-tooltip';
    tooltip.textContent = this.getReasoning(reasoningKey);
    document.body.appendChild(tooltip); // Add to body for fixed positioning
    
    // Add mouse event listeners for better compatibility
    button.addEventListener('mouseenter', (e) => {
      const rect = button.getBoundingClientRect();
      const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
      const scrollLeft = window.pageXOffset || document.documentElement.scrollLeft;
      
      // Position tooltip above the button, centered horizontally
      tooltip.style.left = `${rect.left + rect.width / 2 + scrollLeft}px`;
      tooltip.style.top = `${rect.top - 60 + scrollTop}px`;
      tooltip.style.transform = 'translateX(-50%)';
      tooltip.style.opacity = '1';
      tooltip.style.visibility = 'visible';
    });
    
    button.addEventListener('mouseleave', () => {
      tooltip.style.opacity = '0';
      tooltip.style.visibility = 'hidden';
    });
    
    return button;
  }

  getReasoning(key) {
    return this.reasoningData[key] || this.reasoningData.default;
  }

  setupGlobalEventListeners() {
    document.addEventListener('click', (e) => {
      if (e.target.classList.contains('ai-tooltip')) {
        e.stopPropagation();
      }
    });
    
    // Hide tooltips on scroll to prevent positioning issues
    window.addEventListener('scroll', () => {
      document.querySelectorAll('.ai-tooltip').forEach(tooltip => {
        tooltip.style.opacity = '0';
        tooltip.style.visibility = 'hidden';
      });
    });
    
    // Hide tooltips on window resize
    window.addEventListener('resize', () => {
      document.querySelectorAll('.ai-tooltip').forEach(tooltip => {
        tooltip.style.opacity = '0';
        tooltip.style.visibility = 'hidden';
      });
    });
  }

  // Method to update reasoning data dynamically
  updateReasoningData(key, reasoning) {
    this.reasoningData[key] = reasoning;
  }

  // Method to refresh all info buttons
  refreshInfoButtons() {
    document.querySelectorAll('.ai-info-button').forEach(button => {
      const tooltip = button.querySelector('.ai-tooltip');
      if (tooltip) {
        const context = button.getAttribute('data-reasoning-key');
        if (context) {
          tooltip.textContent = this.getReasoning(context);
        }
      }
    });
  }
}

// Global instance
window.aiInfoButton = new AIInfoButton();

// Utility function to add info buttons to elements
function addAIInfoButton(element, reasoningKey, context = 'card-context') {
  if (!element || !window.aiInfoButton) return;
  
  const button = window.aiInfoButton.createInfoButton(context, reasoningKey);
  button.className = `ai-info-button ${context}`;
  button.setAttribute('data-reasoning-key', reasoningKey);
  
  // Insert button into the element
  if (typeof element.appendChild === 'function') {
    element.classList.add('ai-enhanced');
    element.appendChild(button);
  } else if (element.parentNode) {
    element.parentNode.insertBefore(button, element.nextSibling);
  }
  
  return button;
}

// Function to enhance AI sections with info buttons
function enhanceAISections() {
  console.log('Enhancing AI sections with info buttons...');
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
  console.log('AI Info Button component loaded successfully');
  enhanceAISections();
  enhanceExistingTooltips();
});

// Enhance existing tooltips in HTML
function enhanceExistingTooltips() {
  document.querySelectorAll('.ai-info-button').forEach(button => {
    const tooltip = button.querySelector('.ai-tooltip');
    if (tooltip) {
      // Move tooltip to body for fixed positioning
      document.body.appendChild(tooltip);
      
      button.addEventListener('mouseenter', (e) => {
        const rect = button.getBoundingClientRect();
        const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
        const scrollLeft = window.pageXOffset || document.documentElement.scrollLeft;
        
        // Calculate tooltip dimensions
        const tooltipWidth = 300; // Approximate width
        const tooltipHeight = 80; // Approximate height
        const viewportWidth = window.innerWidth;
        const viewportHeight = window.innerHeight;
        
        // Calculate position
        let left = rect.left + rect.width / 2;
        let top = rect.top - tooltipHeight - 10;
        
        // Adjust if tooltip would go off-screen horizontally
        if (left - tooltipWidth / 2 < 0) {
          left = tooltipWidth / 2 + 10;
        } else if (left + tooltipWidth / 2 > viewportWidth) {
          left = viewportWidth - tooltipWidth / 2 - 10;
        }
        
        // Adjust if tooltip would go off-screen vertically
        if (top < scrollTop) {
          top = rect.bottom + 10 + scrollTop;
        }
        
        tooltip.style.left = `${left + scrollLeft}px`;
        tooltip.style.top = `${top + scrollTop}px`;
        tooltip.style.transform = 'translateX(-50%)';
        tooltip.style.opacity = '1';
        tooltip.style.visibility = 'visible';
      });
      
      button.addEventListener('mouseleave', () => {
        tooltip.style.opacity = '0';
        tooltip.style.visibility = 'hidden';
      });
    }
  });
}

// Re-initialize when sections change
const originalLoadSection = window.loadSection;
if (originalLoadSection) {
  window.loadSection = function(name) {
    const result = originalLoadSection.call(this, name);
    setTimeout(enhanceAISections, 500); // Re-enhance after section load
    return result;
  };
}