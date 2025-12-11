# Canadian Housing Affordability Analysis

A full-stack data science application that analyzes 15 years of Canadian housing market trends (2010–2024). This project aggregates data from CMHC and Statistics Canada to visualize the complex relationships between interest rates, population growth, and housing prices.



## Features

* **Interactive Dashboard:** A responsive frontend built with **React** and **Material UI** that visualizes key metrics like price distribution and temporal trends.
* **Statistical Analysis Engine:** A Python-based backend that performs real-time statistical modeling:
    * **Principal Component Analysis (PCA):** Reduces dimensionality to identify primary market drivers.
    * **Linear Regression:** Quantifies the correlation between interest rates and housing prices.
    * **Correlation Matrices:** visualizes relationships between rent, vacancy rates, and immigration numbers.
* **Policy Impact Tracking:** Maps historical policy events (e.g. 2018 Stress Test, 2022 Rate Hikes) against market performance.
* **REST API:** A robust **FastAPI** backend that serves processed data and analysis results.
* **Containerized Deployment:** Fully dockerized application for consistent deployment environments.

## Tech Stack

### Backend
* **Framework:** FastAPI (Python 3.9+)
* **Data Processing:** Pandas, NumPy
* **Machine Learning:** Scikit-learn (PCA, Linear Regression), SciPy
* **Database:** SQLAlchemy with SQLite

### Frontend
* **Framework:** React (Create React App)
* **UI Library:** Material UI (MUI)
* **Visualization:** Recharts
* **HTTP Client:** Axios

### DevOps
* **Containerization:** Docker & Docker Compose

## 📂 Project Structure

```bash
├── backend/
│   ├── api/            # API Route definitions
│   ├── database/       # Database models and connection logic
│   ├── services/       # Core logic (Analyzer, DataLoader)
│   └── main.py         # Application entry point
├── frontend/
│   ├── src/
│   │   ├── pages/      # Dashboard and Visualization pages
│   │   └── components/ # Reusable UI components
│   └── public/
├── Data/               # Raw CSV datasets (CMHC, StatsCan, historical interest rates)
└── docker-compose.yml  # Orchestration configuration