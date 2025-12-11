from sqlalchemy import Column, Integer, Float, String, Date, DateTime, Index
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class HousingPrice(Base):
    __tablename__ = "housing_prices"
    
    id = Column(Integer, primary_key=True, index=True)
    year = Column(Integer, nullable=False, index=True)
    date = Column(Date, nullable=True, index=True)
    average_price = Column(Float, nullable=True)
    median_price = Column(Float, nullable=True)
    units = Column(Float, nullable=True)
    province = Column(String(100), nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_year_province', 'year', 'province'),
    )

class RentalMarket(Base):
    __tablename__ = "rental_market"
    
    id = Column(Integer, primary_key=True, index=True)
    year = Column(Integer, nullable=False, index=True)
    vacancy_rate = Column(Float, nullable=True)
    average_rent = Column(Float, nullable=True)
    province = Column(String(100), nullable=True, index=True)
    bedroom_type = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_rental_year_province', 'year', 'province'),
    )

class Population(Base):
    __tablename__ = "population"
    
    id = Column(Integer, primary_key=True, index=True)
    year = Column(Integer, nullable=False, index=True)
    population = Column(Float, nullable=True)
    households = Column(Float, nullable=True)
    housing_stock = Column(Float, nullable=True)
    province = Column(String(100), nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class PolicyEvent(Base):
    __tablename__ = "policy_events"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False, index=True)
    year = Column(Integer, nullable=False, index=True)
    event_type = Column(String(100), nullable=False)
    description = Column(String(500), nullable=False)
    impact = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class InterestRate(Base):
    __tablename__ = "interest_rates"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False, index=True)
    year = Column(Integer, nullable=False, index=True)
    rate = Column(Float, nullable=False)
    source = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
