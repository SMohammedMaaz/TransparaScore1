from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .connection import Base

class Company(Base):
    __tablename__ = "companies"
    
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(10), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    sector = Column(String(100))
    industry = Column(String(100))
    market_cap = Column(Float)
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    financial_data = relationship("FinancialData", back_populates="company")
    credit_scores = relationship("CreditScore", back_populates="company")
    news_items = relationship("NewsItem", back_populates="company")
    alerts = relationship("Alert", back_populates="company")

class FinancialData(Base):
    __tablename__ = "financial_data"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    date = Column(DateTime(timezone=True), nullable=False)
    
    # Financial metrics
    total_revenue = Column(Float)
    net_income = Column(Float)
    total_assets = Column(Float)
    total_debt = Column(Float)
    total_equity = Column(Float)
    current_assets = Column(Float)
    current_liabilities = Column(Float)
    operating_income = Column(Float)
    interest_expense = Column(Float)
    
    # Calculated ratios
    debt_to_equity = Column(Float)
    current_ratio = Column(Float)
    return_on_assets = Column(Float)
    interest_coverage = Column(Float)
    revenue_growth = Column(Float)
    
    # Stock data
    stock_price = Column(Float)
    market_cap = Column(Float)
    volume = Column(Integer)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    company = relationship("Company", back_populates="financial_data")

class NewsItem(Base):
    __tablename__ = "news_items"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    title = Column(String(500), nullable=False)
    content = Column(Text)
    url = Column(String(1000))
    source = Column(String(100))
    published_at = Column(DateTime(timezone=True), nullable=False)
    
    # NLP analysis results
    sentiment_score = Column(Float)  # -1 to 1
    sentiment_label = Column(String(20))  # positive, negative, neutral
    relevance_score = Column(Float)  # 0 to 1
    event_type = Column(String(100))  # earnings, merger, scandal, etc.
    
    # Impact on credit score
    credit_impact = Column(Float)  # estimated impact on credit score
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    company = relationship("Company", back_populates="news_items")

class CreditScore(Base):
    __tablename__ = "credit_scores"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    date = Column(DateTime(timezone=True), nullable=False)
    
    # Credit scores
    credit_score = Column(Float, nullable=False)  # 0-100 scale
    risk_level = Column(String(20))  # Very Low, Low, Medium, High, Very High
    
    # Model information
    model_version = Column(String(50))
    confidence = Column(Float)  # 0-1 scale
    
    # Traditional rating comparison
    sp_rating = Column(String(10))  # S&P rating if available
    moody_rating = Column(String(10))  # Moody's rating if available
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    company = relationship("Company", back_populates="credit_scores")
    explanations = relationship("ScoreExplanation", back_populates="credit_score")

class ScoreExplanation(Base):
    __tablename__ = "score_explanations"
    
    id = Column(Integer, primary_key=True, index=True)
    score_id = Column(Integer, ForeignKey("credit_scores.id"), nullable=False)
    
    # Feature contributions
    feature_name = Column(String(100), nullable=False)
    feature_value = Column(Float)
    shap_value = Column(Float)  # SHAP contribution
    importance_rank = Column(Integer)
    
    # Human-readable explanation
    explanation_text = Column(Text)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    credit_score = relationship("CreditScore", back_populates="explanations")

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    alert_type = Column(String(50), nullable=False)  # score_change, news_event, etc.
    severity = Column(String(20), nullable=False)  # low, medium, high, critical
    
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    
    # Alert metadata
    previous_score = Column(Float)
    current_score = Column(Float)
    score_change = Column(Float)
    
    # Status
    is_read = Column(Boolean, default=False)
    is_dismissed = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    company = relationship("Company", back_populates="alerts")

class ModelPerformance(Base):
    __tablename__ = "model_performance"
    
    id = Column(Integer, primary_key=True, index=True)
    model_version = Column(String(50), nullable=False)
    metric_name = Column(String(50), nullable=False)
    metric_value = Column(Float, nullable=False)
    evaluation_date = Column(DateTime(timezone=True), nullable=False)
    
    # Additional metadata
    test_set_size = Column(Integer)
    feature_count = Column(Integer)
    notes = Column(Text)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="user")  # user, analyst, admin
    
    # Profile information
    first_name = Column(String(100))
    last_name = Column(String(100))
    department = Column(String(100))
    
    # Status
    is_active = Column(Boolean, default=True)
    last_login = Column(DateTime(timezone=True))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
