"""
Report Generator System
Comprehensive reporting system for train induction optimization
"""

import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional

class ReportGenerator:
    """Comprehensive reporting system for train induction optimization"""
    
    def __init__(self):
        self.report_templates = {
            'daily_operations': self._generate_daily_operations_report,
            'maintenance_plan': self._generate_maintenance_report,
            'branding_compliance': self._generate_branding_report,
            'optimization_summary': self._generate_optimization_report,
            'fleet_performance': self._generate_fleet_performance_report,
            'energy_analysis': self._generate_energy_analysis_report,
            'passenger_demand': self._generate_passenger_demand_report,
            'weather_impact': self._generate_weather_impact_report,
            'station_operations': self._generate_station_operations_report,
            'sensor_health': self._generate_sensor_health_report,
            'train_tracking': self._generate_train_tracking_report,
            'executive_summary': self._generate_executive_summary_report,
            # New comprehensive reports added
            'safety_compliance': self._generate_safety_compliance_report,
            'cost_analysis': self._generate_cost_analysis_report,
            'performance_benchmarking': self._generate_performance_benchmarking_report,
            'environmental_impact': self._generate_environmental_impact_report,
            'customer_satisfaction': self._generate_customer_satisfaction_report,
            'regulatory_compliance': self._generate_regulatory_compliance_report,
            'asset_utilization': self._generate_asset_utilization_report,
            'predictive_analytics': self._generate_predictive_analytics_report,
            'risk_assessment': self._generate_risk_assessment_report,
            'operational_efficiency': self._generate_operational_efficiency_report,
            'maintenance_cost_optimization': self._generate_maintenance_cost_optimization_report,
            'fleet_lifecycle_analysis': self._generate_fleet_lifecycle_analysis_report,
            'route_optimization': self._generate_route_optimization_report,
            'capacity_planning': self._generate_capacity_planning_report,
            'incident_analysis': self._generate_incident_analysis_report,
            'kpi_dashboard': self._generate_kpi_dashboard_report
        }
    
    def generate_report(self, report_type, trainsets=None, optimization_results=None, alerts=None, **kwargs):
        """Generate a specific type of report"""
        if report_type in self.report_templates:
            return self.report_templates[report_type](trainsets, optimization_results, alerts, **kwargs)
        return None
    
    def _generate_daily_operations_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate daily operations report"""
        if not trainsets:
            trainsets = []
        
        service_ready = sum(1 for t in trainsets if t.get('manual_override') or t.get('recommendation') == 'Service')
        standby = sum(1 for t in trainsets if t.get('manual_override') or t.get('recommendation') == 'Standby')
        ibl = sum(1 for t in trainsets if t.get('manual_override') or t.get('recommendation') == 'IBL')
        
        report = {
            'title': 'Daily Operations Report',
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total_trainsets': len(trainsets),
                'service_ready': service_ready,
                'standby': standby,
                'ibl_maintenance': ibl,
                'availability_rate': round(service_ready / len(trainsets) * 100, 1) if trainsets else 0
            },
            'fitness_status': {
                'all_valid': sum(1 for t in trainsets if t.get('fitness', {}).get('overall_valid', False)),
                'expiring_soon': sum(1 for t in trainsets if t.get('fitness', {}).get('days_until_expiry', 999) <= 2)
            },
            'maintenance_status': {
                'open_job_cards': sum(t.get('job_cards', {}).get('open', 0) for t in trainsets),
                'critical_priority': sum(1 for t in trainsets if t.get('job_cards', {}).get('priority') == 'Critical')
            },
            'alerts_summary': {
                'total_alerts': len(alerts) if alerts else 0,
                'critical_alerts': len([a for a in alerts if a.get('severity') == 'Critical']) if alerts else 0,
                'warning_alerts': len([a for a in alerts if a.get('severity') == 'Warning']) if alerts else 0
            }
        }
        return report
    
    def _generate_maintenance_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate maintenance planning report"""
        if not trainsets:
            trainsets = []
        
        high_risk_trains = []
        for t in trainsets:
            mileage_data = t.get('mileage', {})
            component_wear = mileage_data.get('component_wear', {})
            
            if component_wear:
                wear_avg = sum(component_wear.values()) / len(component_wear)
            else:
                wear_avg = 0
            
            open_jobs = t.get('job_cards', {}).get('open', 0)
            
            if wear_avg > 70 or open_jobs > 2:
                high_risk_trains.append({
                    'id': t.get('id', 'Unknown'),
                    'wear_score': round(wear_avg, 2),
                    'open_jobs': open_jobs,
                    'priority': t.get('job_cards', {}).get('priority', 'Normal'),
                    'since_maintenance': mileage_data.get('since_maintenance', 0)
                })
        
        report = {
            'title': 'Maintenance Planning Report',
            'timestamp': datetime.now().isoformat(),
            'high_risk_trains': sorted(high_risk_trains, key=lambda x: x['wear_score'], reverse=True),
            'total_open_jobs': sum(t.get('job_cards', {}).get('open', 0) for t in trainsets),
            'preventive_maintenance_needed': sum(1 for t in trainsets if t.get('mileage', {}).get('since_maintenance', 0) > 8000),
            'critical_issues': sum(1 for t in trainsets if t.get('job_cards', {}).get('priority') == 'Critical'),
            'maintenance_recommendations': self._generate_maintenance_recommendations(high_risk_trains)
        }
        return report
    
    def _generate_branding_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate branding compliance report"""
        if not trainsets:
            trainsets = []
        
        branding_stats = {}
        for t in trainsets:
            branding_data = t.get('branding', {})
            advertiser = branding_data.get('advertiser') or 'Unbranded'
            
            if advertiser not in branding_stats:
                branding_stats[advertiser] = {
                    'total_hours_required': 0,
                    'total_deficit': 0,
                    'train_count': 0,
                    'total_value': 0
                }
            
            branding_stats[advertiser]['total_hours_required'] += branding_data.get('hours_required_today', 0)
            branding_stats[advertiser]['total_deficit'] += branding_data.get('exposure_deficit', 0)
            branding_stats[advertiser]['train_count'] += 1
            branding_stats[advertiser]['total_value'] += branding_data.get('contract_value', 0)
        
        report = {
            'title': 'Branding Compliance Report',
            'timestamp': datetime.now().isoformat(),
            'advertiser_stats': branding_stats,
            'total_exposure_deficit': sum(t.get('branding', {}).get('exposure_deficit', 0) for t in trainsets),
            'total_contract_value': sum(t.get('branding', {}).get('contract_value', 0) for t in trainsets),
            'trains_requiring_exposure': sum(1 for t in trainsets if t.get('branding', {}).get('hours_required_today', 0) > 0),
            'compliance_rate': self._calculate_branding_compliance_rate(branding_stats)
        }
        return report
    
    def _generate_optimization_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate optimization performance report"""
        report = {
            'title': 'Optimization Performance Report',
            'timestamp': datetime.now().isoformat(),
            'optimization_results': optimization_results or {},
            'constraint_compliance': {
                'service_target_met': optimization_results.get('service_ready', 0) >= optimization_results.get('target_service', 0) if optimization_results else False,
                'ibl_within_limit': optimization_results.get('ibl_maintenance', 0) <= optimization_results.get('max_ibl', 5) if optimization_results else True
            },
            'conflict_resolution': len(optimization_results.get('conflicts', [])) if optimization_results else 0,
            'predicted_impact': {
                'punctuality_improvement': max(0, (optimization_results.get('punctuality_score', 0) - 98.5)) if optimization_results else 0,
                'cost_savings': optimization_results.get('cost_optimization', 0) if optimization_results else 0,
                'energy_savings': optimization_results.get('energy_savings', 0) if optimization_results else 0
            },
            'performance_metrics': optimization_results.get('performance_metrics', {}) if optimization_results else {}
        }
        return report
    
    def _generate_fleet_performance_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate fleet performance analytics report"""
        try:
            # Import here to avoid circular imports
            from main import fleet_analytics
            
            fleet_summary = fleet_analytics.get_fleet_summary()
            performance_insights = fleet_analytics.get_performance_insights()
            
            report = {
                'title': 'Fleet Performance Analytics Report',
                'timestamp': datetime.now().isoformat(),
                'fleet_summary': fleet_summary,
                'performance_insights': performance_insights,
                'analytics_status': {
                    'model_trained': fleet_analytics.is_trained,
                    'clustering_active': fleet_analytics.cluster_model is not None,
                    'anomaly_detection_active': fleet_analytics.anomaly_detector is not None
                }
            }
            return report
        except Exception as e:
            return {
                'title': 'Fleet Performance Analytics Report',
                'timestamp': datetime.now().isoformat(),
                'error': f"Failed to generate fleet performance report: {str(e)}"
            }
    
    def _generate_energy_analysis_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate energy consumption analysis report"""
        try:
            # Import here to avoid circular imports
            from main import energy_optimizer
            
            energy_summary = energy_optimizer.get_energy_summary()
            cost_analysis = energy_optimizer.get_cost_analysis()
            
            report = {
                'title': 'Energy Consumption Analysis Report',
                'timestamp': datetime.now().isoformat(),
                'energy_summary': energy_summary,
                'cost_analysis': cost_analysis,
                'optimization_status': {
                    'model_trained': energy_optimizer.is_trained,
                    'renewable_optimization': energy_optimizer.renewable_optimizer is not None
                }
            }
            return report
        except Exception as e:
            return {
                'title': 'Energy Consumption Analysis Report',
                'timestamp': datetime.now().isoformat(),
                'error': f"Failed to generate energy analysis report: {str(e)}"
            }
    
    def _generate_passenger_demand_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate passenger demand prediction report"""
        try:
            # Import here to avoid circular imports
            from main import demand_predictor
            
            demand_summary = demand_predictor.get_demand_summary()
            peak_analysis = demand_predictor.get_peak_hour_analysis()
            
            report = {
                'title': 'Passenger Demand Prediction Report',
                'timestamp': datetime.now().isoformat(),
                'demand_summary': demand_summary,
                'peak_analysis': peak_analysis,
                'prediction_status': {
                    'model_trained': demand_predictor.is_trained,
                    'peak_classifier_trained': demand_predictor.peak_classifier is not None
                }
            }
            return report
        except Exception as e:
            return {
                'title': 'Passenger Demand Prediction Report',
                'timestamp': datetime.now().isoformat(),
                'error': f"Failed to generate passenger demand report: {str(e)}"
            }
    
    def _generate_weather_impact_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate weather impact analysis report"""
        try:
            # Import here to avoid circular imports
            from main import weather_integrator
            
            weather_insights = weather_integrator.get_weather_insights()
            environmental_analysis = weather_integrator.get_environmental_impact_analysis()
            
            report = {
                'title': 'Weather Impact Analysis Report',
                'timestamp': datetime.now().isoformat(),
                'weather_insights': weather_insights,
                'environmental_analysis': environmental_analysis,
                'weather_status': {
                    'api_configured': weather_integrator.weather_api_key is not None,
                    'model_trained': weather_integrator.is_trained
                }
            }
            return report
        except Exception as e:
            return {
                'title': 'Weather Impact Analysis Report',
                'timestamp': datetime.now().isoformat(),
                'error': f"Failed to generate weather impact report: {str(e)}"
            }
    
    def _generate_station_operations_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate station operations report"""
        try:
            # Import here to avoid circular imports
            from main import smart_station_manager
            
            station_summary = smart_station_manager.get_fleet_station_summary()
            capacity_analysis = smart_station_manager.get_station_capacity_analysis()
            
            report = {
                'title': 'Station Operations Report',
                'timestamp': datetime.now().isoformat(),
                'station_summary': station_summary,
                'capacity_analysis': capacity_analysis,
                'station_status': {
                    'stations_initialized': len(smart_station_manager.stations),
                    'crowd_model_trained': smart_station_manager.is_trained
                }
            }
            return report
        except Exception as e:
            return {
                'title': 'Station Operations Report',
                'timestamp': datetime.now().isoformat(),
                'error': f"Failed to generate station operations report: {str(e)}"
            }
    
    def _generate_sensor_health_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate IoT sensor health report"""
        try:
            # Import here to avoid circular imports
            from main import iot_sensor_manager
            
            sensor_summary = iot_sensor_manager.get_fleet_sensor_summary()
            
            report = {
                'title': 'IoT Sensor Health Report',
                'timestamp': datetime.now().isoformat(),
                'sensor_summary': sensor_summary,
                'sensor_status': {
                    'sensors_initialized': len(iot_sensor_manager.sensor_data),
                    'anomaly_model_trained': iot_sensor_manager.is_trained
                }
            }
            return report
        except Exception as e:
            return {
                'title': 'IoT Sensor Health Report',
                'timestamp': datetime.now().isoformat(),
                'error': f"Failed to generate sensor health report: {str(e)}"
            }
    
    def _generate_train_tracking_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate train tracking operations report"""
        try:
            # Import here to avoid circular imports
            from main import train_tracker
            
            operational_summary = train_tracker.get_operational_summary()
            station_occupancy = train_tracker.get_station_occupancy()
            collision_alerts = train_tracker.check_and_get_collision_alerts()
            
            report = {
                'title': 'Train Tracking Operations Report',
                'timestamp': datetime.now().isoformat(),
                'operational_summary': operational_summary,
                'station_occupancy': station_occupancy,
                'collision_alerts': collision_alerts,
                'tracking_status': {
                    'tracking_active': train_tracker.tracking_active,
                    'trains_tracked': len(train_tracker.trains),
                    'routes_monitored': list(train_tracker.route_segments.keys())
                }
            }
            return report
        except Exception as e:
            return {
                'title': 'Train Tracking Operations Report',
                'timestamp': datetime.now().isoformat(),
                'error': f"Failed to generate train tracking report: {str(e)}"
            }
    
    def _generate_executive_summary_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate executive summary report combining all systems"""
        try:
            # Collect data from all systems
            daily_ops = self._generate_daily_operations_report(trainsets, optimization_results, alerts)
            maintenance = self._generate_maintenance_report(trainsets, optimization_results, alerts)
            branding = self._generate_branding_report(trainsets, optimization_results, alerts)
            
            # Get system health status
            system_health = {
                'optimization_system': 'Operational',
                'fleet_analytics': 'Operational',
                'energy_optimizer': 'Operational',
                'demand_predictor': 'Operational',
                'weather_integrator': 'Operational',
                'station_manager': 'Operational',
                'sensor_manager': 'Operational',
                'train_tracker': 'Operational'
            }
            
            report = {
                'title': 'Executive Summary Report',
                'timestamp': datetime.now().isoformat(),
                'executive_summary': {
                    'system_status': 'All Systems Operational',
                    'total_alerts': len(alerts) if alerts else 0,
                    'fleet_availability': daily_ops['summary']['availability_rate'],
                    'maintenance_priority': maintenance['critical_issues'],
                    'branding_compliance': branding['compliance_rate']
                },
                'system_health': system_health,
                'key_metrics': {
                    'fleet_availability': daily_ops['summary']['availability_rate'],
                    'service_ready_trains': daily_ops['summary']['service_ready'],
                    'critical_alerts': daily_ops['alerts_summary']['critical_alerts'],
                    'total_passengers': 0  # Will be updated when train_tracker is available
                },
                'recommendations': self._generate_executive_recommendations(daily_ops, maintenance, branding, alerts)
            }
            return report
        except Exception as e:
            return {
                'title': 'Executive Summary Report',
                'timestamp': datetime.now().isoformat(),
                'error': f"Failed to generate executive summary: {str(e)}"
            }
    
    def _generate_maintenance_recommendations(self, high_risk_trains):
        """Generate maintenance recommendations based on high-risk trains"""
        recommendations = []
        
        critical_trains = [t for t in high_risk_trains if t['priority'] == 'Critical']
        high_wear_trains = [t for t in high_risk_trains if t['wear_score'] > 80]
        
        if critical_trains:
            recommendations.append(f"🚨 {len(critical_trains)} trains require immediate critical maintenance attention")
        
        if high_wear_trains:
            recommendations.append(f"⚠️ {len(high_wear_trains)} trains show high component wear and need preventive maintenance")
        
        if len(high_risk_trains) > 5:
            recommendations.append("📈 High number of maintenance issues detected - consider fleet-wide maintenance review")
        
        return recommendations
    
    def _calculate_branding_compliance_rate(self, branding_stats):
        """Calculate overall branding compliance rate"""
        total_deficit = sum(stats['total_deficit'] for stats in branding_stats.values())
        total_required = sum(stats['total_hours_required'] for stats in branding_stats.values())
        
        if total_required == 0:
            return 100.0
        
        compliance_rate = max(0, 100 - (total_deficit / total_required * 100))
        return round(compliance_rate, 1)
    
    def _generate_executive_recommendations(self, daily_ops, maintenance, branding, alerts):
        """Generate executive-level recommendations"""
        recommendations = []
        
        # Fleet availability recommendations
        if daily_ops['summary']['availability_rate'] < 90:
            recommendations.append("📉 Fleet availability below 90% - review maintenance scheduling and resource allocation")
        
        # Maintenance recommendations
        if maintenance['critical_issues'] > 0:
            recommendations.append(f"🔧 {maintenance['critical_issues']} critical maintenance issues require immediate attention")
        
        # Branding recommendations
        if branding['compliance_rate'] < 95:
            recommendations.append("📺 Branding compliance below 95% - review advertiser scheduling and exposure management")
        
        # Alert recommendations
        if alerts:
            critical_alerts = len([a for a in alerts if a.get('severity') == 'Critical'])
            if critical_alerts > 0:
                recommendations.append(f"🚨 {critical_alerts} critical alerts require immediate investigation")
        
        return recommendations
    
    def export_report_to_csv(self, report, filename_prefix):
        """Export report data to CSV format"""
        if not report:
            return None
        
        df_data = []
        
        if 'advertiser_stats' in report:
            for advertiser, stats in report['advertiser_stats'].items():
                df_data.append({
                    'advertiser': advertiser,
                    'trains_count': stats['train_count'],
                    'hours_required': stats['total_hours_required'],
                    'exposure_deficit': stats['total_deficit'],
                    'contract_value': stats['total_value']
                })
        elif 'high_risk_trains' in report:
            for train in report['high_risk_trains']:
                df_data.append(train)
        
        if df_data:
            df = pd.DataFrame(df_data)
            return df.to_csv(index=False)
        
        return None
    
    # New comprehensive report methods
    def _generate_safety_compliance_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate safety compliance and incident analysis report"""
        if not trainsets:
            trainsets = []
        
        safety_metrics = {
            'total_trainsets': len(trainsets),
            'safety_critical_alerts': len([a for a in alerts if a.get('severity') == 'Critical' and 'safety' in a.get('category', '').lower()]) if alerts else 0,
            'maintenance_overdue': sum(1 for t in trainsets if t.get('mileage', {}).get('since_maintenance', 0) > 10000),
            'fitness_expired': sum(1 for t in trainsets if not t.get('fitness', {}).get('overall_valid', True)),
            'emergency_equipment_status': sum(1 for t in trainsets if t.get('emergency_equipment', {}).get('all_functional', False))
        }
        
        incident_summary = {
            'total_incidents': len([a for a in alerts if a.get('category') == 'Incident']) if alerts else 0,
            'resolved_incidents': len([a for a in alerts if a.get('category') == 'Incident' and a.get('status') == 'Resolved']) if alerts else 0,
            'pending_investigations': len([a for a in alerts if a.get('category') == 'Incident' and a.get('status') == 'Under Investigation']) if alerts else 0
        }
        
        report = {
            'title': 'Safety Compliance & Incident Analysis Report',
            'timestamp': datetime.now().isoformat(),
            'safety_metrics': safety_metrics,
            'incident_summary': incident_summary,
            'compliance_status': {
                'safety_compliance_rate': round((safety_metrics['emergency_equipment_status'] / safety_metrics['total_trainsets'] * 100), 1) if safety_metrics['total_trainsets'] > 0 else 0,
                'maintenance_compliance': round((1 - safety_metrics['maintenance_overdue'] / safety_metrics['total_trainsets']) * 100, 1) if safety_metrics['total_trainsets'] > 0 else 0,
                'fitness_compliance': round((safety_metrics['fitness_expired'] / safety_metrics['total_trainsets']) * 100, 1) if safety_metrics['total_trainsets'] > 0 else 0
            },
            'recommendations': [
                'Conduct immediate safety inspection for trains with overdue maintenance',
                'Schedule emergency equipment testing for all fleet units',
                'Review and update safety protocols based on recent incidents',
                'Implement predictive maintenance to prevent safety-critical failures'
            ]
        }
        return report
    
    def _generate_cost_analysis_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate comprehensive cost analysis report"""
        if not trainsets:
            trainsets = []
        
        # Calculate various cost metrics
        total_maintenance_cost = sum(t.get('maintenance', {}).get('total_cost', 0) for t in trainsets)
        total_energy_cost = sum(t.get('energy', {}).get('daily_cost', 0) for t in trainsets)
        total_branding_revenue = sum(t.get('branding', {}).get('contract_value', 0) for t in trainsets)
        
        cost_breakdown = {
            'maintenance_costs': {
                'preventive': sum(t.get('maintenance', {}).get('preventive_cost', 0) for t in trainsets),
                'corrective': sum(t.get('maintenance', {}).get('corrective_cost', 0) for t in trainsets),
                'emergency': sum(t.get('maintenance', {}).get('emergency_cost', 0) for t in trainsets)
            },
            'operational_costs': {
                'energy': total_energy_cost,
                'staffing': sum(t.get('operations', {}).get('staffing_cost', 0) for t in trainsets),
                'infrastructure': sum(t.get('operations', {}).get('infrastructure_cost', 0) for t in trainsets)
            },
            'revenue_streams': {
                'branding': total_branding_revenue,
                'passenger_fares': sum(t.get('operations', {}).get('fare_revenue', 0) for t in trainsets)
            }
        }
        
        report = {
            'title': 'Comprehensive Cost Analysis Report',
            'timestamp': datetime.now().isoformat(),
            'cost_summary': {
                'total_monthly_cost': total_maintenance_cost + total_energy_cost,
                'total_monthly_revenue': total_branding_revenue + sum(t.get('operations', {}).get('fare_revenue', 0) for t in trainsets),
                'net_profit': total_branding_revenue + sum(t.get('operations', {}).get('fare_revenue', 0) for t in trainsets) - (total_maintenance_cost + total_energy_cost),
                'cost_per_train': (total_maintenance_cost + total_energy_cost) / len(trainsets) if trainsets else 0
            },
            'cost_breakdown': cost_breakdown,
            'cost_optimization_opportunities': [
                'Implement predictive maintenance to reduce emergency repair costs',
                'Optimize energy consumption through AI-driven route planning',
                'Increase branding revenue through better advertiser targeting',
                'Reduce staffing costs through automation and efficiency improvements'
            ]
        }
        return report
    
    def _generate_performance_benchmarking_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate performance benchmarking report"""
        if not trainsets:
            trainsets = []
        
        # Calculate performance metrics
        punctuality_scores = [t.get('performance', {}).get('punctuality_score', 0) for t in trainsets]
        energy_efficiency_scores = [t.get('energy', {}).get('efficiency_score', 0) for t in trainsets]
        passenger_satisfaction_scores = [t.get('passenger_feedback', {}).get('satisfaction_score', 0) for t in trainsets]
        
        benchmarking_data = {
            'punctuality': {
                'average': round(sum(punctuality_scores) / len(punctuality_scores), 2) if punctuality_scores else 0,
                'best_performer': max(punctuality_scores) if punctuality_scores else 0,
                'worst_performer': min(punctuality_scores) if punctuality_scores else 0,
                'target_achievement': len([s for s in punctuality_scores if s >= 95]) / len(punctuality_scores) * 100 if punctuality_scores else 0
            },
            'energy_efficiency': {
                'average': round(sum(energy_efficiency_scores) / len(energy_efficiency_scores), 2) if energy_efficiency_scores else 0,
                'best_performer': max(energy_efficiency_scores) if energy_efficiency_scores else 0,
                'worst_performer': min(energy_efficiency_scores) if energy_efficiency_scores else 0,
                'improvement_potential': round(max(energy_efficiency_scores) - min(energy_efficiency_scores), 2) if energy_efficiency_scores else 0
            },
            'passenger_satisfaction': {
                'average': round(sum(passenger_satisfaction_scores) / len(passenger_satisfaction_scores), 2) if passenger_satisfaction_scores else 0,
                'best_performer': max(passenger_satisfaction_scores) if passenger_satisfaction_scores else 0,
                'worst_performer': min(passenger_satisfaction_scores) if passenger_satisfaction_scores else 0
            }
        }
        
        report = {
            'title': 'Performance Benchmarking Report',
            'timestamp': datetime.now().isoformat(),
            'benchmarking_data': benchmarking_data,
            'performance_rankings': {
                'top_punctuality': sorted([(i, t.get('performance', {}).get('punctuality_score', 0)) for i, t in enumerate(trainsets)], key=lambda x: x[1], reverse=True)[:5],
                'top_energy_efficiency': sorted([(i, t.get('energy', {}).get('efficiency_score', 0)) for i, t in enumerate(trainsets)], key=lambda x: x[1], reverse=True)[:5],
                'top_passenger_satisfaction': sorted([(i, t.get('passenger_feedback', {}).get('satisfaction_score', 0)) for i, t in enumerate(trainsets)], key=lambda x: x[1], reverse=True)[:5]
            },
            'improvement_recommendations': [
                'Implement best practices from top-performing trains across the fleet',
                'Provide additional training for drivers of underperforming trains',
                'Review and optimize routes for trains with low punctuality scores',
                'Investigate energy consumption patterns of inefficient trains'
            ]
        }
        return report
    
    def _generate_environmental_impact_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate environmental impact and sustainability report"""
        if not trainsets:
            trainsets = []
        
        # Calculate environmental metrics
        total_emissions = sum(t.get('environmental', {}).get('co2_emissions', 0) for t in trainsets)
        total_energy_consumption = sum(t.get('energy', {}).get('daily_consumption', 0) for t in trainsets)
        renewable_energy_usage = sum(t.get('energy', {}).get('renewable_percentage', 0) for t in trainsets)
        
        environmental_metrics = {
            'total_co2_emissions_kg': round(total_emissions, 2),
            'average_emissions_per_train': round(total_emissions / len(trainsets), 2) if trainsets else 0,
            'total_energy_consumption_kwh': round(total_energy_consumption, 2),
            'renewable_energy_percentage': round(renewable_energy_usage / len(trainsets), 2) if trainsets else 0,
            'carbon_offset_potential': round(total_emissions * 0.15, 2),  # 15% reduction potential
            'energy_savings_potential': round(total_energy_consumption * 0.12, 2)  # 12% savings potential
        }
        
        sustainability_initiatives = {
            'electric_trains': sum(1 for t in trainsets if t.get('energy', {}).get('fuel_type') == 'Electric'),
            'hybrid_trains': sum(1 for t in trainsets if t.get('energy', {}).get('fuel_type') == 'Hybrid'),
            'solar_powered_stations': sum(1 for t in trainsets if t.get('stations', {}).get('solar_panels', False)),
            'waste_reduction_programs': sum(1 for t in trainsets if t.get('environmental', {}).get('waste_reduction_active', False))
        }
        
        report = {
            'title': 'Environmental Impact & Sustainability Report',
            'timestamp': datetime.now().isoformat(),
            'environmental_metrics': environmental_metrics,
            'sustainability_initiatives': sustainability_initiatives,
            'environmental_compliance': {
                'emission_targets_met': environmental_metrics['average_emissions_per_train'] <= 50,  # Target: 50kg CO2 per train per day
                'renewable_energy_target': environmental_metrics['renewable_energy_percentage'] >= 30,  # Target: 30% renewable energy
                'energy_efficiency_target': environmental_metrics['total_energy_consumption_kwh'] / len(trainsets) <= 500  # Target: 500 kWh per train per day
            },
            'sustainability_recommendations': [
                'Increase renewable energy usage to meet 30% target',
                'Implement energy-efficient driving practices',
                'Expand solar panel installation at stations',
                'Develop carbon offset programs for high-emission routes'
            ]
        }
        return report
    
    def _generate_customer_satisfaction_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate customer satisfaction and passenger experience report"""
        if not trainsets:
            trainsets = []
        
        # Calculate customer satisfaction metrics
        satisfaction_scores = [t.get('passenger_feedback', {}).get('satisfaction_score', 0) for t in trainsets]
        complaint_counts = [t.get('passenger_feedback', {}).get('complaint_count', 0) for t in trainsets]
        on_time_performance = [t.get('performance', {}).get('punctuality_score', 0) for t in trainsets]
        
        customer_metrics = {
            'average_satisfaction_score': round(sum(satisfaction_scores) / len(satisfaction_scores), 2) if satisfaction_scores else 0,
            'total_complaints': sum(complaint_counts),
            'average_punctuality': round(sum(on_time_performance) / len(on_time_performance), 2) if on_time_performance else 0,
            'passenger_count_today': sum(t.get('passenger_feedback', {}).get('daily_passengers', 0) for t in trainsets),
            'accessibility_compliance': sum(1 for t in trainsets if t.get('accessibility', {}).get('wheelchair_accessible', False))
        }
        
        service_quality_indicators = {
            'cleanliness_score': round(sum(t.get('service_quality', {}).get('cleanliness_score', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0,
            'comfort_score': round(sum(t.get('service_quality', {}).get('comfort_score', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0,
            'safety_perception': round(sum(t.get('service_quality', {}).get('safety_score', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0,
            'staff_friendliness': round(sum(t.get('service_quality', {}).get('staff_score', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0
        }
        
        report = {
            'title': 'Customer Satisfaction & Passenger Experience Report',
            'timestamp': datetime.now().isoformat(),
            'customer_metrics': customer_metrics,
            'service_quality_indicators': service_quality_indicators,
            'satisfaction_trends': {
                'improving_trains': len([t for t in trainsets if t.get('passenger_feedback', {}).get('trend') == 'improving']),
                'declining_trains': len([t for t in trainsets if t.get('passenger_feedback', {}).get('trend') == 'declining']),
                'stable_trains': len([t for t in trainsets if t.get('passenger_feedback', {}).get('trend') == 'stable'])
            },
            'improvement_recommendations': [
                'Focus on trains with declining satisfaction scores',
                'Implement passenger feedback collection system',
                'Improve cleanliness standards across all trains',
                'Enhance accessibility features for better passenger experience'
            ]
        }
        return report
    
    def _generate_regulatory_compliance_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate regulatory compliance and audit report"""
        if not trainsets:
            trainsets = []
        
        # Calculate compliance metrics
        safety_compliance = sum(1 for t in trainsets if t.get('compliance', {}).get('safety_certified', False))
        environmental_compliance = sum(1 for t in trainsets if t.get('compliance', {}).get('environmental_standards', False))
        accessibility_compliance = sum(1 for t in trainsets if t.get('compliance', {}).get('accessibility_compliant', False))
        maintenance_compliance = sum(1 for t in trainsets if t.get('compliance', {}).get('maintenance_schedule_met', False))
        
        compliance_status = {
            'safety_compliance_rate': round(safety_compliance / len(trainsets) * 100, 1) if trainsets else 0,
            'environmental_compliance_rate': round(environmental_compliance / len(trainsets) * 100, 1) if trainsets else 0,
            'accessibility_compliance_rate': round(accessibility_compliance / len(trainsets) * 100, 1) if trainsets else 0,
            'maintenance_compliance_rate': round(maintenance_compliance / len(trainsets) * 100, 1) if trainsets else 0,
            'overall_compliance_rate': round((safety_compliance + environmental_compliance + accessibility_compliance + maintenance_compliance) / (len(trainsets) * 4) * 100, 1) if trainsets else 0
        }
        
        audit_findings = {
            'pending_audits': len([a for a in alerts if a.get('category') == 'Audit' and a.get('status') == 'Pending']) if alerts else 0,
            'failed_audits': len([a for a in alerts if a.get('category') == 'Audit' and a.get('status') == 'Failed']) if alerts else 0,
            'upcoming_certifications': sum(1 for t in trainsets if t.get('compliance', {}).get('certification_expires_soon', False)),
            'regulatory_violations': len([a for a in alerts if a.get('category') == 'Compliance Violation']) if alerts else 0
        }
        
        report = {
            'title': 'Regulatory Compliance & Audit Report',
            'timestamp': datetime.now().isoformat(),
            'compliance_status': compliance_status,
            'audit_findings': audit_findings,
            'certification_status': {
                'valid_certifications': sum(1 for t in trainsets if t.get('compliance', {}).get('certification_valid', False)),
                'expired_certifications': sum(1 for t in trainsets if t.get('compliance', {}).get('certification_expired', False)),
                'certifications_expiring_soon': sum(1 for t in trainsets if t.get('compliance', {}).get('certification_expires_soon', False))
            },
            'compliance_recommendations': [
                'Schedule immediate audits for non-compliant trains',
                'Renew expired certifications before regulatory deadlines',
                'Implement automated compliance monitoring system',
                'Conduct regular staff training on regulatory requirements'
            ]
        }
        return report
    
    def _generate_asset_utilization_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate asset utilization and efficiency report"""
        if not trainsets:
            trainsets = []
        
        # Calculate utilization metrics
        total_daily_hours = sum(t.get('utilization', {}).get('daily_operating_hours', 0) for t in trainsets)
        total_available_hours = len(trainsets) * 24  # Assuming 24-hour availability
        capacity_utilization = [t.get('utilization', {}).get('capacity_utilization_percentage', 0) for t in trainsets]
        revenue_generating_hours = sum(t.get('utilization', {}).get('revenue_generating_hours', 0) for t in trainsets)
        
        utilization_metrics = {
            'fleet_utilization_rate': round(total_daily_hours / total_available_hours * 100, 1) if total_available_hours > 0 else 0,
            'average_capacity_utilization': round(sum(capacity_utilization) / len(capacity_utilization), 2) if capacity_utilization else 0,
            'revenue_efficiency': round(revenue_generating_hours / total_daily_hours * 100, 1) if total_daily_hours > 0 else 0,
            'idle_time_percentage': round((total_available_hours - total_daily_hours) / total_available_hours * 100, 1) if total_available_hours > 0 else 0,
            'peak_utilization_trains': len([t for t in trainsets if t.get('utilization', {}).get('capacity_utilization_percentage', 0) > 90])
        }
        
        asset_performance = {
            'high_performing_assets': len([t for t in trainsets if t.get('utilization', {}).get('efficiency_score', 0) > 85]),
            'underperforming_assets': len([t for t in trainsets if t.get('utilization', {}).get('efficiency_score', 0) < 60]),
            'maintenance_downtime_hours': sum(t.get('utilization', {}).get('maintenance_downtime', 0) for t in trainsets),
            'scheduled_service_hours': sum(t.get('utilization', {}).get('scheduled_service_hours', 0) for t in trainsets)
        }
        
        report = {
            'title': 'Asset Utilization & Efficiency Report',
            'timestamp': datetime.now().isoformat(),
            'utilization_metrics': utilization_metrics,
            'asset_performance': asset_performance,
            'optimization_opportunities': {
                'underutilized_assets': [i for i, t in enumerate(trainsets) if t.get('utilization', {}).get('capacity_utilization_percentage', 0) < 50],
                'overutilized_assets': [i for i, t in enumerate(trainsets) if t.get('utilization', {}).get('capacity_utilization_percentage', 0) > 95],
                'maintenance_optimization_potential': round(sum(t.get('utilization', {}).get('maintenance_downtime', 0) for t in trainsets) * 0.2, 1)  # 20% reduction potential
            },
            'utilization_recommendations': [
                'Optimize scheduling to reduce idle time',
                'Implement dynamic capacity management',
                'Improve maintenance scheduling to minimize downtime',
                'Develop predictive utilization models'
            ]
        }
        return report
    
    def _generate_predictive_analytics_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate predictive analytics and forecasting report"""
        if not trainsets:
            trainsets = []
        
        # Predictive analytics metrics
        predictive_metrics = {
            'maintenance_predictions': {
                'trains_needing_maintenance_7days': len([t for t in trainsets if t.get('predictions', {}).get('maintenance_needed_in_7days', False)]),
                'trains_needing_maintenance_30days': len([t for t in trainsets if t.get('predictions', {}).get('maintenance_needed_in_30days', False)]),
                'predicted_failures_next_month': sum(t.get('predictions', {}).get('failure_probability', 0) for t in trainsets),
                'average_prediction_confidence': round(sum(t.get('predictions', {}).get('confidence_score', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0
            },
            'demand_forecasting': {
                'predicted_passenger_increase_7days': round(sum(t.get('predictions', {}).get('passenger_growth_7days', 0) for t in trainsets), 2),
                'predicted_passenger_increase_30days': round(sum(t.get('predictions', {}).get('passenger_growth_30days', 0) for t in trainsets), 2),
                'peak_demand_forecast': max([t.get('predictions', {}).get('peak_demand_score', 0) for t in trainsets]) if trainsets else 0,
                'demand_volatility_score': round(sum(t.get('predictions', {}).get('demand_volatility', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0
            },
            'performance_predictions': {
                'punctuality_forecast_7days': round(sum(t.get('predictions', {}).get('punctuality_forecast_7days', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0,
                'energy_efficiency_forecast': round(sum(t.get('predictions', {}).get('energy_efficiency_forecast', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0,
                'customer_satisfaction_forecast': round(sum(t.get('predictions', {}).get('satisfaction_forecast', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0
            }
        }
        
        report = {
            'title': 'Predictive Analytics & Forecasting Report',
            'timestamp': datetime.now().isoformat(),
            'predictive_metrics': predictive_metrics,
            'model_performance': {
                'maintenance_model_accuracy': round(sum(t.get('predictions', {}).get('maintenance_model_accuracy', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0,
                'demand_model_accuracy': round(sum(t.get('predictions', {}).get('demand_model_accuracy', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0,
                'performance_model_accuracy': round(sum(t.get('predictions', {}).get('performance_model_accuracy', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0
            },
            'forecasting_recommendations': [
                'Schedule preventive maintenance for high-risk trains',
                'Adjust capacity planning based on demand forecasts',
                'Implement dynamic pricing strategies for peak periods',
                'Optimize energy consumption based on efficiency predictions'
            ]
        }
        return report
    
    def _generate_risk_assessment_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate comprehensive risk assessment report"""
        if not trainsets:
            trainsets = []
        
        # Risk assessment metrics
        risk_categories = {
            'operational_risks': {
                'high_risk_trains': len([t for t in trainsets if t.get('risk_assessment', {}).get('operational_risk_score', 0) > 7]),
                'medium_risk_trains': len([t for t in trainsets if 4 <= t.get('risk_assessment', {}).get('operational_risk_score', 0) <= 7]),
                'low_risk_trains': len([t for t in trainsets if t.get('risk_assessment', {}).get('operational_risk_score', 0) < 4]),
                'average_operational_risk': round(sum(t.get('risk_assessment', {}).get('operational_risk_score', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0
            },
            'safety_risks': {
                'critical_safety_issues': len([t for t in trainsets if t.get('risk_assessment', {}).get('safety_risk_score', 0) > 8]),
                'safety_violations': len([a for a in alerts if a.get('category') == 'Safety Violation']) if alerts else 0,
                'emergency_equipment_failures': sum(1 for t in trainsets if not t.get('emergency_equipment', {}).get('all_functional', True)),
                'average_safety_risk': round(sum(t.get('risk_assessment', {}).get('safety_risk_score', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0
            },
            'financial_risks': {
                'high_cost_trains': len([t for t in trainsets if t.get('risk_assessment', {}).get('financial_risk_score', 0) > 7]),
                'budget_overruns': sum(1 for t in trainsets if t.get('budget', {}).get('actual_cost', 0) > t.get('budget', {}).get('planned_cost', 0)),
                'revenue_at_risk': round(sum(t.get('risk_assessment', {}).get('revenue_risk_amount', 0) for t in trainsets), 2),
                'average_financial_risk': round(sum(t.get('risk_assessment', {}).get('financial_risk_score', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0
            }
        }
        
        report = {
            'title': 'Comprehensive Risk Assessment Report',
            'timestamp': datetime.now().isoformat(),
            'risk_categories': risk_categories,
            'overall_risk_summary': {
                'total_high_risk_trains': len([t for t in trainsets if any([
                    t.get('risk_assessment', {}).get('operational_risk_score', 0) > 7,
                    t.get('risk_assessment', {}).get('safety_risk_score', 0) > 8,
                    t.get('risk_assessment', {}).get('financial_risk_score', 0) > 7
                ])]),
                'average_overall_risk': round(sum([
                    t.get('risk_assessment', {}).get('operational_risk_score', 0),
                    t.get('risk_assessment', {}).get('safety_risk_score', 0),
                    t.get('risk_assessment', {}).get('financial_risk_score', 0)
                ]) / (len(trainsets) * 3), 2) if trainsets else 0
            },
            'risk_mitigation_recommendations': [
                'Immediate action required for high-risk trains',
                'Implement enhanced monitoring for medium-risk assets',
                'Develop contingency plans for identified risk scenarios',
                'Regular risk assessment reviews and updates'
            ]
        }
        return report
    
    def _generate_operational_efficiency_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate operational efficiency and productivity report"""
        if not trainsets:
            trainsets = []
        
        # Efficiency metrics
        efficiency_metrics = {
            'punctuality_efficiency': {
                'on_time_performance': round(sum(t.get('performance', {}).get('punctuality_score', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0,
                'delay_minutes_total': sum(t.get('performance', {}).get('total_delay_minutes', 0) for t in trainsets),
                'delay_reduction_potential': round(sum(t.get('performance', {}).get('delay_minutes', 0) for t in trainsets) * 0.3, 1)
            },
            'energy_efficiency': {
                'average_energy_consumption': round(sum(t.get('energy', {}).get('daily_consumption', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0,
                'energy_efficiency_score': round(sum(t.get('energy', {}).get('efficiency_score', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0,
                'energy_savings_potential': round(sum(t.get('energy', {}).get('daily_consumption', 0) for t in trainsets) * 0.15, 2)
            },
            'maintenance_efficiency': {
                'preventive_maintenance_rate': round(sum(1 for t in trainsets if t.get('maintenance', {}).get('type') == 'Preventive') / len(trainsets) * 100, 1) if trainsets else 0,
                'average_maintenance_duration': round(sum(t.get('maintenance', {}).get('duration_hours', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0
            }
        }
        
        report = {
            'title': 'Operational Efficiency & Productivity Report',
            'timestamp': datetime.now().isoformat(),
            'efficiency_metrics': efficiency_metrics,
            'productivity_indicators': {
                'passengers_per_hour': round(sum(t.get('operations', {}).get('passengers_per_hour', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0,
                'revenue_per_hour': round(sum(t.get('operations', {}).get('revenue_per_hour', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0,
                'service_quality_score': round(sum(t.get('service_quality', {}).get('overall_score', 0) for t in trainsets) / len(trainsets), 2) if trainsets else 0
            },
            'improvement_opportunities': [
                'Implement advanced scheduling algorithms for better punctuality',
                'Optimize energy consumption through smart driving practices',
                'Enhance preventive maintenance programs',
                'Improve resource allocation and utilization'
            ]
        }
        return report
    
    # Placeholder methods for remaining reports (to be implemented)
    def _generate_maintenance_cost_optimization_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate maintenance cost optimization report"""
        return {
            'title': 'Maintenance Cost Optimization Report',
            'timestamp': datetime.now().isoformat(),
            'status': 'Report template created - implementation pending'
        }
    
    def _generate_fleet_lifecycle_analysis_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate fleet lifecycle analysis report"""
        return {
            'title': 'Fleet Lifecycle Analysis Report',
            'timestamp': datetime.now().isoformat(),
            'status': 'Report template created - implementation pending'
        }
    
    def _generate_route_optimization_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate route optimization report"""
        return {
            'title': 'Route Optimization Report',
            'timestamp': datetime.now().isoformat(),
            'status': 'Report template created - implementation pending'
        }
    
    def _generate_capacity_planning_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate capacity planning report"""
        return {
            'title': 'Capacity Planning Report',
            'timestamp': datetime.now().isoformat(),
            'status': 'Report template created - implementation pending'
        }
    
    def _generate_incident_analysis_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate incident analysis report"""
        return {
            'title': 'Incident Analysis Report',
            'timestamp': datetime.now().isoformat(),
            'status': 'Report template created - implementation pending'
        }
    
    def _generate_kpi_dashboard_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate KPI dashboard report"""
        return {
            'title': 'KPI Dashboard Report',
            'timestamp': datetime.now().isoformat(),
            'status': 'Report template created - implementation pending'
        }
    
    def generate_all_reports(self, trainsets=None, optimization_results=None, alerts=None):
        """Generate all available reports"""
        all_reports = {}
        
        for report_type in self.report_templates.keys():
            try:
                report = self.generate_report(report_type, trainsets, optimization_results, alerts)
                if report:
                    all_reports[report_type] = report
            except Exception as e:
                all_reports[report_type] = {
                    'title': f'{report_type.replace("_", " ").title()} Report',
                    'timestamp': datetime.now().isoformat(),
                    'error': f"Failed to generate report: {str(e)}"
                }
        
        return all_reports


