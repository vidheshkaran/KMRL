"""
ML-powered Branding & Revenue Management Module
Contains AdvertisementMLPredictor class and related functionality
"""

import os
import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_squared_error
from typing import Dict, List, Optional, Any
import joblib
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AdvertisementMLPredictor:
    def __init__(self):
        self.revenue_model = None
        self.engagement_model = None
        self.roi_model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.is_trained = False
        self.data = None
        self.feature_data = None
        self.feature_columns = []
        
    def load_data(self, csv_path: str = None) -> bool:
        """Load advertisement performance data from CSV"""
        try:
            if csv_path is None:
                # Default path relative to this file
                current_dir = os.path.dirname(os.path.abspath(__file__))
                csv_path = os.path.join(current_dir, 'datasets', 'advertisement_performance.csv')
            
            if not os.path.exists(csv_path):
                logger.error(f"CSV file not found at: {csv_path}")
                return False
                
            self.data = pd.read_csv(csv_path)
            logger.info(f"Successfully loaded {len(self.data)} records from CSV")
            return True
        except Exception as e:
            logger.error(f"Error loading CSV data: {e}")
            return False
    
    def preprocess_data(self) -> bool:
        """Preprocess data for ML models"""
        if self.data is None:
            logger.error("No data loaded. Call load_data() first.")
            return False
            
        try:
            # Create feature columns
            self.feature_data = self.data.copy()
            
            # Encode categorical variables
            categorical_columns = ['advertiser', 'category', 'subcategory', 'target_demographic', 'compartment_type']
            for col in categorical_columns:
                if col in self.feature_data.columns:
                    le = LabelEncoder()
                    self.feature_data[f'{col}_encoded'] = le.fit_transform(self.feature_data[col].astype(str))
                    self.label_encoders[col] = le
            
            # Create additional features
            self.feature_data['investment_per_day'] = self.feature_data['investment'] / self.feature_data['duration_days']
            self.feature_data['impressions_per_day'] = self.feature_data['impressions'] / self.feature_data['duration_days']
            self.feature_data['revenue_per_day'] = self.feature_data['revenue_generated'] / self.feature_data['duration_days']
            
            # Define feature columns for ML
            self.feature_columns = [
                'duration_days', 'investment', 'impressions', 'engagement_rate',
                'investment_per_day', 'impressions_per_day'
            ]
            
            # Add encoded categorical features
            for col in categorical_columns:
                if f'{col}_encoded' in self.feature_data.columns:
                    self.feature_columns.append(f'{col}_encoded')
            
            logger.info(f"Preprocessed data with {len(self.feature_columns)} features")
            return True
            
        except Exception as e:
            logger.error(f"Error preprocessing data: {e}")
            return False
    
    def train_models(self) -> bool:
        """Train ML models for different predictions"""
        if not self.preprocess_data():
            return False
        
        try:
            # Prepare features and targets
            X = self.feature_data[self.feature_columns]
            
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            # Train revenue prediction model
            y_revenue = self.feature_data['revenue_generated']
            X_train, X_test, y_train, y_test = train_test_split(X_scaled, y_revenue, test_size=0.2, random_state=42)
            
            self.revenue_model = GradientBoostingRegressor(n_estimators=100, random_state=42)
            self.revenue_model.fit(X_train, y_train)
            
            # Train engagement prediction model
            y_engagement = self.feature_data['engagement_rate']
            X_train_eng, X_test_eng, y_train_eng, y_test_eng = train_test_split(X_scaled, y_engagement, test_size=0.2, random_state=42)
            
            self.engagement_model = RandomForestRegressor(n_estimators=100, random_state=42)
            self.engagement_model.fit(X_train_eng, y_train_eng)
            
            # Train ROI prediction model
            y_roi = self.feature_data['roi']
            X_train_roi, X_test_roi, y_train_roi, y_test_roi = train_test_split(X_scaled, y_roi, test_size=0.2, random_state=42)
            
            self.roi_model = Ridge(alpha=1.0)
            self.roi_model.fit(X_train_roi, y_train_roi)
            
            self.is_trained = True
            logger.info("Successfully trained all ML models")
            return True
            
        except Exception as e:
            logger.error(f"Error training models: {e}")
            return False
    
    def predict_revenue(self, campaign_data: Dict[str, Any]) -> Optional[float]:
        """Predict revenue for a campaign"""
        if not self.is_trained:
            logger.error("Models not trained. Call train_models() first.")
            return None
        
        features = self._prepare_features(campaign_data)
        if features is None:
            return None
        
        try:
            features_scaled = self.scaler.transform([features])
            prediction = self.revenue_model.predict(features_scaled)[0]
            return max(0, prediction)  # Ensure non-negative revenue
        except Exception as e:
            logger.error(f"Error predicting revenue: {e}")
            return None
    
    def predict_engagement(self, campaign_data: Dict[str, Any]) -> Optional[float]:
        """Predict engagement rate for a campaign"""
        if not self.is_trained:
            logger.error("Models not trained. Call train_models() first.")
            return None
        
        features = self._prepare_features(campaign_data)
        if features is None:
            return None
        
        try:
            features_scaled = self.scaler.transform([features])
            prediction = self.engagement_model.predict(features_scaled)[0]
            return max(0, min(1, prediction))  # Ensure engagement rate is between 0 and 1
        except Exception as e:
            logger.error(f"Error predicting engagement: {e}")
            return None
    
    def predict_roi(self, campaign_data: Dict[str, Any]) -> Optional[float]:
        """Predict ROI for a campaign"""
        if not self.is_trained:
            logger.error("Models not trained. Call train_models() first.")
            return None
        
        features = self._prepare_features(campaign_data)
        if features is None:
            return None
        
        try:
            features_scaled = self.scaler.transform([features])
            prediction = self.roi_model.predict(features_scaled)[0]
            return prediction
        except Exception as e:
            logger.error(f"Error predicting ROI: {e}")
            return None
    
    def _prepare_features(self, campaign_data: Dict[str, Any]) -> Optional[List[float]]:
        """Prepare features for prediction"""
        try:
            features = []
            
            # Numerical features
            for col in ['duration_days', 'investment', 'impressions', 'engagement_rate']:
                if col in campaign_data:
                    features.append(float(campaign_data[col]))
                else:
                    logger.error(f"Missing required feature: {col}")
                    return None
            
            # Calculate derived features
            investment_per_day = campaign_data['investment'] / campaign_data['duration_days']
            impressions_per_day = campaign_data['impressions'] / campaign_data['duration_days']
            features.extend([investment_per_day, impressions_per_day])
            
            # Categorical features
            categorical_columns = ['advertiser', 'category', 'subcategory', 'target_demographic', 'compartment_type']
            for col in categorical_columns:
                if col in campaign_data and col in self.label_encoders:
                    try:
                        encoded_value = self.label_encoders[col].transform([campaign_data[col]])[0]
                        features.append(encoded_value)
                    except ValueError:
                        # If value not seen during training, use 0
                        logger.warning(f"Unknown category value '{campaign_data[col]}' for {col}, using 0")
                        features.append(0)
                else:
                    features.append(0)
            
            return features
            
        except Exception as e:
            logger.error(f"Error preparing features: {e}")
            return None
    
    def get_model_performance(self) -> Optional[Dict[str, Dict[str, float]]]:
        """Get model performance metrics"""
        if not self.is_trained:
            logger.error("Models not trained. Call train_models() first.")
            return None
        
        try:
            # Calculate performance for each model
            X = self.feature_data[self.feature_columns]
            X_scaled = self.scaler.transform(X)
            
            # Revenue model performance
            y_revenue = self.feature_data['revenue_generated']
            revenue_pred = self.revenue_model.predict(X_scaled)
            revenue_r2 = r2_score(y_revenue, revenue_pred)
            revenue_rmse = np.sqrt(mean_squared_error(y_revenue, revenue_pred))
            
            # Engagement model performance
            y_engagement = self.feature_data['engagement_rate']
            engagement_pred = self.engagement_model.predict(X_scaled)
            engagement_r2 = r2_score(y_engagement, engagement_pred)
            engagement_rmse = np.sqrt(mean_squared_error(y_engagement, engagement_pred))
            
            # ROI model performance
            y_roi = self.feature_data['roi']
            roi_pred = self.roi_model.predict(X_scaled)
            roi_r2 = r2_score(y_roi, roi_pred)
            roi_rmse = np.sqrt(mean_squared_error(y_roi, roi_pred))
            
            return {
                'revenue': {'r2': float(revenue_r2), 'rmse': float(revenue_rmse)},
                'engagement': {'r2': float(engagement_r2), 'rmse': float(engagement_rmse)},
                'roi': {'r2': float(roi_r2), 'rmse': float(roi_rmse)}
            }
            
        except Exception as e:
            logger.error(f"Error calculating model performance: {e}")
            return None
    
    def get_campaign_insights(self) -> Dict[str, Any]:
        """Get insights from the campaign data"""
        if self.data is None:
            return {}
        
        try:
            # Convert numpy types to Python native types for JSON serialization
            total_revenue = float(self.data['revenue_generated'].sum())
            total_investment = float(self.data['investment'].sum())
            avg_roi = float(self.data['roi'].mean())
            total_campaigns = int(len(self.data))
            
            # Top performer
            top_performer_idx = int(self.data['roi'].idxmax())
            top_performer = self.data.loc[top_performer_idx]
            
            # Category analysis - convert numpy types to native types
            category_revenue = {k: float(v) for k, v in self.data.groupby('category')['revenue_generated'].sum().to_dict().items()}
            category_roi = {k: float(v) for k, v in self.data.groupby('category')['roi'].mean().to_dict().items()}
            
            # Top campaigns by ROI - convert numpy types
            top_campaigns_data = self.data.nlargest(10, 'roi')[
                ['advertiser', 'category', 'revenue_generated', 'roi', 'engagement_rate']
            ]
            top_campaigns = []
            for _, row in top_campaigns_data.iterrows():
                top_campaigns.append({
                    'advertiser': str(row['advertiser']),
                    'category': str(row['category']),
                    'revenue_generated': float(row['revenue_generated']),
                    'roi': float(row['roi']),
                    'engagement_rate': float(row['engagement_rate'])
                })
            
            return {
                'total_revenue': total_revenue,
                'total_investment': total_investment,
                'avg_roi': avg_roi,
                'total_campaigns': total_campaigns,
                'top_performer': {
                    'advertiser': str(top_performer['advertiser']),
                    'roi': float(top_performer['roi'])
                },
                'category_revenue': category_revenue,
                'category_roi': category_roi,
                'top_campaigns': top_campaigns
            }
            
        except Exception as e:
            logger.error(f"Error getting campaign insights: {e}")
            return {}
    
    def save_models(self, filepath: str) -> bool:
        """Save trained models to disk"""
        if not self.is_trained:
            logger.error("Models not trained. Call train_models() first.")
            return False
        
        try:
            model_data = {
                'revenue_model': self.revenue_model,
                'engagement_model': self.engagement_model,
                'roi_model': self.roi_model,
                'scaler': self.scaler,
                'label_encoders': self.label_encoders,
                'feature_columns': self.feature_columns
            }
            joblib.dump(model_data, filepath)
            logger.info(f"Models saved to {filepath}")
            return True
        except Exception as e:
            logger.error(f"Error saving models: {e}")
            return False
    
    def load_models(self, filepath: str) -> bool:
        """Load trained models from disk"""
        try:
            if not os.path.exists(filepath):
                logger.error(f"Model file not found: {filepath}")
                return False
            
            model_data = joblib.load(filepath)
            self.revenue_model = model_data['revenue_model']
            self.engagement_model = model_data['engagement_model']
            self.roi_model = model_data['roi_model']
            self.scaler = model_data['scaler']
            self.label_encoders = model_data['label_encoders']
            self.feature_columns = model_data['feature_columns']
            self.is_trained = True
            
            logger.info(f"Models loaded from {filepath}")
            return True
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            return False
