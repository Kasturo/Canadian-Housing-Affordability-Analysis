from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, desc, asc
from typing import List, Optional, Dict, Any
from datetime import date, datetime
import pandas as pd

from database.models import HousingPrice, RentalMarket, Population, PolicyEvent, InterestRate

class DBService:
    """Service layer for database operations"""
    
    # Housing Prices CRUD
    @staticmethod
    def create_housing_price(db: Session, data: Dict[str, Any]) -> HousingPrice:
        """Create a housing price record"""
        record = HousingPrice(**data)
        db.add(record)
        db.commit()
        db.refresh(record)
        return record
    
    @staticmethod
    def bulk_create_housing_prices(db: Session, data_list: List[Dict[str, Any]]) -> None:
        """Bulk insert housing price records"""
        records = [HousingPrice(**data) for data in data_list]
        db.bulk_save_objects(records)
        db.commit()
    
    @staticmethod
    def get_housing_prices(
        db: Session,
        year: Optional[int] = None,
        province: Optional[str] = None,
        start_year: Optional[int] = None,
        end_year: Optional[int] = None
    ) -> List[HousingPrice]:
        """Query housing prices with filters"""
        query = db.query(HousingPrice)
        
        if year:
            query = query.filter(HousingPrice.year == year)
        if province:
            query = query.filter(HousingPrice.province == province)
        if start_year:
            query = query.filter(HousingPrice.year >= start_year)
        if end_year:
            query = query.filter(HousingPrice.year <= end_year)
        
        return query.order_by(HousingPrice.year).all()
    
    @staticmethod
    def get_housing_prices_df(
        db: Session,
        year: Optional[int] = None,
        province: Optional[str] = None
    ) -> pd.DataFrame:
        """Get housing prices as DataFrame"""
        records = DBService.get_housing_prices(db, year, province)
        if not records:
            return pd.DataFrame()
        
        data = [{
            'id': r.id,
            'year': r.year,
            'date': r.date,
            'average_price': r.average_price,
            'median_price': r.median_price,
            'units': r.units,
            'province': r.province
        } for r in records]
        
        return pd.DataFrame(data)
    
    # Rental Market CRUD
    @staticmethod
    def bulk_create_rental_market(db: Session, data_list: List[Dict[str, Any]]) -> None:
        """Bulk insert rental market records"""
        records = [RentalMarket(**data) for data in data_list]
        db.bulk_save_objects(records)
        db.commit()
    
    @staticmethod
    def get_rental_market(
        db: Session,
        year: Optional[int] = None,
        province: Optional[str] = None
    ) -> List[RentalMarket]:
        """Query rental market data with filters"""
        query = db.query(RentalMarket)
        
        if year:
            query = query.filter(RentalMarket.year == year)
        if province:
            query = query.filter(RentalMarket.province == province)
        
        return query.order_by(RentalMarket.year).all()
    
    @staticmethod
    def get_rental_market_df(
        db: Session,
        year: Optional[int] = None,
        province: Optional[str] = None
    ) -> pd.DataFrame:
        """Get rental market data as DataFrame"""
        records = DBService.get_rental_market(db, year, province)
        if not records:
            return pd.DataFrame()
        
        data = [{
            'id': r.id,
            'year': r.year,
            'vacancy_rate': r.vacancy_rate,
            'average_rent': r.average_rent,
            'province': r.province,
            'bedroom_type': r.bedroom_type
        } for r in records]
        
        return pd.DataFrame(data)
    
    # Population CRUD
    @staticmethod
    def bulk_create_population(db: Session, data_list: List[Dict[str, Any]]) -> None:
        """Bulk insert population records"""
        records = [Population(**data) for data in data_list]
        db.bulk_save_objects(records)
        db.commit()
    
    @staticmethod
    def get_population(
        db: Session,
        year: Optional[int] = None,
        province: Optional[str] = None
    ) -> List[Population]:
        """Query population data with filters"""
        query = db.query(Population)
        
        if year:
            query = query.filter(Population.year == year)
        if province:
            query = query.filter(Population.province == province)
        
        return query.order_by(Population.year).all()
    
    @staticmethod
    def get_population_df(
        db: Session,
        year: Optional[int] = None,
        province: Optional[str] = None
    ) -> pd.DataFrame:
        """Get population data as DataFrame"""
        records = DBService.get_population(db, year, province)
        if not records:
            return pd.DataFrame()
        
        data = [{
            'id': r.id,
            'year': r.year,
            'population': r.population,
            'households': r.households,
            'housing_stock': r.housing_stock,
            'province': r.province
        } for r in records]
        
        return pd.DataFrame(data)
    
    # Policy Events CRUD
    @staticmethod
    def bulk_create_policy_events(db: Session, data_list: List[Dict[str, Any]]) -> None:
        """Bulk insert policy event records"""
        records = [PolicyEvent(**data) for data in data_list]
        db.bulk_save_objects(records)
        db.commit()
    
    @staticmethod
    def get_policy_events(
        db: Session,
        year: Optional[int] = None,
        event_type: Optional[str] = None
    ) -> List[PolicyEvent]:
        """Query policy events with filters"""
        query = db.query(PolicyEvent)
        
        if year:
            query = query.filter(PolicyEvent.year == year)
        if event_type:
            query = query.filter(PolicyEvent.event_type == event_type)
        
        return query.order_by(PolicyEvent.date).all()
    
    # Interest Rates CRUD
    @staticmethod
    def bulk_create_interest_rates(db: Session, data_list: List[Dict[str, Any]]) -> None:
        """Bulk insert interest rate records"""
        records = [InterestRate(**data) for data in data_list]
        db.bulk_save_objects(records)
        db.commit()
    
    @staticmethod
    def get_interest_rates(
        db: Session,
        year: Optional[int] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> List[InterestRate]:
        """Query interest rates with filters"""
        query = db.query(InterestRate)
        
        if year:
            query = query.filter(InterestRate.year == year)
        if start_date:
            query = query.filter(InterestRate.date >= start_date)
        if end_date:
            query = query.filter(InterestRate.date <= end_date)
        
        return query.order_by(InterestRate.date).all()
    
    @staticmethod
    def get_interest_rates_df(db: Session, year: Optional[int] = None) -> pd.DataFrame:
        """Get interest rates as DataFrame"""
        records = DBService.get_interest_rates(db, year)
        if not records:
            return pd.DataFrame()
        
        data = [{
            'year': r.year,
            'date': r.date,
            'rate': r.rate,
            'source': r.source
        } for r in records]
        
        return pd.DataFrame(data)
    
    # Statistics & Aggregations
    @staticmethod
    def get_summary_statistics(db: Session) -> Dict[str, Any]:
        """Get summary statistics across all tables"""
        stats = {}
        
        # Housing prices stats
        housing_stats = db.query(
            func.count(HousingPrice.id).label('count'),
            func.avg(HousingPrice.average_price).label('avg_price'),
            func.min(HousingPrice.year).label('min_year'),
            func.max(HousingPrice.year).label('max_year')
        ).first()
        
        stats['housing_prices'] = {
            'total_records': housing_stats.count,
            'average_price': float(housing_stats.avg_price) if housing_stats.avg_price else None,
            'year_range': f"{housing_stats.min_year}-{housing_stats.max_year}"
        }
        
        # Rental market stats
        rental_stats = db.query(
            func.count(RentalMarket.id).label('count'),
            func.avg(RentalMarket.vacancy_rate).label('avg_vacancy')
        ).first()
        
        stats['rental_market'] = {
            'total_records': rental_stats.count,
            'average_vacancy_rate': float(rental_stats.avg_vacancy) if rental_stats.avg_vacancy else None
        }
        
        # Population stats
        pop_stats = db.query(func.count(Population.id)).scalar()
        stats['population'] = {'total_records': pop_stats}
        
        # Policy events stats
        policy_stats = db.query(func.count(PolicyEvent.id)).scalar()
        stats['policy_events'] = {'total_records': policy_stats}
        
        # Interest rates stats
        interest_stats = db.query(func.count(InterestRate.id)).scalar()
        stats['interest_rates'] = {'total_records': interest_stats}
        
        return stats
    
    # Clear data methods
    @staticmethod
    def clear_all_data(db: Session) -> None:
        """Clear all data from all tables"""
        db.query(InterestRate).delete()
        db.query(PolicyEvent).delete()
        db.query(Population).delete()
        db.query(RentalMarket).delete()
        db.query(HousingPrice).delete()
        db.commit()
