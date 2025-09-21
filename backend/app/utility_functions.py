import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta


class UtilityFunctions:
    """Enhanced utility functions for train induction optimization"""
    
    def __init__(self):
        self.scoring_weights = {
            'fitness': 0.25,
            'maintenance': 0.20,
            'mileage': 0.15,
            'cleaning': 0.10,
            'reliability': 0.15,
            'branding': 0.10,
            'operational': 0.05
        }
    
    def calculate_ai_score(self, trainset):
        """Calculate an AI score for a trainset based on multiple factors.
        Returns: (score: int, reasons: list of str)"""
        score = 100
        reasons = []
        
        # Fitness validation
        fitness_data = trainset.get('fitness', {})
        if not fitness_data.get('overall_valid', False):
            score -= 30
            reasons.append("Invalid fitness certificate")
        elif fitness_data.get('days_until_expiry', 999) <= 2:
            score -= 15
            reasons.append("Fitness certificate expiring soon")
        
        # Job cards (open maintenance issues reduce score)
        job_cards = trainset.get('job_cards', {})
        open_jobs = job_cards.get('open', 0)
        if open_jobs > 0:
            penalty = min(20, open_jobs * 5)
            score -= penalty
            reasons.append(f"{open_jobs} open job cards")
        
        # Critical priority jobs
        if job_cards.get('priority') == 'Critical':
            score -= 25
            reasons.append("Critical priority maintenance required")
        
        # Mileage & wear
        mileage_data = trainset.get('mileage', {})
        component_wear = mileage_data.get('component_wear', {})
        if component_wear:
            wear_avg = sum(component_wear.values()) / len(component_wear)
            if wear_avg > 70:
                score -= 20
                reasons.append("High component wear")
            elif wear_avg > 50:
                score -= 10
                reasons.append("Moderate component wear")
        
        # Maintenance cycle
        since_maintenance = mileage_data.get('since_maintenance', 0)
        if since_maintenance > 8000:
            score -= 15
            reasons.append("Overdue for preventive maintenance")
        
        # Cleaning status
        cleaning_data = trainset.get('cleaning', {})
        interior_status = cleaning_data.get('interior_status', 'Clean')
        exterior_status = cleaning_data.get('exterior_status', 'Clean')
        
        if interior_status != "Clean" or exterior_status != "Clean":
            score -= 10
            reasons.append("Requires cleaning")
        
        # Operational reliability
        operational_data = trainset.get('operational', {})
        reliability = operational_data.get('reliability_score', 70)
        if reliability > 70:
            bonus = min(10, (reliability - 70) // 2)
            score += bonus
            reasons.append(f"High reliability score {reliability}")
        elif reliability < 60:
            score -= 15
            reasons.append(f"Low reliability score {reliability}")
        else:
            reasons.append(f"Reliability score {reliability}")
        
        # Branding exposure deficit
        branding_data = trainset.get('branding', {})
        exposure_deficit = branding_data.get('exposure_deficit', 0)
        if exposure_deficit > 20:
            score -= 15
            reasons.append("High branding exposure deficit")
        elif exposure_deficit > 10:
            score -= 10
            reasons.append("Branding exposure deficit")
        
        # Operational status
        operational_status = operational_data.get('status', 'Available')
        if operational_status == 'Maintenance':
            score -= 30
            reasons.append("Currently in maintenance")
        elif operational_status == 'Out of Service':
            score -= 50
            reasons.append("Out of service")
        
        # Clamp between 0–100
        score = max(0, min(100, score))
        
        return score, reasons
    
    def calculate_weighted_score(self, trainset):
        """Calculate weighted AI score based on component importance"""
        base_score, reasons = self.calculate_ai_score(trainset)
        
        # Apply weights to different components
        weighted_score = 0
        
        # Fitness weight (25%)
        fitness_data = trainset.get('fitness', {})
        fitness_score = 100 if fitness_data.get('overall_valid', False) else 0
        weighted_score += fitness_score * self.scoring_weights['fitness']
        
        # Maintenance weight (20%)
        job_cards = trainset.get('job_cards', {})
        maintenance_score = max(0, 100 - (job_cards.get('open', 0) * 20))
        weighted_score += maintenance_score * self.scoring_weights['maintenance']
        
        # Mileage weight (15%)
        mileage_data = trainset.get('mileage', {})
        component_wear = mileage_data.get('component_wear', {})
        if component_wear:
            wear_avg = sum(component_wear.values()) / len(component_wear)
            mileage_score = max(0, 100 - wear_avg)
        else:
            mileage_score = 100
        weighted_score += mileage_score * self.scoring_weights['mileage']
        
        # Cleaning weight (10%)
        cleaning_data = trainset.get('cleaning', {})
        interior_clean = 1 if cleaning_data.get('interior_status') == 'Clean' else 0
        exterior_clean = 1 if cleaning_data.get('exterior_status') == 'Clean' else 0
        cleaning_score = (interior_clean + exterior_clean) * 50
        weighted_score += cleaning_score * self.scoring_weights['cleaning']
        
        # Reliability weight (15%)
        operational_data = trainset.get('operational', {})
        reliability_score = operational_data.get('reliability_score', 70)
        weighted_score += reliability_score * self.scoring_weights['reliability']
        
        # Branding weight (10%)
        branding_data = trainset.get('branding', {})
        exposure_deficit = branding_data.get('exposure_deficit', 0)
        branding_score = max(0, 100 - (exposure_deficit * 2))
        weighted_score += branding_score * self.scoring_weights['branding']
        
        # Operational weight (5%)
        operational_status = operational_data.get('status', 'Available')
        if operational_status == 'Available':
            operational_score = 100
        elif operational_status == 'Maintenance':
            operational_score = 50
        else:
            operational_score = 0
        weighted_score += operational_score * self.scoring_weights['operational']
        
        return round(weighted_score, 2), reasons
    
    def calculate_priority_score(self, trainset):
        """Calculate priority score for maintenance scheduling"""
        priority_factors = {
            'fitness_expiry': 0,
            'maintenance_criticality': 0,
            'component_wear': 0,
            'operational_impact': 0,
            'branding_penalty': 0
        }
        
        # Fitness expiry priority
        fitness_data = trainset.get('fitness', {})
        days_until_expiry = fitness_data.get('days_until_expiry', 999)
        if days_until_expiry <= 1:
            priority_factors['fitness_expiry'] = 100
        elif days_until_expiry <= 3:
            priority_factors['fitness_expiry'] = 80
        elif days_until_expiry <= 7:
            priority_factors['fitness_expiry'] = 60
        
        # Maintenance criticality
        job_cards = trainset.get('job_cards', {})
        if job_cards.get('priority') == 'Critical':
            priority_factors['maintenance_criticality'] = 100
        elif job_cards.get('priority') == 'High':
            priority_factors['maintenance_criticality'] = 80
        elif job_cards.get('open', 0) > 3:
            priority_factors['maintenance_criticality'] = 60
        
        # Component wear priority
        mileage_data = trainset.get('mileage', {})
        component_wear = mileage_data.get('component_wear', {})
        if component_wear:
            wear_avg = sum(component_wear.values()) / len(component_wear)
            priority_factors['component_wear'] = min(100, wear_avg)
        
        # Operational impact
        operational_data = trainset.get('operational', {})
        if operational_data.get('status') == 'Out of Service':
            priority_factors['operational_impact'] = 100
        elif operational_data.get('reliability_score', 70) < 60:
            priority_factors['operational_impact'] = 80
        
        # Branding penalty priority
        branding_data = trainset.get('branding', {})
        exposure_deficit = branding_data.get('exposure_deficit', 0)
        if exposure_deficit > 20:
            priority_factors['branding_penalty'] = 60
        elif exposure_deficit > 10:
            priority_factors['branding_penalty'] = 40
        
        # Calculate weighted priority score
        priority_score = (
            priority_factors['fitness_expiry'] * 0.3 +
            priority_factors['maintenance_criticality'] * 0.25 +
            priority_factors['component_wear'] * 0.2 +
            priority_factors['operational_impact'] * 0.15 +
            priority_factors['branding_penalty'] * 0.1
        )
        
        return round(priority_score, 2), priority_factors
    
    def calculate_efficiency_score(self, trainset):
        """Calculate operational efficiency score"""
        efficiency_factors = {
            'punctuality': 0,
            'energy_efficiency': 0,
            'passenger_satisfaction': 0,
            'maintenance_efficiency': 0,
            'resource_utilization': 0
        }
        
        # Punctuality (based on reliability score)
        operational_data = trainset.get('operational', {})
        reliability = operational_data.get('reliability_score', 70)
        efficiency_factors['punctuality'] = reliability
        
        # Energy efficiency (simulated based on mileage)
        mileage_data = trainset.get('mileage', {})
        total_km = mileage_data.get('total_km', 50000)
        since_maintenance = mileage_data.get('since_maintenance', 0)
        
        # Well-maintained trains are more energy efficient
        if since_maintenance < 2000:
            efficiency_factors['energy_efficiency'] = 90
        elif since_maintenance < 5000:
            efficiency_factors['energy_efficiency'] = 80
        else:
            efficiency_factors['energy_efficiency'] = 70
        
        # Passenger satisfaction (based on cleanliness and reliability)
        cleaning_data = trainset.get('cleaning', {})
        interior_clean = 1 if cleaning_data.get('interior_status') == 'Clean' else 0
        exterior_clean = 1 if cleaning_data.get('exterior_status') == 'Clean' else 0
        cleanliness_score = (interior_clean + exterior_clean) * 50
        
        efficiency_factors['passenger_satisfaction'] = (cleanliness_score + reliability) / 2
        
        # Maintenance efficiency (based on job card management)
        job_cards = trainset.get('job_cards', {})
        open_jobs = job_cards.get('open', 0)
        if open_jobs == 0:
            efficiency_factors['maintenance_efficiency'] = 100
        elif open_jobs <= 2:
            efficiency_factors['maintenance_efficiency'] = 80
        else:
            efficiency_factors['maintenance_efficiency'] = 60
        
        # Resource utilization (based on availability and usage)
        operational_status = operational_data.get('status', 'Available')
        if operational_status == 'Available':
            efficiency_factors['resource_utilization'] = 100
        elif operational_status == 'Maintenance':
            efficiency_factors['resource_utilization'] = 50
        else:
            efficiency_factors['resource_utilization'] = 0
        
        # Calculate weighted efficiency score
        efficiency_score = (
            efficiency_factors['punctuality'] * 0.25 +
            efficiency_factors['energy_efficiency'] * 0.20 +
            efficiency_factors['passenger_satisfaction'] * 0.25 +
            efficiency_factors['maintenance_efficiency'] * 0.15 +
            efficiency_factors['resource_utilization'] * 0.15
        )
        
        return round(efficiency_score, 2), efficiency_factors
    
    def calculate_cost_score(self, trainset):
        """Calculate cost efficiency score"""
        cost_factors = {
            'maintenance_cost': 0,
            'energy_cost': 0,
            'operational_cost': 0,
            'branding_revenue': 0,
            'efficiency_bonus': 0
        }
        
        # Maintenance cost (lower is better)
        job_cards = trainset.get('job_cards', {})
        open_jobs = job_cards.get('open', 0)
        cost_factors['maintenance_cost'] = max(0, 100 - (open_jobs * 15))
        
        # Energy cost (based on maintenance cycle)
        mileage_data = trainset.get('mileage', {})
        since_maintenance = mileage_data.get('since_maintenance', 0)
        if since_maintenance < 2000:
            cost_factors['energy_cost'] = 90
        elif since_maintenance < 5000:
            cost_factors['energy_cost'] = 80
        else:
            cost_factors['energy_cost'] = 60
        
        # Operational cost (based on reliability)
        operational_data = trainset.get('operational', {})
        reliability = operational_data.get('reliability_score', 70)
        cost_factors['operational_cost'] = reliability
        
        # Branding revenue (higher exposure deficit = lower revenue)
        branding_data = trainset.get('branding', {})
        exposure_deficit = branding_data.get('exposure_deficit', 0)
        cost_factors['branding_revenue'] = max(0, 100 - (exposure_deficit * 3))
        
        # Efficiency bonus (based on overall performance)
        efficiency_score, _ = self.calculate_efficiency_score(trainset)
        cost_factors['efficiency_bonus'] = efficiency_score * 0.5
        
        # Calculate weighted cost score
        cost_score = (
            cost_factors['maintenance_cost'] * 0.25 +
            cost_factors['energy_cost'] * 0.20 +
            cost_factors['operational_cost'] * 0.20 +
            cost_factors['branding_revenue'] * 0.20 +
            cost_factors['efficiency_bonus'] * 0.15
        )
        
        return round(cost_score, 2), cost_factors
    
    def calculate_comprehensive_score(self, trainset):
        """Calculate comprehensive score combining all factors"""
        ai_score, ai_reasons = self.calculate_ai_score(trainset)
        weighted_score, weighted_reasons = self.calculate_weighted_score(trainset)
        priority_score, priority_factors = self.calculate_priority_score(trainset)
        efficiency_score, efficiency_factors = self.calculate_efficiency_score(trainset)
        cost_score, cost_factors = self.calculate_cost_score(trainset)
        
        # Calculate final comprehensive score
        comprehensive_score = (
            ai_score * 0.3 +
            weighted_score * 0.25 +
            (100 - priority_score) * 0.2 +  # Invert priority (lower priority = higher score)
            efficiency_score * 0.15 +
            cost_score * 0.1
        )
        
        return {
            'comprehensive_score': round(comprehensive_score, 2),
            'ai_score': ai_score,
            'weighted_score': weighted_score,
            'priority_score': priority_score,
            'efficiency_score': efficiency_score,
            'cost_score': cost_score,
            'ai_reasons': ai_reasons,
            'priority_factors': priority_factors,
            'efficiency_factors': efficiency_factors,
            'cost_factors': cost_factors,
            'recommendation': self._get_recommendation(comprehensive_score, ai_reasons)
        }
    
    def _get_recommendation(self, score, reasons):
        """Get recommendation based on comprehensive score"""
        if score >= 90:
            return "Service Ready - Excellent condition"
        elif score >= 80:
            return "Service Ready - Good condition"
        elif score >= 70:
            return "Standby - Minor issues"
        elif score >= 60:
            return "Standby - Requires attention"
        elif score >= 50:
            return "IBL - Maintenance needed"
        else:
            return "IBL - Critical issues"
    
    def calculate_fleet_scores(self, trainsets):
        """Calculate scores for entire fleet"""
        fleet_scores = {
            'total_trainsets': len(trainsets),
            'scores': [],
            'summary': {
                'average_comprehensive_score': 0,
                'average_ai_score': 0,
                'average_efficiency_score': 0,
                'service_ready': 0,
                'standby': 0,
                'ibl': 0
            }
        }
        
        total_comprehensive = 0
        total_ai = 0
        total_efficiency = 0
        service_ready_count = 0
        standby_count = 0
        ibl_count = 0
        
        for trainset in trainsets:
            comprehensive_data = self.calculate_comprehensive_score(trainset)
            fleet_scores['scores'].append({
                'trainset_id': trainset.get('id', 'Unknown'),
                'comprehensive_score': comprehensive_data['comprehensive_score'],
                'ai_score': comprehensive_data['ai_score'],
                'efficiency_score': comprehensive_data['efficiency_score'],
                'recommendation': comprehensive_data['recommendation']
            })
            
            total_comprehensive += comprehensive_data['comprehensive_score']
            total_ai += comprehensive_data['ai_score']
            total_efficiency += comprehensive_data['efficiency_score']
            
            # Count by recommendation
            recommendation = comprehensive_data['recommendation']
            if 'Service Ready' in recommendation:
                service_ready_count += 1
            elif 'Standby' in recommendation:
                standby_count += 1
            else:
                ibl_count += 1
        
        # Calculate averages
        fleet_scores['summary']['average_comprehensive_score'] = round(total_comprehensive / len(trainsets), 2)
        fleet_scores['summary']['average_ai_score'] = round(total_ai / len(trainsets), 2)
        fleet_scores['summary']['average_efficiency_score'] = round(total_efficiency / len(trainsets), 2)
        fleet_scores['summary']['service_ready'] = service_ready_count
        fleet_scores['summary']['standby'] = standby_count
        fleet_scores['summary']['ibl'] = ibl_count
        
        return fleet_scores
    
    def get_top_performers(self, trainsets, limit=5):
        """Get top performing trainsets"""
        scored_trainsets = []
        
        for trainset in trainsets:
            comprehensive_data = self.calculate_comprehensive_score(trainset)
            scored_trainsets.append({
                'trainset_id': trainset.get('id', 'Unknown'),
                'comprehensive_score': comprehensive_data['comprehensive_score'],
                'ai_score': comprehensive_data['ai_score'],
                'efficiency_score': comprehensive_data['efficiency_score'],
                'recommendation': comprehensive_data['recommendation']
            })
        
        # Sort by comprehensive score
        scored_trainsets.sort(key=lambda x: x['comprehensive_score'], reverse=True)
        
        return scored_trainsets[:limit]
    
    def get_underperformers(self, trainsets, limit=5):
        """Get underperforming trainsets"""
        scored_trainsets = []
        
        for trainset in trainsets:
            comprehensive_data = self.calculate_comprehensive_score(trainset)
            scored_trainsets.append({
                'trainset_id': trainset.get('id', 'Unknown'),
                'comprehensive_score': comprehensive_data['comprehensive_score'],
                'ai_score': comprehensive_data['ai_score'],
                'efficiency_score': comprehensive_data['efficiency_score'],
                'recommendation': comprehensive_data['recommendation']
            })
        
        # Sort by comprehensive score (ascending)
        scored_trainsets.sort(key=lambda x: x['comprehensive_score'])
        
        return scored_trainsets[:limit]
    
    def get_scoring_insights(self, trainsets):
        """Get insights about scoring patterns"""
        insights = {
            'common_issues': {},
            'performance_distribution': {},
            'recommendations': []
        }
        
        # Analyze common issues
        issue_counts = {}
        for trainset in trainsets:
            _, reasons = self.calculate_ai_score(trainset)
            for reason in reasons:
                issue_counts[reason] = issue_counts.get(reason, 0) + 1
        
        insights['common_issues'] = dict(sorted(issue_counts.items(), key=lambda x: x[1], reverse=True))
        
        # Performance distribution
        score_ranges = {'90-100': 0, '80-89': 0, '70-79': 0, '60-69': 0, '0-59': 0}
        for trainset in trainsets:
            comprehensive_data = self.calculate_comprehensive_score(trainset)
            score = comprehensive_data['comprehensive_score']
            
            if score >= 90:
                score_ranges['90-100'] += 1
            elif score >= 80:
                score_ranges['80-89'] += 1
            elif score >= 70:
                score_ranges['70-79'] += 1
            elif score >= 60:
                score_ranges['60-69'] += 1
            else:
                score_ranges['0-59'] += 1
        
        insights['performance_distribution'] = score_ranges
        
        # Generate recommendations
        if issue_counts.get('Invalid fitness certificate', 0) > len(trainsets) * 0.1:
            insights['recommendations'].append('High number of invalid fitness certificates - review certification process')
        
        if issue_counts.get('Critical priority maintenance required', 0) > 0:
            insights['recommendations'].append('Critical maintenance issues detected - immediate attention required')
        
        if score_ranges['0-59'] > len(trainsets) * 0.2:
            insights['recommendations'].append('High number of low-performing trainsets - review maintenance strategy')
        
        return insights


