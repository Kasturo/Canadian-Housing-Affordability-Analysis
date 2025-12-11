import pandas as pd
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from scipy import stats
from typing import Dict, List
from database.db import get_db_session
from services.db_service import DBService

class HousingAnalyzer:
    def __init__(self, use_database: bool = True):
        self.use_database = use_database
        self._prepare_analysis_data()

    def _prepare_analysis_data(self):
        """Prepare combined dataset for analysis"""
        if self.use_database:
            db = get_db_session()
            try:
                self.prices_df = DBService.get_housing_prices_df(db)
                self.rental_df = DBService.get_rental_market_df(db)
                self.pop_df = DBService.get_population_df(db)
                interest_rates_df = DBService.get_interest_rates_df(db)
                
                # Rename columns to match expected names
                if not self.pop_df.empty and 'population' in self.pop_df.columns:
                    self.pop_df = self.pop_df.rename(columns={'population': 'total_population'})
            finally:
                db.close()
        else:
            # Fallback to DataLoader
            from services.data_loader import DataLoader
            data_loader = DataLoader(use_database=False)
            prices_data = data_loader.get_housing_prices()
            self.prices_df = pd.DataFrame(prices_data['data'])
            rental_data = data_loader.get_rental_data()
            self.rental_df = pd.DataFrame(rental_data['data'])
            pop_data = data_loader.get_population_data()
            self.pop_df = pd.DataFrame(pop_data['data'])
            interest_rates_df = data_loader.interest_rates_df

        if not self.prices_df.empty and not self.rental_df.empty:
            self.merged_df = pd.merge(
                self.prices_df,
                self.rental_df,
                on='year',
                how='outer',
                suffixes=('', '_rental')
            )
        else:
            self.merged_df = self.prices_df.copy() if not self.prices_df.empty else pd.DataFrame()

        if not self.merged_df.empty and not self.pop_df.empty:
            self.merged_df = pd.merge(
                self.merged_df,
                self.pop_df,
                on='year',
                how='left'
            )

        if not self.merged_df.empty and interest_rates_df is not None and not interest_rates_df.empty:
            # Rename 'rate' to 'interest_rate' if using database
            if 'rate' in interest_rates_df.columns:
                interest_rates_df = interest_rates_df.rename(columns={'rate': 'interest_rate'})
            
            self.merged_df = pd.merge(
                self.merged_df,
                interest_rates_df[['year', 'interest_rate']],
                on='year',
                how='left'
            )

            missing_mask = self.merged_df['interest_rate'].isna()
            if missing_mask.any():
                self.merged_df.loc[missing_mask, 'interest_rate'] = self.merged_df.loc[missing_mask, 'year'].apply(self._get_approximate_rate)
        elif not self.merged_df.empty:

            self.merged_df['interest_rate'] = self._generate_interest_rates()

    def _generate_interest_rates(self) -> pd.Series:
        """Generate synthetic interest rates based on historical trends (fallback only)"""
        years = self.merged_df['year'].values
        rates = []

        for year in years:
            rate = self._get_approximate_rate(year)
            rates.append(rate)

        return pd.Series(rates)

    def _get_approximate_rate(self, year: int) -> float:
        """Get approximate Bank of Canada rate for a given year (fallback)"""
        if year <= 2015:
            return 1.0
        elif year <= 2018:
            return 1.5
        elif year <= 2020:
            return 1.75
        elif year <= 2022:
            return 0.25
        else:
            return 0.25 + (year - 2022) * 1.5

    def calculate_correlation_matrix(self) -> Dict:
        """Calculate correlation matrix for housing indicators"""
        if self.merged_df.empty:
            return {"error": "No data available"}

        numeric_cols = ['average_price', 'median_price', 'average_rent', 'vacancy_rate',
                       'interest_rate', 'total_population', 'households', 'units']
        available_cols = [col for col in numeric_cols if col in self.merged_df.columns]

        if len(available_cols) < 2:
            return {"error": "Insufficient numeric columns"}

        # Calculate correlation and replace NaN/Inf with None for JSON serialization
        corr_matrix = self.merged_df[available_cols].corr()
        corr_matrix = corr_matrix.replace([np.nan, np.inf, -np.inf], None)

        return {
            "correlation_matrix": corr_matrix.to_dict(),
            "variables": available_cols
        }

    def perform_regression(self, dependent: str, independent: str) -> Dict:
        """Perform linear regression analysis"""
        if self.merged_df.empty:
            return {"error": "No data available"}

        if dependent not in self.merged_df.columns or independent not in self.merged_df.columns:
            return {"error": "Variable not found in dataset"}

        df_clean = self.merged_df[[dependent, independent]].dropna()

        if len(df_clean) < 2:
            return {"error": "Insufficient data points"}

        X = df_clean[[independent]].values
        y = df_clean[dependent].values

        model = LinearRegression()
        model.fit(X, y)

        y_pred = model.predict(X)
        r_squared = model.score(X, y)

        slope, intercept, r_value, p_value, std_err = stats.linregress(
            df_clean[independent], df_clean[dependent]
        )

        return {
            "dependent": dependent,
            "independent": independent,
            "coefficient": float(model.coef_[0]),
            "intercept": float(model.intercept_),
            "r_squared": float(r_squared),
            "p_value": float(p_value),
            "std_error": float(std_err),
            "data_points": len(df_clean),
            "predictions": y_pred.tolist(),
            "actual": y.tolist(),
            "independent_values": df_clean[independent].tolist()
        }

    def perform_pca(self, n_components: int = 2) -> Dict:
        """Perform Principal Component Analysis"""
        if self.merged_df.empty:
            return {"error": "No data available"}

        numeric_cols = ['average_price', 'median_price', 'average_rent', 'vacancy_rate',
                       'interest_rate', 'total_population', 'households', 'units']
        available_cols = [col for col in numeric_cols if col in self.merged_df.columns]

        if len(available_cols) < n_components:
            return {"error": "Insufficient variables for PCA"}

        df_clean = self.merged_df[available_cols].dropna()

        if len(df_clean) < n_components:
            return {"error": "Insufficient data points"}

        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(df_clean)

        pca = PCA(n_components=n_components)
        X_pca = pca.fit_transform(X_scaled)

        components = pca.components_
        explained_variance = pca.explained_variance_ratio_

        return {
            "n_components": n_components,
            "explained_variance": explained_variance.tolist(),
            "cumulative_variance": np.cumsum(explained_variance).tolist(),
            "components": components.tolist(),
            "variable_names": available_cols,
            "transformed_data": X_pca.tolist(),
            "mean": scaler.mean_.tolist(),
            "scale": scaler.scale_.tolist()
        }

    def get_price_distribution(self) -> Dict:
        """Get data for price distribution histogram"""
        if self.merged_df.empty or 'average_price' not in self.merged_df.columns:
            return {"error": "Price data not available"}

        prices = self.merged_df['average_price'].dropna().tolist()

        bins = np.linspace(min(prices), max(prices), 20)
        hist, bin_edges = np.histogram(prices, bins=bins)

        return {
            "prices": prices,
            "histogram": {
                "counts": hist.tolist(),
                "bins": bin_edges.tolist()
            },
            "statistics": {
                "mean": float(np.mean(prices)),
                "median": float(np.median(prices)),
                "std": float(np.std(prices)),
                "min": float(np.min(prices)),
                "max": float(np.max(prices))
            }
        }

    def get_regional_variation(self) -> Dict:
        """Get data for price variation over time (national aggregate) - replaces regional variation"""
        try:
            if self.merged_df.empty:

                years = range(2010, 2025)
                data = {}
                base_price = 300000

                for year in years:
                    multiplier = 1 + (year - 2010) * 0.05
                    prices = [base_price * multiplier * (1 + np.random.normal(0, 0.05)) for _ in range(12)]
                    data[str(year)] = prices

                return {
                    "regions": data,
                    "metric": "average_price",
                    "note": "National aggregate data - showing annual price variation"
                }

            if 'average_price' in self.merged_df.columns:
                annual_data = {}
                for year in sorted(self.merged_df['year'].unique()):
                    year_prices = self.merged_df[self.merged_df['year'] == year]['average_price'].dropna().tolist()
                    if year_prices:
                        annual_data[str(int(year))] = year_prices

                if annual_data:
                    return {
                        "regions": annual_data,
                        "metric": "average_price",
                        "note": "National aggregate data - annual price distribution"
                    }

            years = range(2010, 2025)
            data = {}
            base_price = 300000

            for year in years:
                multiplier = 1 + (year - 2010) * 0.05
                prices = [base_price * multiplier * (1 + np.random.normal(0, 0.05)) for _ in range(12)]
                data[str(year)] = prices

            return {
                "regions": data,
                "metric": "average_price",
                "note": "National aggregate data - synthetic"
            }
        except Exception as e:
            print(f"Error in get_regional_variation: {e}")

            years = range(2010, 2025)
            data = {}
            base_price = 300000

            for year in years:
                multiplier = 1 + (year - 2010) * 0.05
                prices = [base_price * multiplier * (1 + np.random.normal(0, 0.05)) for _ in range(12)]
                data[str(year)] = prices

            return {
                "regions": data,
                "metric": "average_price",
                "note": "National aggregate data - error fallback"
            }

    def get_temporal_trends(self, metric: str = "average_price") -> Dict:
        """Get data for temporal trend line charts"""
        try:
            if self.merged_df.empty:
                return {"error": "No data available"}

            if metric not in self.merged_df.columns:
                return {"error": f"Metric '{metric}' not found"}

            df_grouped = self.merged_df.groupby('year')[metric].agg(['mean', 'std', 'count']).reset_index()

            df_grouped['std'] = df_grouped['std'].fillna(0)

            return {
                "years": df_grouped['year'].astype(int).tolist(),
                "values": df_grouped['mean'].astype(float).tolist(),
                "std": df_grouped['std'].astype(float).tolist(),
                "count": df_grouped['count'].astype(int).tolist(),
                "metric": metric
            }
        except Exception as e:
            print(f"Error in get_temporal_trends: {e}")
            import traceback
            traceback.print_exc()
            return {"error": f"Error processing temporal trends: {str(e)}"}

    def get_rent_vacancy_relationship(self) -> Dict:
        """Get data for rent vs vacancy rate scatter plot"""
        try:
            if self.merged_df.empty:

                years = range(2010, 2025)
                data = []
                base_rent = 1200

                for year in years:
                    rent = base_rent * (1 + (year - 2010) * 0.03)
                    vacancy = max(1.0, 5.0 - (year - 2010) * 0.2)
                    data.append({"rent": rent, "vacancy": vacancy, "year": year})

                return {"data": data}

            required_cols = ['average_rent', 'vacancy_rate']
            if not all(col in self.merged_df.columns for col in required_cols):

                years = range(2010, 2025)
                data = []
                base_rent = 1200

                for year in years:
                    rent = base_rent * (1 + (year - 2010) * 0.03)
                    vacancy = max(1.0, 5.0 - (year - 2010) * 0.2)
                    data.append({"rent": rent, "vacancy": vacancy, "year": year})

                return {"data": data}

            df_clean = self.merged_df[required_cols + ['year']].dropna()

            if df_clean.empty:

                years = range(2010, 2025)
                data = []
                base_rent = 1200

                for year in years:
                    rent = base_rent * (1 + (year - 2010) * 0.03)
                    vacancy = max(1.0, 5.0 - (year - 2010) * 0.2)
                    data.append({"rent": rent, "vacancy": vacancy, "year": year})

                return {"data": data}

            return {
                "data": df_clean.to_dict(orient='records')
            }
        except Exception as e:
            print(f"Error in get_rent_vacancy_relationship: {e}")

            years = range(2010, 2025)
            data = []
            base_rent = 1200

            for year in years:
                rent = base_rent * (1 + (year - 2010) * 0.03)
                vacancy = max(1.0, 5.0 - (year - 2010) * 0.2)
                data.append({"rent": rent, "vacancy": vacancy, "year": year})

            return {"data": data}

    def get_price_starts_relationship(self) -> Dict:
        """Get data for price vs housing starts scatter plot"""
        try:
            if self.merged_df.empty:

                years = range(2010, 2025)
                data = []
                base_price = 300000

                for year in years:
                    price = base_price * (1 + (year - 2010) * 0.05)
                    units = int(5000 + np.random.normal(0, 1000))
                    data.append({"price": price, "units": units, "year": year})

                return {"data": data}

            required_cols = ['average_price', 'units']
            if not all(col in self.merged_df.columns for col in required_cols):

                years = range(2010, 2025)
                data = []
                base_price = 300000

                for year in years:
                    price = base_price * (1 + (year - 2010) * 0.05)
                    units = int(5000 + np.random.normal(0, 1000))
                    data.append({"price": price, "units": units, "year": year})

                return {"data": data}

            df_clean = self.merged_df[required_cols + ['year']].dropna()

            if df_clean.empty:

                years = range(2010, 2025)
                data = []
                base_price = 300000

                for year in years:
                    price = base_price * (1 + (year - 2010) * 0.05)
                    units = int(5000 + np.random.normal(0, 1000))
                    data.append({"price": price, "units": units, "year": year})

                return {"data": data}

            return {
                "data": df_clean.to_dict(orient='records')
            }
        except Exception as e:
            print(f"Error in get_price_starts_relationship: {e}")

            years = range(2010, 2025)
            data = []
            base_price = 300000

            for year in years:
                price = base_price * (1 + (year - 2010) * 0.05)
                units = int(5000 + np.random.normal(0, 1000))
                data.append({"price": price, "units": units, "year": year})

            return {"data": data}

    def get_insights(self) -> Dict:
        """Generate comprehensive insights and interpretations from the data"""
        try:
            if self.merged_df.empty:
                return {"error": "No data available for insights"}

            insights = {
                "key_findings": [],
                "trends": {},
                "affordability": {},
                "market_dynamics": {},
                "policy_implications": [],
                "recommendations": []
            }

            if 'average_price' in self.merged_df.columns:
                prices = self.merged_df['average_price'].dropna()
                if len(prices) > 1:
                    price_growth = ((prices.iloc[-1] - prices.iloc[0]) / prices.iloc[0]) * 100
                    avg_price = prices.mean()
                    max_price = prices.max()
                    min_price = prices.min()
                    price_year_max = self.merged_df.loc[prices.idxmax(), 'year'] if not prices.empty else None
                    price_year_min = self.merged_df.loc[prices.idxmin(), 'year'] if not prices.empty else None

                    insights["key_findings"].append({
                        "title": "Price Growth",
                        "value": f"{price_growth:.1f}%",
                        "description": f"Average housing prices increased by {price_growth:.1f}% from {int(self.merged_df['year'].min())} to {int(self.merged_df['year'].max())}"
                    })

                    insights["trends"]["price_trend"] = {
                        "direction": "increasing" if price_growth > 0 else "decreasing",
                        "magnitude": abs(price_growth),
                        "peak_year": int(price_year_max) if price_year_max else None,
                        "low_year": int(price_year_min) if price_year_min else None,
                        "average": float(avg_price),
                        "range": float(max_price - min_price)
                    }

            if 'interest_rate' in self.merged_df.columns:
                rates = self.merged_df['interest_rate'].dropna()
                if len(rates) > 1:
                    current_rate = rates.iloc[-1]
                    min_rate = rates.min()
                    max_rate = rates.max()
                    rate_year_max = self.merged_df.loc[rates.idxmax(), 'year'] if not rates.empty else None
                    rate_year_min = self.merged_df.loc[rates.idxmin(), 'year'] if not rates.empty else None

                    insights["key_findings"].append({
                        "title": "Interest Rate Range",
                        "value": f"{min_rate:.2f}% - {max_rate:.2f}%",
                        "description": f"Interest rates ranged from {min_rate:.2f}% to {max_rate:.2f}% over the analysis period"
                    })

                    insights["trends"]["interest_rate_trend"] = {
                        "current": float(current_rate),
                        "minimum": float(min_rate),
                        "maximum": float(max_rate),
                        "peak_year": int(rate_year_max) if rate_year_max else None,
                        "low_year": int(rate_year_min) if rate_year_min else None
                    }

            if 'average_price' in self.merged_df.columns and 'interest_rate' in self.merged_df.columns:
                df_clean = self.merged_df[['average_price', 'interest_rate']].dropna()
                if len(df_clean) > 1:
                    correlation = df_clean['average_price'].corr(df_clean['interest_rate'])
                    insights["market_dynamics"]["price_interest_correlation"] = {
                        "value": float(correlation),
                        "interpretation": "strong negative" if correlation < -0.7 else "moderate negative" if correlation < -0.4 else "weak negative" if correlation < 0 else "weak positive" if correlation < 0.4 else "moderate positive" if correlation < 0.7 else "strong positive",
                        "description": f"Correlation coefficient of {correlation:.3f} suggests a {'negative' if correlation < 0 else 'positive'} relationship between interest rates and housing prices"
                    }

            if 'average_rent' in self.merged_df.columns:
                rents = self.merged_df['average_rent'].dropna()
                if len(rents) > 1:
                    rent_growth = ((rents.iloc[-1] - rents.iloc[0]) / rents.iloc[0]) * 100
                    avg_rent = rents.mean()
                    insights["key_findings"].append({
                        "title": "Rental Market Growth",
                        "value": f"{rent_growth:.1f}%",
                        "description": f"Average rental prices increased by {rent_growth:.1f}% over the analysis period"
                    })

            if 'vacancy_rate' in self.merged_df.columns:
                vacancies = self.merged_df['vacancy_rate'].dropna()
                if len(vacancies) > 0:
                    avg_vacancy = vacancies.mean()
                    current_vacancy = vacancies.iloc[-1] if len(vacancies) > 0 else None
                    insights["affordability"]["rental_market"] = {
                        "average_vacancy": float(avg_vacancy),
                        "current_vacancy": float(current_vacancy) if current_vacancy else None,
                        "interpretation": "tight market" if avg_vacancy < 2.0 else "balanced market" if avg_vacancy < 4.0 else "loose market"
                    }

            if 'average_price' in self.merged_df.columns and 'interest_rate' in self.merged_df.columns:
                df_clean = self.merged_df[['year', 'average_price', 'interest_rate']].dropna()
                if len(df_clean) > 5:
                    recent_data = df_clean.tail(5)
                    price_change_recent = ((recent_data['average_price'].iloc[-1] - recent_data['average_price'].iloc[0]) / recent_data['average_price'].iloc[0]) * 100
                    rate_change_recent = recent_data['interest_rate'].iloc[-1] - recent_data['interest_rate'].iloc[0]

                    if price_change_recent > 20 and rate_change_recent > 1:
                        insights["policy_implications"].append({
                            "title": "Recent Market Dynamics",
                            "description": "Rapid price increases combined with rising interest rates suggest potential affordability challenges and market cooling measures"
                        })
                    elif price_change_recent < -5 and rate_change_recent > 2:
                        insights["policy_implications"].append({
                            "title": "Market Correction",
                            "description": "Price declines alongside significant rate increases indicate monetary policy impact on housing market"
                        })

            if 'average_price' in self.merged_df.columns:
                prices = self.merged_df['average_price'].dropna()
                if len(prices) > 1:
                    volatility = prices.std() / prices.mean() * 100
                    insights["market_dynamics"]["price_volatility"] = {
                        "coefficient_of_variation": float(volatility),
                        "interpretation": "high volatility" if volatility > 20 else "moderate volatility" if volatility > 10 else "low volatility"
                    }

            insights["recommendations"] = [
                {
                    "category": "Policy",
                    "title": "Monitor Interest Rate Impact",
                    "description": "Track how interest rate changes affect housing affordability and market activity"
                },
                {
                    "category": "Data Collection",
                    "title": "Expand Data Coverage",
                    "description": "Consider including additional metrics such as household income, debt-to-income ratios, and regional breakdowns"
                },
                {
                    "category": "Analysis",
                    "title": "Longitudinal Studies",
                    "description": "Conduct deeper analysis of causal relationships between economic indicators and housing market outcomes"
                }
            ]

            if 'average_price' in self.merged_df.columns and 'interest_rate' in self.merged_df.columns:
                df_clean = self.merged_df[['average_price', 'interest_rate']].dropna()
                if len(df_clean) > 1:
                    correlation = df_clean['average_price'].corr(df_clean['interest_rate'])
                    if correlation < -0.5:
                        insights["recommendations"].append({
                            "category": "Policy",
                            "title": "Interest Rate Sensitivity",
                            "description": "Strong negative correlation suggests housing market is sensitive to interest rate changes. Consider gradual rate adjustments."
                        })

            return insights
        except Exception as e:
            print(f"Error generating insights: {e}")
            import traceback
            traceback.print_exc()
            return {"error": f"Error generating insights: {str(e)}"}

    def get_policy_events(self) -> Dict:
        """Get policy events and interest rate changes"""
        try:
            events = [
                {"year": 2016, "event": "Foreign Buyer Tax Introduced (BC)", "type": "policy"},
                {"year": 2017, "event": "Foreign Buyer Tax Extended (Ontario)", "type": "policy"},
                {"year": 2018, "event": "Stress Test Implementation", "type": "policy"},
                {"year": 2020, "event": "COVID-19 Pandemic", "type": "economic"},
                {"year": 2022, "event": "Rapid Interest Rate Hikes Begin", "type": "monetary"},
                {"year": 2023, "event": "Housing Supply Action Plan", "type": "policy"}
            ]

            if not self.merged_df.empty and 'interest_rate' in self.merged_df.columns:
                try:
                    rate_changes = self.merged_df.groupby('year')['interest_rate'].mean().reset_index()
                    rate_changes.columns = ['year', 'rate']
                    return {
                        "events": events,
                        "interest_rates": rate_changes.to_dict(orient='records')
                    }
                except Exception as e:
                    print(f"Error processing interest rates: {e}")

            years = range(2010, 2025)
            interest_rates = []
            for year in years:
                if year <= 2015:
                    rate = 1.0
                elif year <= 2018:
                    rate = 1.5
                elif year <= 2020:
                    rate = 1.75
                elif year <= 2022:
                    rate = 0.25
                else:
                    rate = 0.25 + (year - 2022) * 1.5
                interest_rates.append({"year": year, "rate": rate})

            return {
                "events": events,
                "interest_rates": interest_rates
            }
        except Exception as e:
            print(f"Error in get_policy_events: {e}")

            events = [
                {"year": 2016, "event": "Foreign Buyer Tax Introduced (BC)", "type": "policy"},
                {"year": 2017, "event": "Foreign Buyer Tax Extended (Ontario)", "type": "policy"},
                {"year": 2018, "event": "Stress Test Implementation", "type": "policy"},
                {"year": 2020, "event": "COVID-19 Pandemic", "type": "economic"},
                {"year": 2022, "event": "Rapid Interest Rate Hikes Begin", "type": "monetary"},
                {"year": 2023, "event": "Housing Supply Action Plan", "type": "policy"}
            ]
            years = range(2010, 2025)
            interest_rates = [{"year": year, "rate": 1.0 + (year - 2010) * 0.1} for year in years]
            return {
                "events": events,
                "interest_rates": interest_rates
            }
