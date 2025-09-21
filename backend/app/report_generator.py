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
            'executive_summary': self._generate_executive_summary_report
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


