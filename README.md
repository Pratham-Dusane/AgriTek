# AgriTech - Smart Farming Solutions

A comprehensive web application that helps farmers access real-time weather data, satellite imagery, soil conditions, and AI-powered yield predictions for rice and wheat crops.

## Features

### 🌤️ Weather & Soil Monitoring
- Real-time weather data (temperature, humidity, rainfall, wind speed, pressure)
- Soil condition analysis (pH, moisture, nutrients)
- Location-based data for Indian states and districts

### 🛰️ Satellite Imagery
- Live satellite view using free APIs
- Vegetation index mapping
- Land temperature and precipitation layers
- Interactive map with multiple layer controls

### 🤖 AI-Powered Yield Prediction
- Machine learning models for rice and wheat yield prediction
- Historical data analysis
- Prediction history tracking
- Database storage for future analysis

### 📊 Market Prices
- Real-time crop market prices
- Price change indicators
- Multiple market coverage across India

### 💡 Smart Farming Tips
- Soil health recommendations
- Water management guidance
- Pest control strategies

## Installation

1. **Clone or download the project files**

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Ensure you have the required model files:**
   - `rice_yield_model.pkl`
   - `wheat_yield_model.pkl`
   - `state_encoder.pkl`
   - `ICRISAT-District Level Data.csv`

4. **Run the application:**
   ```bash
   python app.py
   ```

5. **Open your browser and navigate to:**
   ```
   http://localhost:5000
   ```

## API Endpoints

- `GET /` - Main web interface
- `GET /api/states` - Get list of available states
- `POST /api/predict` - Single crop yield prediction
- `POST /api/predict/batch` - Batch yield predictions
- `GET /api/weather` - Weather data for location
- `GET /api/soil` - Soil data for location
- `GET /api/market-prices` - Current market prices
- `GET /api/prediction-history` - Prediction history
- `GET /api/health` - System health check

## Usage

### Weather & Soil Data
1. Select your state and district from the dropdown menus
2. Click "Get Data" to fetch current weather and soil conditions
3. View real-time statistics and detailed information

### Satellite Imagery
1. Navigate to the Satellite View section
2. Use the map to explore different regions
3. Toggle different layers (vegetation, temperature, precipitation)
4. Click "Refresh" to update satellite data

### Yield Prediction
1. Go to the Yield Prediction section
2. Select crop type (Rice or Wheat)
3. Enter year, state, area, and expected production
4. Click "Predict Yield" to get AI-powered predictions
5. View prediction results and historical data

### Market Prices
- View current market prices for various crops
- See price changes and market locations
- Data updates automatically every 6 hours

## Database

The application uses SQLite database (`agritech.db`) to store:
- Prediction history
- Weather data
- Soil data
- Market prices

The database is automatically created when you first run the application.

## Machine Learning Models

The yield prediction models are trained on historical agricultural data and use:
- **Random Forest** for rice yield prediction
- **Gradient Boosting** for wheat yield prediction
- **State encoding** for categorical data processing

## Technology Stack

- **Backend:** Flask (Python)
- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5
- **Database:** SQLite with SQLAlchemy
- **Maps:** Leaflet.js
- **ML:** scikit-learn, pandas, numpy
- **APIs:** RESTful API design

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For support or questions, please contact:
- Email: info@agritech.com
- Phone: +91 9876543210

## Future Enhancements

- Integration with real weather APIs (OpenWeatherMap, AccuWeather)
- Real satellite imagery APIs (NASA Worldview, Sentinel Hub)
- Mobile app development
- Advanced analytics dashboard
- IoT sensor integration
- Crop disease detection
- Irrigation scheduling
- Market price forecasting

## Live Market & Weather Data (Setup)

For live updates, you may set these environment variables:
- `OPENWEATHERMAP_API_KEY`: Get a free API key at https://openweathermap.org/api
- `COMMODITY_API_KEY`: Optionally, for real commodity/crop prices, get a free key at https://www.commoditypriceapi.com/ (see free tier limitations)

### How to set environment variables (Windows example):

Run these commands in your command prompt/PowerShell **before** starting your Flask app:

```
$env:OPENWEATHERMAP_API_KEY="your_key_here"
$env:COMMODITY_API_KEY="your_key_here"
python app.py
```

If keys are not set, simulated/demo data is shown. Real data appears as soon as you add your keys!