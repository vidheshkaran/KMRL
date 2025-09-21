import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta


class SystemIntegrationManager:
    """System Integration Manager for comprehensive system coordination"""
    
    def __init__(self, optimizer=None, predictive_model=None, data_integrator=None, alert_manager=None):
        self.optimizer = optimizer
        self.predictive_model = predictive_model
        self.data_integrator = data_integrator
        self.alert_manager = alert_manager
        self.last_optimization_time = None
        self.optimization_history = []
        
        # Initialize ML model integration
        if self.optimizer and self.predictive_model:
            self.optimizer.set_ml_model(self.predictive_model)
        
    def run_complete_optimization(self, trainsets_df, constraints):
        """Run complete optimization pipeline"""
        start_time = datetime.now()
        
        # Refresh real-time data from all sources
        if self.data_integrator:
            trainsets_df, update_count = self.data_integrator.refresh_all_data(trainsets_df)
        else:
            update_count = 0
        
        # Run optimization
        if self.optimizer:
            optimized_results, conflicts, service_ready, standby, ibl = self.optimizer.optimize_fleet_assignment(
                trainsets_df, constraints
            )
        else:
            # Fallback if optimizer not available
            optimized_results = []
            conflicts = []
            service_ready = 0
            standby = 0
            ibl = 0
        
        # Calculate performance metrics
        performance_metrics = self._calculate_performance_metrics(optimized_results, constraints)
        performance_metrics.update({
            'service_ready': service_ready,
            'standby': standby,
            'ibl_maintenance': ibl,
            'conflicts': conflicts,
            'data_updates': update_count,
            'processing_time': round((datetime.now() - start_time).total_seconds(), 2)
        })
        
        # Check for alerts
        alerts = []
        if self.alert_manager:
            alerts = self.alert_manager.check_alerts(trainsets_df, optimized_results, performance_metrics)
        
        # Store in history
        optimization_record = {
            'timestamp': datetime.now(),
            'metrics': performance_metrics,
            'constraints': constraints,
            'alert_count': len(alerts),
            'conflicts': conflicts
        }
        self.optimization_history.append(optimization_record)
        self.last_optimization_time = datetime.now()
        
        return optimized_results, performance_metrics, conflicts, alerts
    
    def _calculate_performance_metrics(self, optimized_results, constraints):
        """Calculate comprehensive performance metrics"""
        metrics = {}
        
        if not optimized_results:
            return {
                'fitness_compliance': 0,
                'maintenance_backlog': 0,
                'branding_compliance': 0,
                'avg_reliability': 0,
                'estimated_savings': 0,
                'energy_efficiency': 0
            }
        
        # Fitness metrics
        total_trainsets = len(optimized_results)
        fitness_valid_count = sum(1 for t in optimized_results 
                                 if (t['trainset_data']['fitness_rolling_stock'] and 
                                     t['trainset_data']['fitness_signalling'] and 
                                     t['trainset_data']['fitness_telecom']))
        metrics['fitness_compliance'] = round(fitness_valid_count / total_trainsets * 100, 1)
        
        # Maintenance metrics
        metrics['maintenance_backlog'] = sum(t['trainset_data']['job_cards_open'] for t in optimized_results)
        
        # Branding metrics
        branding_compliant = sum(1 for t in optimized_results 
                               if t['trainset_data']['branding_exposure_deficit'] == 0)
        metrics['branding_compliance'] = round(branding_compliant / total_trainsets * 100, 1)
        
        # Operational metrics
        avg_reliability = sum(t['trainset_data']['operational_reliability_score'] for t in optimized_results) / total_trainsets
        metrics['avg_reliability'] = round(avg_reliability, 1)
        
        # Economic metrics (simulated)
        metrics['estimated_savings'] = np.random.randint(5000, 20000)
        metrics['energy_efficiency'] = np.random.randint(85, 98)
        
        return metrics
    
    def get_optimization_trends(self):
        """Get historical optimization trends for analytics"""
        if not self.optimization_history:
            return None
            
        trends = {
            'timestamps': [record['timestamp'].isoformat() for record in self.optimization_history],
            'service_readiness': [record['metrics'].get('service_ready', 0) for record in self.optimization_history],
            'fitness_compliance': [record['metrics'].get('fitness_compliance', 0) for record in self.optimization_history],
            'alert_counts': [record['alert_count'] for record in self.optimization_history],
            'processing_times': [record['metrics'].get('processing_time', 0) for record in self.optimization_history]
        }
        return trends
    
    def generate_comprehensive_report(self, optimized_results, metrics, conflicts, report_type='daily_operations'):
        """Generate comprehensive report for management"""
        report = {
            'report_type': report_type,
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total_trainsets': len(optimized_results),
                'service_ready': metrics.get('service_ready', 0),
                'standby': metrics.get('standby', 0),
                'ibl_maintenance': metrics.get('ibl_maintenance', 0),
                'conflicts_detected': len(conflicts)
            },
            'performance_metrics': metrics,
            'conflicts': conflicts,
            'system_performance': {
                'last_optimization': self.last_optimization_time.isoformat() if self.last_optimization_time else None,
                'total_optimizations': len(self.optimization_history),
                'ml_model_status': 'Integrated' if self.predictive_model else 'Not Available',
                'data_sources_connected': {
                    'csv_files': True,
                    'real_time_data': self.data_integrator is not None
                }
            }
        }
        return report
    
    def get_system_status(self):
        """Get overall system status"""
        status = {
            'timestamp': datetime.now().isoformat(),
            'components': {
                'optimizer': 'Active' if self.optimizer else 'Inactive',
                'predictive_model': 'Active' if self.predictive_model else 'Inactive',
                'data_integrator': 'Active' if self.data_integrator else 'Inactive',
                'alert_manager': 'Active' if self.alert_manager else 'Inactive'
            },
            'optimization_history': {
                'total_runs': len(self.optimization_history),
                'last_run': self.last_optimization_time.isoformat() if self.last_optimization_time else None,
                'average_processing_time': self._calculate_average_processing_time()
            },
            'system_health': self._calculate_system_health()
        }
        return status
    
    def _calculate_average_processing_time(self):
        """Calculate average processing time from optimization history"""
        if not self.optimization_history:
            return 0
        
        processing_times = [record['metrics'].get('processing_time', 0) for record in self.optimization_history]
        return round(sum(processing_times) / len(processing_times), 2)
    
    def _calculate_system_health(self):
        """Calculate overall system health score"""
        health_score = 100
        
        # Deduct points for inactive components
        if not self.optimizer:
            health_score -= 25
        if not self.predictive_model:
            health_score -= 20
        if not self.data_integrator:
            health_score -= 15
        if not self.alert_manager:
            health_score -= 10
        
        # Deduct points for recent failures
        if self.optimization_history:
            recent_failures = sum(1 for record in self.optimization_history[-5:] 
                                if record['alert_count'] > 5)
            health_score -= recent_failures * 5
        
        return max(0, min(100, health_score))
    
    def reset_optimization_history(self):
        """Reset optimization history"""
        self.optimization_history = []
        self.last_optimization_time = None
    
    def get_optimization_summary(self):
        """Get summary of optimization performance"""
        if not self.optimization_history:
            return {
                'total_optimizations': 0,
                'average_service_ready': 0,
                'average_fitness_compliance': 0,
                'total_conflicts': 0,
                'average_processing_time': 0
            }
        
        total_optimizations = len(self.optimization_history)
        average_service_ready = sum(record['metrics'].get('service_ready', 0) for record in self.optimization_history) / total_optimizations
        average_fitness_compliance = sum(record['metrics'].get('fitness_compliance', 0) for record in self.optimization_history) / total_optimizations
        total_conflicts = sum(len(record['conflicts']) for record in self.optimization_history)
        average_processing_time = self._calculate_average_processing_time()
        
        return {
            'total_optimizations': total_optimizations,
            'average_service_ready': round(average_service_ready, 1),
            'average_fitness_compliance': round(average_fitness_compliance, 1),
            'total_conflicts': total_conflicts,
            'average_processing_time': average_processing_time
        }


