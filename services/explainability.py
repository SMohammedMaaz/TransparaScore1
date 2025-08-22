import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any
import logging
from database.connection import get_db_session
from database.models import CreditScore, ScoreExplanation, Company, FinancialData, NewsItem
from utils.config import Config

# Optional SHAP import for explainability
try:
    import shap
    HAS_SHAP = True
except ImportError:
    HAS_SHAP = False

logger = logging.getLogger(__name__)

class ExplainabilityService:
    def __init__(self, model_service):
        self.model_service = model_service
        self.config = Config()
    
    def generate_shap_explanations(self, features: pd.DataFrame, company_ids: List[int]) -> Dict[int, Dict]:
        """Generate SHAP explanations for credit scores"""
        explanations = {}
        
        try:
            if not HAS_SHAP or self.model_service.explainer is None:
                logger.warning("SHAP explainer not initialized")
                # Generate mock explanations when SHAP is not available
                return self.generate_mock_explanations(features, company_ids)
            
            # Scale features
            features_scaled = self.model_service.scaler.transform(features)
            
            # Generate SHAP values
            if hasattr(self.model_service.explainer, 'shap_values'):
                # For tree explainers
                shap_values = self.model_service.explainer.shap_values(features_scaled)
            else:
                # For kernel explainers
                shap_values = self.model_service.explainer(features_scaled)
                if hasattr(shap_values, 'values'):
                    shap_values = shap_values.values
            
            # Process explanations for each company
            for i, company_id in enumerate(company_ids):
                if i < len(shap_values):
                    company_shap_values = shap_values[i]
                    feature_names = self.model_service.feature_names
                    
                    # Create feature contributions dictionary
                    feature_contributions = {}
                    for j, feature_name in enumerate(feature_names):
                        if j < len(company_shap_values):
                            feature_contributions[feature_name] = {
                                'shap_value': float(company_shap_values[j]),
                                'feature_value': float(features.iloc[i, j]),
                                'importance_rank': 0  # Will be set later
                            }
                    
                    # Rank features by absolute SHAP value
                    sorted_features = sorted(
                        feature_contributions.items(),
                        key=lambda x: abs(x[1]['shap_value']),
                        reverse=True
                    )
                    
                    # Update importance ranks
                    for rank, (feature_name, _) in enumerate(sorted_features):
                        feature_contributions[feature_name]['importance_rank'] = rank + 1
                    
                    explanations[company_id] = {
                        'feature_contributions': feature_contributions,
                        'base_value': float(self.model_service.explainer.expected_value) if hasattr(self.model_service.explainer, 'expected_value') else 50.0,
                        'prediction': float(features_scaled[i].sum()) if len(features_scaled) > i else 50.0
                    }
        
        except Exception as e:
            logger.error(f"Error generating SHAP explanations: {str(e)}")
        
        return explanations
    
    def generate_plain_language_explanation(self, company_id: int, score: float, feature_contributions: Dict) -> str:
        """Generate human-readable explanation for credit score"""
        try:
            with get_db_session() as session:
                company = session.query(Company).filter(Company.id == company_id).first()
                if not company:
                    return "Unable to generate explanation: company not found."
                
                company_name = company.name
                risk_level = self.config.get_risk_level(score)
                
                # Start explanation
                explanation = f"{company_name} has a credit score of {score:.1f}, indicating {risk_level.lower()} risk. "
                
                # Identify top positive and negative contributors
                positive_contributors = []
                negative_contributors = []
                
                for feature_name, contrib in feature_contributions.items():
                    shap_val = contrib['shap_value']
                    if abs(shap_val) > 0.5:  # Only consider significant contributions
                        if shap_val > 0:
                            positive_contributors.append((feature_name, shap_val, contrib['feature_value']))
                        else:
                            negative_contributors.append((feature_name, shap_val, contrib['feature_value']))
                
                # Sort by absolute impact
                positive_contributors.sort(key=lambda x: x[1], reverse=True)
                negative_contributors.sort(key=lambda x: abs(x[1]), reverse=True)
                
                # Add positive factors
                if positive_contributors:
                    explanation += "Positive factors include: "
                    pos_explanations = []
                    for feature_name, shap_val, feature_val in positive_contributors[:3]:
                        feature_explanation = self._explain_feature_impact(feature_name, feature_val, shap_val, True)
                        if feature_explanation:
                            pos_explanations.append(feature_explanation)
                    explanation += "; ".join(pos_explanations) + ". "
                
                # Add negative factors
                if negative_contributors:
                    explanation += "Concerning factors include: "
                    neg_explanations = []
                    for feature_name, shap_val, feature_val in negative_contributors[:3]:
                        feature_explanation = self._explain_feature_impact(feature_name, feature_val, shap_val, False)
                        if feature_explanation:
                            neg_explanations.append(feature_explanation)
                    explanation += "; ".join(neg_explanations) + ". "
                
                # Add recent news impact if significant
                news_impact = feature_contributions.get('news_credit_impact', {}).get('shap_value', 0)
                if abs(news_impact) > 1.0:
                    if news_impact > 0:
                        explanation += "Recent news coverage has been positive for the company's credit profile. "
                    else:
                        explanation += "Recent news coverage has raised some credit concerns. "
                
                return explanation
                
        except Exception as e:
            logger.error(f"Error generating plain language explanation: {str(e)}")
            return f"Credit score: {score:.1f}. Unable to generate detailed explanation."
    
    def _explain_feature_impact(self, feature_name: str, feature_value: float, shap_value: float, is_positive: bool) -> str:
        """Convert feature impact to plain language"""
        feature_explanations = {
            'debt_to_equity': {
                'positive': f"healthy debt-to-equity ratio of {feature_value:.2f}",
                'negative': f"concerning debt-to-equity ratio of {feature_value:.2f}"
            },
            'current_ratio': {
                'positive': f"strong liquidity with current ratio of {feature_value:.2f}",
                'negative': f"weak liquidity with current ratio of {feature_value:.2f}"
            },
            'return_on_assets': {
                'positive': f"efficient asset utilization with ROA of {feature_value:.1%}",
                'negative': f"poor asset efficiency with ROA of {feature_value:.1%}"
            },
            'interest_coverage': {
                'positive': f"comfortable interest coverage of {feature_value:.1f}x",
                'negative': f"tight interest coverage of {feature_value:.1f}x"
            },
            'market_cap_log': {
                'positive': "substantial market capitalization providing stability",
                'negative': "smaller market size increasing volatility risk"
            },
            'news_sentiment_mean': {
                'positive': "positive news sentiment indicating market confidence",
                'negative': "negative news sentiment reflecting market concerns"
            },
            'revenue_growth': {
                'positive': f"strong revenue growth of {feature_value:.1%}",
                'negative': f"declining revenue trend of {feature_value:.1%}"
            }
        }
        
        if feature_name in feature_explanations:
            return feature_explanations[feature_name]['positive' if is_positive else 'negative']
        else:
            return f"{feature_name.replace('_', ' ')} {'supports' if is_positive else 'weakens'} the credit profile"
    
    def store_explanations(self, score_id: int, feature_contributions: Dict, plain_explanation: str):
        """Store explanations in database"""
        try:
            with get_db_session() as session:
                # Clear existing explanations for this score
                session.query(ScoreExplanation).filter(ScoreExplanation.score_id == score_id).delete()
                
                # Store feature contributions
                for feature_name, contrib in feature_contributions.items():
                    explanation_record = ScoreExplanation(
                        score_id=score_id,
                        feature_name=feature_name,
                        feature_value=contrib['feature_value'],
                        shap_value=contrib['shap_value'],
                        importance_rank=contrib['importance_rank'],
                        explanation_text=plain_explanation if contrib['importance_rank'] == 1 else None
                    )
                    session.add(explanation_record)
                
                session.commit()
                logger.info(f"Stored explanations for score {score_id}")
                
        except Exception as e:
            logger.error(f"Error storing explanations: {str(e)}")
    
    def get_feature_trends(self, company_id: int, days_back: int = 30) -> Dict[str, Dict]:
        """Analyze feature trends over time"""
        trends = {}
        
        try:
            with get_db_session() as session:
                # Get recent financial data
                recent_data = session.query(FinancialData).filter(
                    FinancialData.company_id == company_id
                ).order_by(FinancialData.date.desc()).limit(10).all()
                
                if len(recent_data) < 2:
                    return trends
                
                # Analyze trends for key metrics
                key_metrics = ['debt_to_equity', 'current_ratio', 'return_on_assets', 'interest_coverage']
                
                for metric in key_metrics:
                    values = [getattr(record, metric, 0) or 0 for record in reversed(recent_data)]
                    if len(values) >= 2:
                        # Calculate trend
                        recent_avg = np.mean(values[-3:]) if len(values) >= 3 else values[-1]
                        older_avg = np.mean(values[:-3]) if len(values) >= 3 else values[0]
                        
                        trend_direction = "improving" if recent_avg > older_avg else "declining" if recent_avg < older_avg else "stable"
                        trend_magnitude = abs((recent_avg - older_avg) / (older_avg + 0.001))
                        
                        trends[metric] = {
                            'direction': trend_direction,
                            'magnitude': trend_magnitude,
                            'recent_value': recent_avg,
                            'previous_value': older_avg
                        }
        
        except Exception as e:
            logger.error(f"Error analyzing feature trends: {str(e)}")
        
        return trends
    
    def generate_event_explanations(self, company_id: int, days_back: int = 7) -> List[Dict]:
        """Generate explanations for recent events affecting credit score"""
        event_explanations = []
        
        try:
            with get_db_session() as session:
                # Get recent news with significant credit impact
                recent_news = session.query(NewsItem).filter(
                    NewsItem.company_id == company_id,
                    NewsItem.credit_impact.isnot(None)
                ).order_by(NewsItem.published_at.desc()).limit(5).all()
                
                for news_item in recent_news:
                    if abs(news_item.credit_impact or 0) > 1.0:  # Significant impact threshold
                        event_explanations.append({
                            'title': news_item.title,
                            'date': news_item.published_at,
                            'impact': news_item.credit_impact,
                            'explanation': f"This {'positive' if news_item.credit_impact > 0 else 'negative'} news event "
                                         f"{'improved' if news_item.credit_impact > 0 else 'weakened'} the credit score by "
                                         f"approximately {abs(news_item.credit_impact):.1f} points",
                            'event_type': news_item.event_type or 'general_news',
                            'sentiment': news_item.sentiment_label or 'neutral'
                        })
        
        except Exception as e:
            logger.error(f"Error generating event explanations: {str(e)}")
        
        return event_explanations
    
    def generate_mock_explanations(self, features: pd.DataFrame, company_ids: List[int]) -> Dict[int, Dict]:
        """Generate mock explanations when SHAP is not available"""
        explanations = {}
        
        # Mock feature names and importance
        feature_names = ['debt_to_equity', 'current_ratio', 'return_on_assets', 'interest_coverage', 
                        'market_cap_log', 'revenue_growth', 'news_sentiment_mean', 'news_credit_impact']
        
        for i, company_id in enumerate(company_ids):
            if i < len(features):
                # Generate mock SHAP values based on typical financial analysis
                feature_contributions = {}
                
                for j, feature_name in enumerate(feature_names):
                    if j < len(features.columns):
                        feature_value = features.iloc[i, j] if j < features.shape[1] else np.random.uniform(-2, 2)
                        
                        # Generate mock SHAP value based on feature type
                        if feature_name == 'debt_to_equity':
                            shap_value = -abs(feature_value) if feature_value > 1 else feature_value * 2
                        elif feature_name == 'current_ratio':
                            shap_value = feature_value if feature_value > 1 else -2
                        elif feature_name == 'return_on_assets':
                            shap_value = feature_value * 10
                        elif feature_name == 'interest_coverage':
                            shap_value = min(feature_value / 2, 5)
                        else:
                            shap_value = np.random.uniform(-3, 3)
                        
                        feature_contributions[feature_name] = {
                            'shap_value': float(shap_value),
                            'feature_value': float(feature_value),
                            'importance_rank': j + 1
                        }
                
                # Sort by absolute SHAP value
                sorted_features = sorted(
                    feature_contributions.items(),
                    key=lambda x: abs(x[1]['shap_value']),
                    reverse=True
                )
                
                # Update importance ranks
                for rank, (feature_name, _) in enumerate(sorted_features):
                    feature_contributions[feature_name]['importance_rank'] = rank + 1
                
                explanations[company_id] = {
                    'feature_contributions': feature_contributions,
                    'base_value': 50.0,
                    'prediction': 50.0 + sum(contrib['shap_value'] for contrib in feature_contributions.values())
                }
        
        return explanations
