from datetime import datetime, timedelta
import numpy as np


class AITimetableOptimizer:
    """
    AI-powered timetable optimization system
    Handles dynamic schedule optimization based on train health and demand
    """
    
    def __init__(self):
        self.time_slots = self._generate_time_slots()
        self.is_trained = False
        
    def _generate_time_slots(self):
        """Generate 30-minute time slots from 05:00 to 23:30"""
        slots = []
        start_time = datetime.strptime("05:00", "%H:%M")
        end_time = datetime.strptime("23:30", "%H:%M")
        
        while start_time <= end_time:
            slot_end = start_time + timedelta(minutes=30)
            slots.append(f"{start_time.strftime('%H:%M')}-{slot_end.strftime('%H:%M')}")
            start_time = slot_end
            
        return slots
    
    def calculate_train_health_score(self, train):
        """Calculate comprehensive train health score"""
        score = 0.0
        
        # Fitness certificates (40% weight)
        fitness_score = 0
        if train.get('fitness_rolling_stock', False):
            fitness_score += 0.4
        if train.get('fitness_signalling', False):
            fitness_score += 0.3
        if train.get('fitness_telecom', False):
            fitness_score += 0.3
        
        score += fitness_score * 0.4
        
        # Maintenance status (25% weight)
        job_cards = train.get('job_cards_open', 0)
        maintenance_score = max(0, 1 - (job_cards * 0.2))
        score += maintenance_score * 0.25
        
        # Component wear (20% weight)
        brake_wear = train.get('mileage_brake_wear', 50) / 100
        bogie_wear = train.get('mileage_bogie_wear', 50) / 100
        hvac_wear = train.get('mileage_hvac_wear', 50) / 100
        avg_wear = (brake_wear + bogie_wear + hvac_wear) / 3
        wear_score = 1 - avg_wear
        score += wear_score * 0.2
        
        # Operational reliability (15% weight)
        reliability = train.get('operational_reliability_score', 80) / 100
        score += reliability * 0.15
        
        return min(100, max(0, score * 100))
    
    def predict_demand_for_timeslot(self, time_slot, station_id):
        """Predict passenger demand for a specific time slot and station"""
        hour = int(time_slot.split(':')[0])
        if 7 <= hour <= 9 or 17 <= hour <= 19:  # Peak hours
            return np.random.randint(1500, 2500)
        elif 10 <= hour <= 16:  # Off-peak
            return np.random.randint(500, 1000)
        else:  # Early morning/late night
            return np.random.randint(200, 600)
    
    def _get_train_capacity(self, train):
        """Get effective train capacity based on health"""
        base_capacity = 300
        health_score = self.calculate_train_health_score(train) / 100
        
        # Reduce capacity if train has issues
        if train.get('operational_status') == 'Maintenance':
            health_score *= 0.5
        elif train.get('operational_status') == 'IBL':
            health_score *= 0.3
        
        return int(base_capacity * health_score)
    
    def optimize_timetable(self, trainsets_df, constraints=None):
        """Main optimization function that creates an AI-powered timetable"""
        if constraints is None:
            constraints = {
                'max_trains_per_slot': 15,
                'min_trains_per_slot': 5,
                'peak_hour_multiplier': 1.5,
                'maintenance_buffer': 0.1
            }
        
        # Convert DataFrame to list of dictionaries
        trainsets = trainsets_df.to_dict('records')
        
        # Filter available trains
        available_trains = [
            train for train in trainsets 
            if train.get('operational_status') in ['Available', 'Standby']
        ]
        
        # Sort trains by health score (highest first)
        available_trains.sort(
            key=lambda x: self.calculate_train_health_score(x), 
            reverse=True
        )
        
        timetable = {}
        
        for time_slot in self.time_slots:
            # Determine if this is a peak hour
            hour = int(time_slot.split(':')[0])
            is_peak = 7 <= hour <= 9 or 17 <= hour <= 19
            
            # Calculate required trains based on demand
            total_demand = sum(
                self.predict_demand_for_timeslot(time_slot, f"STN-{i:03d}")
                for i in range(1, 6)  # 5 stations
            )
            
            # Adjust for peak hours
            if is_peak:
                total_demand *= constraints['peak_hour_multiplier']
            
            # Calculate required trains (assuming 300 passengers per train)
            required_trains = max(
                constraints['min_trains_per_slot'],
                min(constraints['max_trains_per_slot'], int(total_demand / 300))
            )
            
            # Select best trains for this slot
            selected_trains = self._select_trains_for_slot(
                available_trains, required_trains, time_slot
            )
            
            # Assign routes
            route_assignments = self._assign_routes(selected_trains)
            
            timetable[time_slot] = {
                'trains': [{'trainset_id': t['trainset_id'], 'health_score': self.calculate_train_health_score(t)} for t in selected_trains],
                'route_assignments': route_assignments,
                'total_capacity': sum(self._get_train_capacity(train) for train in selected_trains),
                'avg_health_score': sum(self.calculate_train_health_score(train) for train in selected_trains) / len(selected_trains) if selected_trains else 0,
                'is_peak_hour': is_peak,
                'predicted_demand': total_demand
            }
        
        return timetable
    
    def _select_trains_for_slot(self, trains, required, time_slot):
        """Select optimal trains for a time slot"""
        selected = []
        available = trains.copy()
        
        # Sort by health score and other factors
        available.sort(key=lambda x: (
            self.calculate_train_health_score(x),
            -x.get('job_cards_open', 0),
            x.get('operational_reliability_score', 0)
        ), reverse=True)
        
        for i in range(min(required, len(available))):
            if available:
                train = available.pop(0)
                selected.append(train)
        
        return selected
    
    def _assign_routes(self, trains):
        """Assign trains to routes based on depot location"""
        routes = {
            'Aluva-Kakkanad': [],
            'Thrippunithura-Vytilla': []
        }
        
        for train in trains:
            depot = train.get('depot', '')
            
            if 'Aluva' in depot or 'Muttom' in depot:
                routes['Aluva-Kakkanad'].append(train['trainset_id'])
            elif 'Petta' in depot:
                if len(routes['Thrippunithura-Vytilla']) < len(routes['Aluva-Kakkanad']):
                    routes['Thrippunithura-Vytilla'].append(train['trainset_id'])
                else:
                    routes['Aluva-Kakkanad'].append(train['trainset_id'])
            else:
                routes['Aluva-Kakkanad'].append(train['trainset_id'])
        
        return routes
    
    def generate_optimization_report(self, timetable):
        """Generate comprehensive optimization report"""
        total_trains = sum(len(slot['trains']) for slot in timetable.values())
        total_capacity = sum(slot['total_capacity'] for slot in timetable.values())
        avg_health = sum(slot['avg_health_score'] for slot in timetable.values()) / len(timetable)
        
        peak_slots = [slot for slot in timetable.values() if slot['is_peak_hour']]
        off_peak_slots = [slot for slot in timetable.values() if not slot['is_peak_hour']]
        
        report = {
            'summary': {
                'total_time_slots': len(timetable),
                'total_trains_deployed': total_trains,
                'total_capacity': total_capacity,
                'average_health_score': round(avg_health, 2),
                'peak_hour_slots': len(peak_slots),
                'off_peak_slots': len(off_peak_slots)
            },
            'efficiency_metrics': {
                'capacity_utilization': round(total_capacity / (len(timetable) * 300 * 10), 2),
                'health_distribution': self._analyze_health_distribution(timetable),
                'route_balance': self._analyze_route_balance(timetable)
            },
            'recommendations': self._generate_recommendations(timetable)
        }
        
        return report
    
    def _analyze_health_distribution(self, timetable):
        """Analyze distribution of train health scores"""
        health_scores = [slot['avg_health_score'] for slot in timetable.values()]
        
        return {
            'min_health': round(min(health_scores), 2),
            'max_health': round(max(health_scores), 2),
            'avg_health': round(sum(health_scores) / len(health_scores), 2),
            'health_variance': round(np.var(health_scores), 2)
        }
    
    def _analyze_route_balance(self, timetable):
        """Analyze route assignment balance"""
        aluva_trains = sum(len(slot['route_assignments']['Aluva-Kakkanad']) for slot in timetable.values())
        thrippunithura_trains = sum(len(slot['route_assignments']['Thrippunithura-Vytilla']) for slot in timetable.values())
        
        total = aluva_trains + thrippunithura_trains
        
        return {
            'aluva_kakkanad_percentage': round((aluva_trains / total) * 100, 2) if total > 0 else 0,
            'thrippunithura_vytilla_percentage': round((thrippunithura_trains / total) * 100, 2) if total > 0 else 0,
            'balance_ratio': round(aluva_trains / thrippunithura_trains, 2) if thrippunithura_trains > 0 else float('inf')
        }
    
    def _generate_recommendations(self, timetable):
        """Generate optimization recommendations"""
        recommendations = []
        
        # Analyze health scores
        health_scores = [slot['avg_health_score'] for slot in timetable.values()]
        low_health_slots = [slot for slot in timetable.values() if slot['avg_health_score'] < 70]
        
        if low_health_slots:
            recommendations.append(
                f"Consider maintenance for {len(low_health_slots)} time slots with health scores below 70"
            )
        
        # Analyze capacity utilization
        total_capacity = sum(slot['total_capacity'] for slot in timetable.values())
        total_demand = sum(slot['predicted_demand'] for slot in timetable.values())
        
        if total_capacity < total_demand * 0.8:
            recommendations.append("Increase train capacity to meet predicted demand")
        elif total_capacity > total_demand * 1.2:
            recommendations.append("Consider reducing train deployment to improve efficiency")
        
        # Analyze route balance
        route_balance = self._analyze_route_balance(timetable)
        if route_balance['balance_ratio'] > 2 or route_balance['balance_ratio'] < 0.5:
            recommendations.append("Rebalance route assignments for better distribution")
        
        return recommendations
    
    def generate_timetable(self, trainsets_df):
        """Generate optimized timetable for trainsets"""
        return self.optimize_timetable(trainsets_df)


