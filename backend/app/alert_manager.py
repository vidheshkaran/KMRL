from datetime import datetime


class AlertManager:
    """
    Alert Management System for operational safety and monitoring
    Handles various types of alerts including fitness, maintenance, branding, and service alerts
    """
    
    def __init__(self):
        self.alerts = []
        self.alert_rules = {
            'fitness_expiry': {'threshold': 2, 'priority': 'High'},
            'high_risk_maintenance': {'threshold': 75, 'priority': 'Critical'},
            'branding_deficit': {'threshold': 15, 'priority': 'Medium'},
            'service_readiness': {'threshold': 12, 'priority': 'High'},
            'conflict_detection': {'priority': 'High'},
            'health_score_low': {'threshold': 50, 'priority': 'High'},
            'energy_efficiency': {'threshold': 85, 'priority': 'Medium'}
        }
        
    def check_alerts(self, trainsets_df, optimization_results=None, performance_metrics=None, timetable_optimizer=None):
        """Check all alert conditions"""
        self.alerts = []
        
        # Check various alert conditions
        self._check_fitness_alerts(trainsets_df)
        self._check_maintenance_alerts(trainsets_df)
        self._check_branding_alerts(trainsets_df)
        self._check_service_alerts(trainsets_df, optimization_results)
        self._check_conflict_alerts(optimization_results)
        self._check_health_score_alerts(trainsets_df, timetable_optimizer)
        self._check_energy_efficiency_alerts(performance_metrics)
        
        return self.alerts
    
    def _check_fitness_alerts(self, trainsets_df):
        """Check fitness certificate alerts"""
        for _, trainset in trainsets_df.iterrows():
            if trainset['fitness_days_until_expiry'] <= self.alert_rules['fitness_expiry']['threshold']:
                self.alerts.append({
                    'id': f"FIT-{trainset['trainset_id']}-{datetime.now().strftime('%Y%m%d%H%M')}",
                    'type': 'fitness_expiry',
                    'priority': self.alert_rules['fitness_expiry']['priority'],
                    'message': f"{trainset['trainset_id']}: Fitness certificate expires in {trainset['fitness_days_until_expiry']} days",
                    'trainset_id': trainset['trainset_id'],
                    'timestamp': datetime.now().isoformat(),
                    'action_required': 'Renew fitness certificate immediately'
                })
    
    def _check_maintenance_alerts(self, trainsets_df):
        """Check maintenance risk alerts"""
        for _, trainset in trainsets_df.iterrows():
            brake_wear = trainset['mileage_brake_wear']
            bogie_wear = trainset['mileage_bogie_wear']
            hvac_wear = trainset['mileage_hvac_wear']
            wear_avg = (brake_wear + bogie_wear + hvac_wear) / 3
            
            if wear_avg >= self.alert_rules['high_risk_maintenance']['threshold']:
                self.alerts.append({
                    'id': f"MAINT-{trainset['trainset_id']}-{datetime.now().strftime('%Y%m%d%H%M')}",
                    'type': 'high_risk_maintenance',
                    'priority': self.alert_rules['high_risk_maintenance']['priority'],
                    'message': f"{trainset['trainset_id']}: High component wear detected ({wear_avg:.1f}%) - Brake: {brake_wear}%, Bogie: {bogie_wear}%, HVAC: {hvac_wear}%",
                    'trainset_id': trainset['trainset_id'],
                    'timestamp': datetime.now().isoformat(),
                    'action_required': 'Schedule immediate maintenance inspection'
                })
    
    def _check_branding_alerts(self, trainsets_df):
        """Check branding commitment alerts"""
        for _, trainset in trainsets_df.iterrows():
            if trainset['branding_exposure_deficit'] >= self.alert_rules['branding_deficit']['threshold']:
                self.alerts.append({
                    'id': f"BRAND-{trainset['trainset_id']}-{datetime.now().strftime('%Y%m%d%H%M')}",
                    'type': 'branding_deficit',
                    'priority': self.alert_rules['branding_deficit']['priority'],
                    'message': f"{trainset['trainset_id']}: High branding exposure deficit ({trainset['branding_exposure_deficit']} hours) - Advertiser: {trainset.get('branding_advertiser', 'Unknown')}",
                    'trainset_id': trainset['trainset_id'],
                    'timestamp': datetime.now().isoformat(),
                    'action_required': 'Increase advertisement exposure to meet contract requirements'
                })
    
    def _check_service_alerts(self, trainsets_df, optimization_results):
        """Check service readiness alerts"""
        available_trains = len(trainsets_df[trainsets_df['operational_status'] == 'Available'])
        
        if available_trains < self.alert_rules['service_readiness']['threshold']:
            self.alerts.append({
                'id': f"SERVICE-{datetime.now().strftime('%Y%m%d%H%M')}",
                'type': 'service_readiness',
                'priority': self.alert_rules['service_readiness']['priority'],
                'message': f"Low service readiness: Only {available_trains} trains available for service (minimum required: {self.alert_rules['service_readiness']['threshold']})",
                'trainset_id': None,
                'timestamp': datetime.now().isoformat(),
                'action_required': 'Activate standby trains or review maintenance schedule'
            })
    
    def _check_conflict_alerts(self, optimization_results):
        """Check optimization conflict alerts"""
        if optimization_results and optimization_results.get('conflicts'):
            conflicts = optimization_results['conflicts']
            self.alerts.append({
                'id': f"CONFLICT-{datetime.now().strftime('%Y%m%d%H%M')}",
                'type': 'conflict_detection',
                'priority': self.alert_rules['conflict_detection']['priority'],
                'message': f"Optimization conflicts detected: {len(conflicts)} conflicts found",
                'trainset_id': None,
                'timestamp': datetime.now().isoformat(),
                'action_required': 'Review and resolve optimization conflicts',
                'conflicts': conflicts
            })
    
    def _check_health_score_alerts(self, trainsets_df, timetable_optimizer):
        """Check train health score alerts"""
        if timetable_optimizer:
            for _, trainset in trainsets_df.iterrows():
                # Calculate health score using timetable optimizer
                health_score = timetable_optimizer.calculate_train_health_score(trainset.to_dict())
                
                if health_score <= self.alert_rules['health_score_low']['threshold']:
                    self.alerts.append({
                        'id': f"HEALTH-{trainset['trainset_id']}-{datetime.now().strftime('%Y%m%d%H%M')}",
                        'type': 'health_score_low',
                        'priority': self.alert_rules['health_score_low']['priority'],
                        'message': f"{trainset['trainset_id']}: Low health score ({health_score:.1f}/100) - Status: {trainset['operational_status']}",
                        'trainset_id': trainset['trainset_id'],
                        'timestamp': datetime.now().isoformat(),
                        'action_required': 'Investigate and address health issues'
                    })
    
    def _check_energy_efficiency_alerts(self, performance_metrics):
        """Check energy efficiency alerts"""
        if performance_metrics and performance_metrics.get('energy_efficiency'):
            energy_efficiency = performance_metrics['energy_efficiency']
            
            if energy_efficiency < self.alert_rules['energy_efficiency']['threshold']:
                self.alerts.append({
                    'id': f"ENERGY-{datetime.now().strftime('%Y%m%d%H%M')}",
                    'type': 'energy_efficiency',
                    'priority': self.alert_rules['energy_efficiency']['priority'],
                    'message': f"Low energy efficiency detected: {energy_efficiency}% (threshold: {self.alert_rules['energy_efficiency']['threshold']}%)",
                    'trainset_id': None,
                    'timestamp': datetime.now().isoformat(),
                    'action_required': 'Review energy consumption patterns and optimize routes'
                })
    
    def get_priority_alerts(self, priority_level='Critical'):
        """Get alerts filtered by priority"""
        return [alert for alert in self.alerts if alert['priority'] == priority_level]
    
    def get_alert_summary(self):
        """Get summary of all alerts"""
        priority_counts = {}
        type_counts = {}
        
        for alert in self.alerts:
            priority = alert['priority']
            alert_type = alert['type']
            
            priority_counts[priority] = priority_counts.get(priority, 0) + 1
            type_counts[alert_type] = type_counts.get(alert_type, 0) + 1
        
        return {
            'total_alerts': len(self.alerts),
            'priority_distribution': priority_counts,
            'type_distribution': type_counts,
            'critical_count': len(self.get_priority_alerts('Critical')),
            'high_count': len(self.get_priority_alerts('High')),
            'medium_count': len(self.get_priority_alerts('Medium')),
            'low_count': len(self.get_priority_alerts('Low'))
        }
    
    def update_alert_rules(self, rule_name, new_rules):
        """Update alert rules"""
        if rule_name in self.alert_rules:
            self.alert_rules[rule_name].update(new_rules)
    
    def clear_alerts(self):
        """Clear all alerts"""
        self.alerts = []


