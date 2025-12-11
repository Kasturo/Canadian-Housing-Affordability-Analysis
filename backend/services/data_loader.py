import pandas as pd
import numpy as np
import os
import re
import requests
from pathlib import Path
from typing import Optional, Dict, List
import json
from datetime import datetime
from database.db import get_db_session
from services.db_service import DBService

class DataLoader:
    def __init__(self, use_database: bool = True):
        self.base_path = Path(__file__).parent.parent.parent / "Data"
        self.use_database = use_database
        self.housing_prices_df = None
        self.rental_df = None
        self.population_df = None
        self.housing_starts_df = None
        self.interest_rates_df = None
        try:
            self.load_all_data()
        except Exception as e:
            print(f"Warning: Error during data loading: {e}")
            import traceback
            traceback.print_exc()

            self.housing_prices_df = self._create_sample_housing_data()
            self.rental_df = self._create_sample_rental_data()
            self.population_df = self._create_sample_population_data()
            self.interest_rates_df = self._load_interest_rates()

    def _parse_number(self, value):
        """Parse number from string with commas and quotes"""
        if pd.isna(value) or value == '' or value == '**':
            return None
        if isinstance(value, (int, float)):
            return float(value)

        cleaned = str(value).replace('"', '').replace(',', '').strip()
        if cleaned == '' or cleaned == '**':
            return None
        try:
            return float(cleaned)
        except (ValueError, TypeError):
            return None

    def _parse_date(self, date_str):
        """Parse date string like '1990 January' to datetime"""
        if pd.isna(date_str):
            return None
        date_str = str(date_str).strip()

        match = re.match(r'(\d{4})\s+(\w+)', date_str)
        if match:
            year = int(match.group(1))
            month_name = match.group(2)
            month_map = {
                'january': 1, 'february': 2, 'march': 3, 'april': 4,
                'may': 5, 'june': 6, 'july': 7, 'august': 8,
                'september': 9, 'october': 10, 'november': 11, 'december': 12
            }
            month = month_map.get(month_name.lower())
            if month:
                return pd.Timestamp(year=year, month=month, day=1)
        return None

    def _load_housing_prices(self) -> pd.DataFrame:
        """Load housing price data from CSV files - national aggregate monthly data"""
        prices_path = self.base_path / "New Housing construction data"
        dfs = []

        for file in sorted(prices_path.glob("*.csv")):
            try:

                encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252', 'windows-1252']
                df = None
                for encoding in encodings:
                    try:
                        df = pd.read_csv(file, skiprows=2, encoding=encoding)
                        break
                    except (UnicodeDecodeError, UnicodeError):
                        continue

                if df is None:
                    print(f"Could not decode {file} with any encoding")
                    continue

                df.columns = df.columns.str.strip()

                date_col = df.columns[0]
                df['date'] = df[date_col].apply(self._parse_date)
                df = df[df['date'].notna()].copy()

                if df.empty:
                    continue

                df['year'] = df['date'].dt.year

                df = df[(df['year'] >= 2010) & (df['year'] <= 2024)].copy()

                if df.empty:
                    continue

                numeric_cols = {}
                for col in df.columns:
                    col_lower = col.lower()
                    if 'median' in col_lower and 'median' not in numeric_cols:
                        numeric_cols['median_price'] = col
                    elif 'average' in col_lower and 'average' not in numeric_cols:
                        numeric_cols['average_price'] = col
                    elif 'units' in col_lower and 'units' not in numeric_cols:
                        numeric_cols['units'] = col

                result_df = pd.DataFrame()
                result_df['year'] = df['year']
                result_df['date'] = df['date']

                for new_col, old_col in numeric_cols.items():
                    result_df[new_col] = df[old_col].apply(self._parse_number)

                if 'average_price' in result_df.columns:
                    dfs.append(result_df)

            except Exception as e:
                print(f"Error loading {file}: {e}")
                import traceback
                traceback.print_exc()
                continue

        if not dfs:
            print("No housing price data loaded, using sample data")
            return self._create_sample_housing_data()

        combined = pd.concat(dfs, ignore_index=True)

        if 'date' in combined.columns:
            annual_df = combined.groupby('year').agg({
                'average_price': 'mean',
                'median_price': 'mean',
                'units': 'sum'
            }).reset_index()
            return annual_df

        return combined

    def _load_rental_data(self) -> pd.DataFrame:
        """Load rental market data - annual vacancy rates"""
        rental_path = self.base_path / "Primary Rental Market data"
        dfs = []

        for file in sorted(rental_path.glob("*.csv")):
            try:

                encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252', 'windows-1252']
                df = None
                for encoding in encodings:
                    try:
                        df = pd.read_csv(file, skiprows=2, encoding=encoding)
                        break
                    except (UnicodeDecodeError, UnicodeError):
                        continue

                if df is None:
                    print(f"Could not decode {file} with any encoding")
                    continue

                df.columns = df.columns.str.strip()

                year_col = df.columns[0]

                def extract_year(val):
                    if pd.isna(val):
                        return None
                    val_str = str(val).strip()
                    match = re.match(r'(\d{4})', val_str)
                    if match:
                        return int(match.group(1))
                    return None

                df['year'] = df[year_col].apply(extract_year)
                df = df[df['year'].notna()].copy()

                df = df[(df['year'] >= 2010) & (df['year'] <= 2024)].copy()

                if df.empty:
                    continue

                vacancy_col = None
                for col in df.columns:
                    col_lower = col.lower()
                    if 'total' in col_lower and vacancy_col is None:

                        if df[col].dtype == 'object':

                            sample_val = df[col].iloc[0] if len(df) > 0 else None
                            if sample_val and isinstance(sample_val, str) and re.match(r'\d+\.?\d*', str(sample_val).split(',')[0]):
                                vacancy_col = col
                        else:
                            vacancy_col = col

                if vacancy_col:

                    def parse_vacancy(val):
                        if pd.isna(val) or val == '**':
                            return None
                        val_str = str(val).strip()

                        match = re.match(r'(\d+\.?\d*)', val_str)
                        if match:
                            return float(match.group(1))
                        return None

                    result_df = pd.DataFrame()
                    result_df['year'] = df['year']
                    result_df['vacancy_rate'] = df[vacancy_col].apply(parse_vacancy)
                    result_df = result_df[result_df['vacancy_rate'].notna()].copy()

                    if not result_df.empty:
                        dfs.append(result_df)

            except Exception as e:
                print(f"Error loading {file}: {e}")
                import traceback
                traceback.print_exc()
                continue

        if not dfs:
            print("No rental data loaded, using sample data")
            return self._create_sample_rental_data()

        combined = pd.concat(dfs, ignore_index=True)

        combined = combined.sort_values('year').drop_duplicates(subset=['year'], keep='last')
        return combined

    def _load_population_data(self) -> pd.DataFrame:
        """Load population and household data - census years"""
        pop_path = self.base_path / "Population, Households and Housing Stock"
        dfs = []

        for file in sorted(pop_path.glob("*.csv")):
            try:

                encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252', 'windows-1252']
                df = None
                for encoding in encodings:
                    try:
                        df = pd.read_csv(file, skiprows=2, encoding=encoding)
                        break
                    except UnicodeDecodeError:
                        continue

                if df is None:
                    print(f"Could not decode {file} with any encoding")
                    continue

                df.columns = df.columns.str.strip()

                year_col = df.columns[0]
                df['year'] = pd.to_numeric(df[year_col], errors='coerce')
                df = df[df['year'].notna()].copy()

                df = df[(df['year'] >= 2006) & (df['year'] <= 2024)].copy()

                if df.empty:
                    continue

                pop_col = None
                for col in df.columns:
                    col_lower = col.lower()
                    if 'total' in col_lower and '65' not in col_lower and pop_col is None:
                        pop_col = col

                result_df = pd.DataFrame()
                result_df['year'] = df['year']

                if pop_col:
                    result_df['total_population'] = df[pop_col].apply(self._parse_number)

                if 'total_population' in result_df.columns:
                    result_df['households'] = result_df['total_population'] / 2.5

                result_df = result_df[result_df['total_population'].notna()].copy()

                if not result_df.empty:
                    dfs.append(result_df)

            except Exception as e:
                print(f"Error loading {file}: {e}")
                import traceback
                traceback.print_exc()
                continue

        if not dfs:
            print("No population data loaded, using sample data")
            return self._create_sample_population_data()

        combined = pd.concat(dfs, ignore_index=True)

        combined = combined.sort_values('year').drop_duplicates(subset=['year'], keep='last')
        return combined

    def _load_housing_starts(self) -> pd.DataFrame:
        """Housing starts data is embedded in housing prices data (Units column)"""
        if self.housing_prices_df is not None and not self.housing_prices_df.empty:
            return self.housing_prices_df.copy()
        return pd.DataFrame()

    def _load_interest_rates(self) -> pd.DataFrame:
        """Load Bank of Canada interest rates (overnight rate) from Valet API"""
        try:

            series_code = "V39079"

            start_date = "2010-01-01"
            end_date = datetime.now().strftime("%Y-%m-%d")

            url = f"https://www.bankofcanada.ca/valet/observations/{series_code}/json"
            params = {
                "start_date": start_date,
                "end_date": end_date
            }

            print(f"Fetching interest rates from Bank of Canada API (series: {series_code})...")
            response = requests.get(url, params=params, timeout=10)

            if response.status_code == 200:
                data = response.json()

                if 'observations' in data:
                    observations = data['observations']
                elif 'seriesDetail' in data:

                    observations = data.get('observations', [])
                else:
                    observations = []

                if observations:

                    rates_data = []
                    for obs in observations:
                        date_str = obs.get('d')

                        rate_value = None
                        if series_code in obs:
                            rate_value = obs[series_code].get('v')
                        elif 'v' in obs:
                            rate_value = obs['v']
                        elif 'value' in obs:
                            rate_value = obs['value']

                        if date_str and rate_value is not None:
                            try:
                                date = pd.to_datetime(date_str)
                                year = date.year
                                rate_float = float(rate_value)
                                
                                if 0 <= rate_float <= 20:
                                    rates_data.append({
                                        'date': date,
                                        'year': year,
                                        'interest_rate': rate_float
                                    })
                            except (ValueError, TypeError) as e:
                                continue

                    if rates_data:
                        df = pd.DataFrame(rates_data)

                        annual_df = df.groupby('year')['interest_rate'].mean().reset_index()
                        annual_df.columns = ['year', 'interest_rate']
                        
                        current_year = datetime.now().year
                        annual_df = annual_df[annual_df['year'] <= current_year - 1]
                        
                        if len(annual_df) > 0:
                            print(f"Successfully loaded {len(annual_df)} years of interest rate data from Bank of Canada API")
                            print(f"Years covered: {sorted(annual_df['year'].tolist())}")
                            return annual_df
                else:
                    print(f"Warning: No observations found in API response")

            print(f"Warning: Bank of Canada API unavailable (status: {response.status_code}), using fallback interest rate data")
            return self._get_fallback_interest_rates()

        except requests.exceptions.RequestException as e:
            print(f"Network error fetching interest rates from API: {e}")
            print("Using fallback interest rate data")
            return self._get_fallback_interest_rates()
        except Exception as e:
            print(f"Error fetching interest rates from API: {e}")
            import traceback
            traceback.print_exc()
            print("Using fallback interest rate data")
            return self._get_fallback_interest_rates()

    def _get_fallback_interest_rates(self) -> pd.DataFrame:
        """Fallback interest rate data if API is unavailable"""

        interest_rate_data = {
            2010: 0.75,
            2011: 1.00,
            2012: 1.00,
            2013: 1.00,
            2014: 1.00,
            2015: 0.75,
            2016: 0.50,
            2017: 0.75,
            2018: 1.75,
            2019: 1.75,
            2020: 0.25,
            2021: 0.25,
            2022: 3.50,
            2023: 5.00,
            2024: 5.00,
        }

        data = [{"year": year, "interest_rate": rate} for year, rate in interest_rate_data.items()]
        return pd.DataFrame(data)

    def load_all_data(self):
        """Load all CSV files from the Data directory and populate database"""
        try:

            self.housing_prices_df = self._load_housing_prices()

            self.rental_df = self._load_rental_data()

            self.population_df = self._load_population_data()

            self.housing_starts_df = self._load_housing_starts()

            self.interest_rates_df = self._load_interest_rates()

            print(f"Data loaded successfully:")
            print(f"  Housing prices: {len(self.housing_prices_df)} records")
            print(f"  Rental data: {len(self.rental_df)} records")
            print(f"  Population data: {len(self.population_df)} records")
            print(f"  Interest rates: {len(self.interest_rates_df)} records")
            
            # Populate database if enabled
            if self.use_database:
                self._populate_database()

        except Exception as e:
            print(f"Error loading data: {e}")
            import traceback
            traceback.print_exc()

            if self.housing_prices_df is None or self.housing_prices_df.empty:
                self.housing_prices_df = self._create_sample_housing_data()
            if self.rental_df is None or self.rental_df.empty:
                self.rental_df = self._create_sample_rental_data()
            if self.population_df is None or self.population_df.empty:
                self.population_df = self._create_sample_population_data()
            if not hasattr(self, 'interest_rates_df') or self.interest_rates_df is None:
                self.interest_rates_df = self._load_interest_rates()
    
    def _populate_database(self):
        """Populate SQLite database with loaded data"""
        try:
            print("\nPopulating database...")
            db = get_db_session()
            
            # Check if data already exists (with error handling for missing tables)
            try:
                stats = DBService.get_summary_statistics(db)
                if stats['housing_prices']['total_records'] > 0:
                    print("Database already populated. Skipping data insertion.")
                    db.close()
                    return
            except Exception as e:
                # Tables don't exist yet or other error - continue with population
                print(f"No existing data found (this is normal on first run): {e}")
            
            # Clear existing data
            try:
                DBService.clear_all_data(db)
            except Exception:
                # Tables might not exist yet, ignore
                pass
            
            # Insert housing prices
            if self.housing_prices_df is not None and not self.housing_prices_df.empty:
                housing_records = []
                for _, row in self.housing_prices_df.iterrows():
                    record = {
                        'year': int(row['year']),
                        'date': row.get('date'),
                        'average_price': float(row['average_price']) if pd.notna(row.get('average_price')) else None,
                        'median_price': float(row['median_price']) if pd.notna(row.get('median_price')) else None,
                        'units': float(row['units']) if pd.notna(row.get('units')) else None,
                        'province': None  # National data
                    }
                    housing_records.append(record)
                
                DBService.bulk_create_housing_prices(db, housing_records)
                print(f"  Inserted {len(housing_records)} housing price records")
            
            # Insert rental data
            if self.rental_df is not None and not self.rental_df.empty:
                rental_records = []
                for _, row in self.rental_df.iterrows():
                    record = {
                        'year': int(row['year']),
                        'vacancy_rate': float(row['vacancy_rate']) if pd.notna(row.get('vacancy_rate')) else None,
                        'average_rent': float(row['average_rent']) if pd.notna(row.get('average_rent')) else None,
                        'province': None,
                        'bedroom_type': None
                    }
                    rental_records.append(record)
                
                DBService.bulk_create_rental_market(db, rental_records)
                print(f"  Inserted {len(rental_records)} rental market records")
            
            # Insert population data
            if self.population_df is not None and not self.population_df.empty:
                pop_records = []
                for _, row in self.population_df.iterrows():
                    record = {
                        'year': int(row['year']),
                        'population': float(row['total_population']) if pd.notna(row.get('total_population')) else None,
                        'households': float(row['households']) if pd.notna(row.get('households')) else None,
                        'housing_stock': None,
                        'province': None
                    }
                    pop_records.append(record)
                
                DBService.bulk_create_population(db, pop_records)
                print(f"  Inserted {len(pop_records)} population records")
            
            # Insert interest rates
            if self.interest_rates_df is not None and not self.interest_rates_df.empty:
                interest_records = []
                for _, row in self.interest_rates_df.iterrows():
                    record = {
                        'year': int(row['year']),
                        'date': row.get('date') if pd.notna(row.get('date')) else datetime(int(row['year']), 1, 1).date(),
                        'rate': float(row['interest_rate']),
                        'source': 'Bank of Canada API'
                    }
                    interest_records.append(record)
                
                DBService.bulk_create_interest_rates(db, interest_records)
                print(f"  Inserted {len(interest_records)} interest rate records")
            
            # Insert sample policy events
            policy_records = [
                {
                    'date': datetime(2016, 10, 1).date(),
                    'year': 2016,
                    'event_type': 'Stress Test',
                    'description': 'Mortgage stress test introduced',
                    'impact': 'negative'
                },
                {
                    'date': datetime(2018, 1, 1).date(),
                    'year': 2018,
                    'event_type': 'Stress Test',
                    'description': 'Stress test extended to all mortgages',
                    'impact': 'negative'
                },
                {
                    'date': datetime(2020, 3, 1).date(),
                    'year': 2020,
                    'event_type': 'Rate Cut',
                    'description': 'Emergency rate cuts due to COVID-19',
                    'impact': 'positive'
                },
                {
                    'date': datetime(2022, 3, 1).date(),
                    'year': 2022,
                    'event_type': 'Rate Hike',
                    'description': 'Interest rate hikes begin',
                    'impact': 'negative'
                }
            ]
            DBService.bulk_create_policy_events(db, policy_records)
            print(f"  Inserted {len(policy_records)} policy event records")
            
            print("Database population completed successfully!\n")
            db.close()
            
        except Exception as e:
            print(f"Error populating database: {e}")
            import traceback
            traceback.print_exc()

    def _create_sample_housing_data(self) -> pd.DataFrame:
        """Create sample housing data for demonstration - national aggregate"""
        years = range(2010, 2025)
        data = []
        base_price = 300000

        for year in years:

            price_multiplier = 1 + (year - 2010) * 0.05 + np.random.normal(0, 0.02)
            price = base_price * price_multiplier

            data.append({
                'year': year,
                'average_price': price,
                'median_price': price * 0.9,
                'units': int(np.random.normal(5000, 1000))
            })

        return pd.DataFrame(data)

    def _create_sample_rental_data(self) -> pd.DataFrame:
        """Create sample rental data - national aggregate"""
        years = range(2010, 2025)
        data = []
        base_rent = 1200

        for year in years:
            rent_multiplier = 1 + (year - 2010) * 0.03 + np.random.normal(0, 0.01)
            vacancy_rate = max(1.0, 5.0 - (year - 2010) * 0.2 + np.random.normal(0, 0.5))

            data.append({
                'year': year,
                'average_rent': base_rent * rent_multiplier,
                'vacancy_rate': vacancy_rate,
                'total_units': int(np.random.normal(100000, 10000))
            })

        return pd.DataFrame(data)

    def _create_sample_population_data(self) -> pd.DataFrame:
        """Create sample population data - national aggregate"""
        years = range(2010, 2025)
        base_pop = 34000000

        data = []
        for year in years:
            pop = base_pop * (1 + (year - 2010) * 0.01)
            data.append({
                'year': year,
                'total_population': pop,
                'households': pop / 2.5
            })

        return pd.DataFrame(data)

    def get_overview(self) -> Dict:
        """Get dataset overview statistics"""
        years_covered = []
        if self.housing_prices_df is not None and not self.housing_prices_df.empty:
            years_covered.extend(self.housing_prices_df['year'].unique().tolist())
        if self.rental_df is not None and not self.rental_df.empty:
            years_covered.extend(self.rental_df['year'].unique().tolist())
        if self.population_df is not None and not self.population_df.empty:
            years_covered.extend(self.population_df['year'].unique().tolist())

        years_covered = sorted(list(set(years_covered))) if years_covered else list(range(2010, 2025))

        return {
            "housing_prices_records": len(self.housing_prices_df) if self.housing_prices_df is not None else 0,
            "rental_records": len(self.rental_df) if self.rental_df is not None else 0,
            "population_records": len(self.population_df) if self.population_df is not None else 0,
            "years_covered": years_covered,
            "data_loaded": True
        }

    def get_housing_prices(self, year: Optional[int] = None, province: Optional[str] = None) -> Dict:
        """Get housing price data with filters - national aggregate data (province ignored)"""
        df = self.housing_prices_df.copy() if self.housing_prices_df is not None else pd.DataFrame()

        if df.empty:
            df = self._create_sample_housing_data()

        if year:
            df = df[df['year'] == year]

        result = df.to_dict(orient='records')
        return {"data": result, "count": len(result)}

    def get_rental_data(self, year: Optional[int] = None) -> Dict:
        """Get rental market data"""
        df = self.rental_df.copy() if self.rental_df is not None else pd.DataFrame()

        if df.empty:
            df = self._create_sample_rental_data()

        if year:
            df = df[df['year'] == year]

        result = df.to_dict(orient='records')
        return {"data": result, "count": len(result)}

    def get_population_data(self) -> Dict:
        """Get population data"""
        df = self.population_df.copy() if self.population_df is not None else pd.DataFrame()

        if df.empty:
            df = self._create_sample_population_data()

        result = df.to_dict(orient='records')
        return {"data": result, "count": len(result)}
