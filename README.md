# Weather Insights Desktop

A Python application that retrieves current weather data for a selected city, structures the API response into business-readable measures, and presents the results in a desktop interface.

## 1. Project Overview

### Objective

Provide a simple, reliable way to retrieve and review current weather conditions by city. The application connects to the OpenWeatherMap Current Weather API, selects relevant fields from its JSON response, and displays them with consistent metric units.

### Data profile

| Attribute | Description |
| --- | --- |
| Source | OpenWeatherMap Current Weather API |
| Retrieval | On-demand request for a user-entered city |
| Source format | JSON |
| Measures | Temperature, feels-like temperature, humidity, pressure, wind speed, and conditions |
| Units | Celsius, percent, hPa, and meters per second |
| Output | City-level summary in a Tkinter desktop interface |

### Technology

Python 3.9+, Tkinter/ttk, and Requests.

## 2. Setup Instructions

### Prerequisites

- Python 3.9 or newer
- An [OpenWeatherMap API key](https://openweathermap.org/api)
- Tkinter (included with many Python installations; some Linux distributions require `python3-tk`)

### Installation and launch

1. Clone the repository and move into its directory:

   ```bash
   git clone https://github.com/<your-username>/weather-insights-desktop.git
   cd weather-insights-desktop
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   **Windows PowerShell**

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   **macOS/Linux**

   ```bash
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Set the API key in the current terminal session:

   **Windows PowerShell**

   ```powershell
   $env:OPENWEATHER_API_KEY="your_api_key"
   ```

   **Windows Command Prompt**

   ```cmd
   set OPENWEATHER_API_KEY=your_api_key
   ```

   **macOS/Linux**

   ```bash
   export OPENWEATHER_API_KEY="your_api_key"
   ```

5. Run the application:

   ```bash
   python src/weather_app.py
   ```

The application reads the key from `OPENWEATHER_API_KEY`. `.env.example` documents the variable name; `.env` files are not loaded automatically. Keep real credentials out of source control.

## 3. Core Data Workflow

The application follows a compact API-to-insight workflow:

1. **Request:** Submit the city name to the weather endpoint with metric units and a 10-second timeout.
2. **Validate:** Check the HTTP response and confirm the payload contains the fields required for a useful summary.
3. **Transform:** Select and normalize city, weather, and atmospheric measurements from the nested JSON response.
4. **Present:** Render the transformed values in the desktop interface, with units and clear handling of unavailable values.

### Data extraction

`fetch_weather()` owns the API request and converts the response into a stable application-level record:

```python
response = requests.get(
    API_URL,
    params={"q": city, "appid": api_key, "units": "metric"},
    timeout=TIMEOUT,
)
```

```python
return {
    "city": f'{payload.get("name", city)}, {country}'.strip(", "),
    "temperature": main.get("temp"),
    "feels_like": main.get("feels_like"),
    "humidity": main.get("humidity"),
    "pressure": main.get("pressure"),
    "wind_speed": wind.get("speed"),
    "description": weather[0].get("description", "Unavailable").capitalize(),
}
```

### Operational handling

- Rejects blank city input before sending a request.
- Handles unknown locations, HTTP errors, timeouts, network failures, and incomplete API responses.
- Displays unavailable values cleanly when optional measurements are missing.
- Keeps the API key in an environment variable rather than in the source code.

## 4. Wrap-up

Weather Insights Desktop demonstrates a complete small-scale data workflow: source data retrieval, response validation, field transformation, and user-facing presentation. The modular `fetch_weather()` function separates data access and transformation from the Tkinter interface.

### Future scope

- Persist timestamped observations for multiple cities in SQLite or PostgreSQL.
- Build a dashboard or notebook to explore weather patterns across locations and time.
- Add data quality checks and automated tests for response parsing and failure scenarios.
- Extend the workflow with historical data and evaluate forecasting methods where suitable data is available.
