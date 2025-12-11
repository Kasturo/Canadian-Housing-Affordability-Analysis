from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from typing import Optional
from services.data_loader import DataLoader
from services.analyzer import HousingAnalyzer
import json

router = APIRouter()

# Lazy initialization - will be created on first request
data_loader = None
analyzer = None

def get_data_loader():
    global data_loader
    if data_loader is None:
        data_loader = DataLoader()
    return data_loader

def get_analyzer():
    global analyzer
    if analyzer is None:
        analyzer = HousingAnalyzer()
    return analyzer

@router.get("/data/overview")
async def get_data_overview():
    """Get overview statistics of the dataset"""
    try:
        overview = get_data_loader().get_overview()
        return JSONResponse(content=overview)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/data/housing-prices")
async def get_housing_prices(year: Optional[int] = None, province: Optional[str] = None):
    """Get housing price data with optional filters"""
    try:
        data = get_data_loader().get_housing_prices(year=year, province=province)
        return JSONResponse(content=data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/data/rental-market")
async def get_rental_data(year: Optional[int] = None):
    """Get rental market data with optional year filter"""
    try:
        data = get_data_loader().get_rental_data(year=year)
        return JSONResponse(content=data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/data/population")
async def get_population_data():
    """Get population and household data"""
    try:
        data = get_data_loader().get_population_data()
        return JSONResponse(content=data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analysis/correlation")
async def get_correlation_matrix():
    """Get correlation matrix for housing indicators"""
    try:
        correlation = get_analyzer().calculate_correlation_matrix()
        return JSONResponse(content=correlation)
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"ERROR in correlation endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analysis/regression")
async def get_regression_analysis(
    dependent: str = "average_price",
    independent: str = "interest_rate"
):
    """Perform linear regression analysis"""
    try:
        results = get_analyzer().perform_regression(dependent, independent)
        return JSONResponse(content=results)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analysis/pca")
async def get_pca_analysis(n_components: int = 2):
    """Perform Principal Component Analysis"""
    try:
        pca_results = get_analyzer().perform_pca(n_components=n_components)
        return JSONResponse(content=pca_results)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/visualizations/price-distribution")
async def get_price_distribution():
    """Get data for price distribution histogram"""
    try:
        data = get_analyzer().get_price_distribution()
        return JSONResponse(content=data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/visualizations/regional-variation")
async def get_regional_variation():
    """Get data for regional variation box plots"""
    try:
        data = get_analyzer().get_regional_variation()
        return JSONResponse(content=data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/visualizations/temporal-trends")
async def get_temporal_trends(metric: str = "average_price"):
    """Get data for temporal trend line charts"""
    try:
        data = get_analyzer().get_temporal_trends(metric)

        if isinstance(data, dict) and "error" in data:
            raise HTTPException(status_code=400, detail=data["error"])
        return JSONResponse(content=data)
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error processing temporal trends: {str(e)}")

@router.get("/visualizations/rent-vacancy")
async def get_rent_vacancy_scatter():
    """Get data for rent vs vacancy rate scatter plot"""
    try:
        data = get_analyzer().get_rent_vacancy_relationship()
        return JSONResponse(content=data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/visualizations/price-starts")
async def get_price_starts_scatter():
    """Get data for price vs housing starts scatter plot"""
    try:
        data = get_analyzer().get_price_starts_relationship()
        return JSONResponse(content=data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/policy-events")
async def get_policy_events():
    """Get policy events and interest rate changes"""
    try:
        events = get_analyzer().get_policy_events()
        return JSONResponse(content=events)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/insights")
async def get_insights():
    """Get comprehensive insights and interpretations from the data"""
    try:
        insights = get_analyzer().get_insights()
        if isinstance(insights, dict) and "error" in insights:
            raise HTTPException(status_code=400, detail=insights["error"])
        return JSONResponse(content=insights)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
