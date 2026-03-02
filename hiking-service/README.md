# 🏔️ Hiking Assistant API

A standalone microservice for professional hiking route analysis, weather forecasting, risk assessment, and gear recommendation.

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.10+
- `pip` (Installed via `get-pip.py` if missing)

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Start the Service
```bash
./start_service.sh
```
The service will be available at `http://localhost:8000`.

## 🛠 API Endpoints

### 1. Health Check
Check if the service is running.
- **Method**: `GET`
- **URL**: `/health`
- **Response**: `{"status": "healthy"}`

---

### 2. Route Analysis
Parse a GPX file and return core metrics (distance, ascent, max elevation).
- **Method**: `POST`
- **URL**: `/v1/analyze/route`
- **Request Body** (Multipart Form):
  - `file`: The `.gpx` or `.kml` file.
- **Response**:
  ```json
  {
    "status": "success",
    "distance": 14.44,
    "ascent": 704.4,
    "max_ele": 352.1,
    "start_coords": [31.75, 119.35],
    "end_coords": [31.75, 119.35],
    "geojson": { ... }
  }
  ```

---

### 3. Full Analysis (Recommended)
Comprehensive assessment including route, weather, risk, gear, logistics, and layering.
- **Method**: `POST`
- **URL**: `/v1/analyze/full`
- **Request Body** (Multipart Form):
  - `file`: The `.gpx` file.
  - `home_lat`: Latitude of home/start city (default: `31.2304`).
  - `home_lon`: Longitude of home/start city (default: `121.4737`).
  - `start_date`: Optional. Target hiking start date (`YYYY-MM-DD`).
- **Key Features**:
  - **Weather Scenarios**: Best, Median, and Worst cases based on real-time data.
  - **Hard Triggers**: Safety thresholds (e.g., wind > 16m/s) that suggest cancellation.
  - **Ration & Gear**: Calculated using Naismith's rule and environmental factors.
  - **Logistics**: Estimated driving time and local food recommendations via Amap API.

**Example Call**:
```bash
curl -X POST \
  -F "file=@/path/to/route.gpx" \
  -F "start_date=2026-03-05" \
  http://localhost:8000/v1/analyze/full
```

## ⚙️ Configuration
The service uses the following environment variables:
- `AMAP_KEY`: High-precision location and logistics data (Amap/高德).

## 🗂 Project Structure
- `app/main.py`: FastAPI routes and application logic.
- `app/services/`: Modular logic for route, weather, risk, gear, etc.
- `app/schemas.py`: Pydantic models for data validation.
