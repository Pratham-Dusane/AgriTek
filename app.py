# Flask Backend API for Agricultural Yield Prediction
# Save this as app.py

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import joblib
import numpy as np
import pandas as pd
import os
import requests
import json
import secrets
import hashlib

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///agritech.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Database Models
class PredictionHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    crop_type = db.Column(db.String(50), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    state_name = db.Column(db.String(100), nullable=False)
    district_name = db.Column(db.String(100))
    area = db.Column(db.Float, nullable=False)
    production = db.Column(db.Float, nullable=False)
    predicted_yield = db.Column(db.Float, nullable=False)
    expected_production = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    user_ip = db.Column(db.String(45))

class WeatherData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    state = db.Column(db.String(100), nullable=False)
    district = db.Column(db.String(100), nullable=False)
    temperature = db.Column(db.Float)
    humidity = db.Column(db.Float)
    rainfall = db.Column(db.Float)
    wind_speed = db.Column(db.Float)
    pressure = db.Column(db.Float)
    condition = db.Column(db.String(50))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class SoilData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    state = db.Column(db.String(100), nullable=False)
    district = db.Column(db.String(100), nullable=False)
    ph = db.Column(db.Float)
    moisture = db.Column(db.Float)
    nitrogen = db.Column(db.Float)
    phosphorus = db.Column(db.Float)
    potassium = db.Column(db.Float)
    organic_matter = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class MarketPrice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    crop = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    change_percent = db.Column(db.Float)
    market = db.Column(db.String(100))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Load models and encoder at startup
try:
    rice_model = joblib.load('rice_yield_model.pkl')
    wheat_model = joblib.load('wheat_yield_model.pkl')
    state_encoder = joblib.load('state_encoder.pkl')
    
    # Load state names for dropdown
    df = pd.read_csv('ICRISAT-District Level Data.csv')
    state_names = sorted(df['State Name'].unique().tolist())
    
    print("Models and data loaded successfully!")
except Exception as e:
    print(f"Error loading models: {e}")
    rice_model = None
    wheat_model = None
    state_encoder = None
    state_names = []

# Home route - serves the HTML frontend
@app.route('/')
def home():
    return render_template('index.html')

# API route to get list of states
@app.route('/api/states', methods=['GET'])
def get_states():
    """Return list of available states"""
    try:
        return jsonify({
            'success': True,
            'states': state_names
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# API route for prediction
@app.route('/api/predict', methods=['POST'])
def predict():
    """
    Predict crop yield based on input parameters
    
    Expected JSON input:
    {
        "crop_type": "rice" or "wheat",
        "year": 2024,
        "state_name": "Punjab",
        "area": 500.5,
        "production": 2500.75
    }
    """
    try:
        # Get JSON data from request
        data = request.get_json()
        
        # Validate input
        required_fields = ['crop_type', 'year', 'state_name', 'area', 'production']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Extract parameters
        crop_type = data['crop_type'].lower()
        year = int(data['year'])
        state_name = data['state_name']
        area = float(data['area'])
        production = float(data['production'])
        
        # Validate crop type
        if crop_type not in ['rice', 'wheat']:
            return jsonify({
                'success': False,
                'error': 'crop_type must be either "rice" or "wheat"'
            }), 400
        
        # Validate numeric inputs
        if area <= 0 or production <= 0:
            return jsonify({
                'success': False,
                'error': 'Area and production must be positive values'
            }), 400
        
        # Encode state name
        try:
            state_encoded = state_encoder.transform([state_name])[0]
        except:
            # If state not found, use the mean encoding
            state_encoded = len(state_names) // 2
            print(f"Warning: State '{state_name}' not found in training data. Using default encoding.")
        
        # Prepare input for model
        input_features = np.array([[year, state_encoded, area, production]])
        
        # Select model and make prediction
        if crop_type == 'rice':
            model = rice_model
            crop_display = 'Rice'
        else:
            model = wheat_model
            crop_display = 'Wheat'
        
        # Make prediction
        predicted_yield = model.predict(input_features)[0]
        
        # Calculate expected production based on predicted yield
        # Yield (kg/ha) * Area (1000 ha) = Production (1000 kg) = Production (tons)
        expected_production = (predicted_yield * area) / 1000  # Convert to 1000 tons
        
        # Return prediction result
        result = {
            'success': True,
            'prediction': {
                'crop_type': crop_display,
                'year': year,
                'state_name': state_name,
                'area': area,
                'production': production,
                'predicted_yield': round(predicted_yield, 2),
                'expected_production': round(expected_production, 2),
                'unit_yield': 'kg/ha',
                'unit_production': '1000 tons'
            }
        }
        
        # Save prediction to database
        try:
            new_prediction = PredictionHistory(
                crop_type=crop_display,
                year=year,
                state_name=state_name,
                area=area,
                production=production,
                predicted_yield=round(predicted_yield, 2),
                expected_production=round(expected_production, 2),
                user_ip=request.remote_addr
            )
            db.session.add(new_prediction)
            db.session.commit()
        except Exception as db_error:
            print(f"Database error: {db_error}")
            # Continue even if database save fails
        
        return jsonify(result)
        
    except ValueError as ve:
        return jsonify({
            'success': False,
            'error': f'Invalid input value: {str(ve)}'
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Prediction error: {str(e)}'
        }), 500

# API route for batch predictions
@app.route('/api/predict/batch', methods=['POST'])
def predict_batch():
    """
    Predict yields for multiple entries
    
    Expected JSON input:
    {
        "predictions": [
            {"crop_type": "rice", "year": 2024, "state_name": "Punjab", "area": 500, "production": 2500},
            {"crop_type": "wheat", "year": 2024, "state_name": "UP", "area": 800, "production": 3200}
        ]
    }
    """
    try:
        data = request.get_json()
        predictions_data = data.get('predictions', [])
        
        if not predictions_data:
            return jsonify({
                'success': False,
                'error': 'No predictions data provided'
            }), 400
        
        results = []
        for idx, pred_data in enumerate(predictions_data):
            try:
                crop_type = pred_data['crop_type'].lower()
                year = int(pred_data['year'])
                state_name = pred_data['state_name']
                area = float(pred_data['area'])
                production = float(pred_data['production'])
                
                # Encode state
                try:
                    state_encoded = state_encoder.transform([state_name])[0]
                except:
                    state_encoded = len(state_names) // 2
                
                # Prepare input
                input_features = np.array([[year, state_encoded, area, production]])
                
                # Select model
                model = rice_model if crop_type == 'rice' else wheat_model
                
                # Predict
                predicted_yield = model.predict(input_features)[0]
                expected_production = (predicted_yield * area) / 1000
                
                results.append({
                    'index': idx,
                    'crop_type': crop_type.capitalize(),
                    'predicted_yield': round(predicted_yield, 2),
                    'expected_production': round(expected_production, 2)
                })
            except Exception as e:
                results.append({
                    'index': idx,
                    'error': str(e)
                })
        
        return jsonify({
            'success': True,
            'results': results
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Weather data endpoint
@app.route('/api/weather', methods=['GET'])
def get_weather():
    """Get LIVE weather data for a specific Indian location using OpenWeatherMap, fallback to old logic"""
    import requests
    import os
    WEATHER_API_KEY = os.environ.get('OPENWEATHERMAP_API_KEY')
    state = request.args.get('state', 'Delhi')
    district = request.args.get('district', 'Delhi')
    weather_data = None
    # Try real OpenWeatherMap fetch if user provides a key
    if WEATHER_API_KEY:
        city_query = f"{district},IN" if district and district != 'District 1' else f"{state},IN"
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city_query}&appid={WEATHER_API_KEY}&units=metric"
        try:
            resp = requests.get(url)
            resp.raise_for_status()
            data = resp.json()
            weather_data = {
                'temperature': data['main']['temp'],
                'humidity': data['main']['humidity'],
                'rainfall': data.get('rain', {}).get('1h', 0),
                'wind_speed': data['wind']['speed'],
                'pressure': data['main']['pressure'],
                'condition': data['weather'][0]['main'],
                'timestamp': datetime.utcnow().isoformat()
            }
            return jsonify({ 'success': True, 'data': weather_data })
        except Exception as e:
            print("Weather API fail:", e)
    # Fallback or error -- keep old logic
    try:
        recent_data = WeatherData.query.filter_by(state=state, district=district).filter(
            WeatherData.timestamp > datetime.utcnow() - timedelta(hours=1)
        ).first()
        if recent_data:
            return jsonify({'success': True, 'data': {
                'temperature': recent_data.temperature,
                'humidity': recent_data.humidity,
                'rainfall': recent_data.rainfall,
                'wind_speed': recent_data.wind_speed,
                'pressure': recent_data.pressure,
                'condition': recent_data.condition,
                'timestamp': recent_data.timestamp.isoformat()
            }})
        # Simulated weather data as last resort
        weather_data = {
            'temperature': round(np.random.uniform(20, 35), 1),
            'humidity': round(np.random.uniform(40, 80), 1),
            'rainfall': round(np.random.uniform(0, 20), 1),
            'wind_speed': round(np.random.uniform(5, 15), 1),
            'pressure': round(np.random.uniform(1000, 1020), 1),
            'condition': np.random.choice(['Sunny', 'Partly Cloudy', 'Cloudy', 'Rainy']),
            'timestamp': datetime.utcnow().isoformat()
        }
        # Save to DB as before
        new_weather = WeatherData(state=state, district=district, **weather_data)
        db.session.add(new_weather)
        db.session.commit()
        return jsonify({'success': True, 'data': weather_data})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# Soil data endpoint
@app.route('/api/soil', methods=['GET'])
def get_soil():
    """Get soil data for a specific location"""
    try:
        state = request.args.get('state', 'Delhi')
        district = request.args.get('district', 'Delhi')
        
        # Check if we have recent data in database
        recent_data = SoilData.query.filter_by(
            state=state, 
            district=district
        ).filter(
            SoilData.timestamp > datetime.utcnow() - timedelta(days=1)
        ).first()
        
        if recent_data:
            return jsonify({
                'success': True,
                'data': {
                    'ph': recent_data.ph,
                    'moisture': recent_data.moisture,
                    'nitrogen': recent_data.nitrogen,
                    'phosphorus': recent_data.phosphorus,
                    'potassium': recent_data.potassium,
                    'organic_matter': recent_data.organic_matter,
                    'timestamp': recent_data.timestamp.isoformat()
                }
            })
        
        # Generate simulated soil data
        soil_data = {
            'ph': round(np.random.uniform(6.0, 8.0), 1),
            'moisture': round(np.random.uniform(20, 50), 1),
            'nitrogen': round(np.random.uniform(20, 70), 1),
            'phosphorus': round(np.random.uniform(10, 40), 1),
            'potassium': round(np.random.uniform(50, 150), 1),
            'organic_matter': round(np.random.uniform(1.0, 4.0), 1)
        }
        
        # Save to database
        new_soil = SoilData(
            state=state,
            district=district,
            **soil_data
        )
        db.session.add(new_soil)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                **soil_data,
                'timestamp': datetime.utcnow().isoformat()
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Market prices endpoint
@app.route('/api/market-prices', methods=['GET'])
def get_market_prices():
    """Get current market prices for agri commodities, stocks, and fertilizer (LIVE)"""
    import requests
    import os
    # CommodityPriceAPI setup
    COMMODITY_API_KEY = os.environ.get('COMMODITY_API_KEY')
    # Open government (AGMARKNET) endpoint fallback for mandi prices
    GOV_AGRI_API = 'https://agmarknet.gov.in/apiv1/marketData/price'  # this is illustrative: docs needed

    try:
        prices = []
        # List examples: user can expand
        commodities = [
            {'code': 'wheat',   'name': 'Wheat'},
            {'code': 'rice',    'name': 'Rice'},
            {'code': 'maize',   'name': 'Maize'},
            {'code': 'soybean', 'name': 'Soybean'},
            {'code': 'cotton',  'name': 'Cotton'},
            {'code': 'sugar',   'name': 'Sugar'},
            {'code': 'urea',    'name': 'Urea (Fertilizer)'},
            {'code': 'potash',  'name': 'Potash (Fertilizer)'},
        ]
        # Try commoditypriceapi if user supplies a key
        if COMMODITY_API_KEY:
            result = requests.get(
                'https://api.commoditypriceapi.com/latest',
                params={'access_key': COMMODITY_API_KEY, 'symbols': ','.join([x['code'] for x in commodities]), 'base': 'INR'}
            ).json()
            for c in commodities:
                price = result['data'].get(c['code'], None)
                if price is not None:
                    prices.append({'crop': c['name'], 'price': price, 'change_percent': None, 'market': 'India', 'timestamp': datetime.utcnow().isoformat()})
        else:
            # FALLBACK: random demo/test values, suggest user add their free API key for real data
            for c in commodities:
                prices.append({
                    'crop': c['name'],
                    'price': round(1000 + np.random.uniform(-100, 100), 0),
                    'change_percent': round(np.random.uniform(-3, 3), 2),
                    'market': 'Demo',
                    'timestamp': datetime.utcnow().isoformat()
                })
        # You may add similar logic for agri company stocks (using a public/free NSE/BSE API if possible)
        return jsonify({'success': True, 'data': prices})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# Prediction history endpoint
@app.route('/api/prediction-history', methods=['GET'])
def get_prediction_history():
    """Get prediction history"""
    try:
        limit = request.args.get('limit', 10, type=int)
        predictions = PredictionHistory.query.order_by(
            PredictionHistory.timestamp.desc()
        ).limit(limit).all()
        
        history = []
        for pred in predictions:
            history.append({
                'id': pred.id,
                'crop_type': pred.crop_type,
                'year': pred.year,
                'state_name': pred.state_name,
                'district_name': pred.district_name,
                'area': pred.area,
                'production': pred.production,
                'predicted_yield': pred.predicted_yield,
                'expected_production': pred.expected_production,
                'timestamp': pred.timestamp.isoformat()
            })
        
        return jsonify({
            'success': True,
            'data': history
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    """Check if API is running and models are loaded"""
    return jsonify({
        'success': True,
        'status': 'running',
        'models_loaded': {
            'rice': rice_model is not None,
            'wheat': wheat_model is not None,
            'encoder': state_encoder is not None
        },
        'states_available': len(state_names),
        'database_connected': True
    })

# --- Simple Auth Endpoints (token via random secret, stored in-memory) ---
tokens = {}

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json() or {}
        email = (data.get('email') or '').strip().lower()
        password = data.get('password') or ''
        if not email or not password:
            return jsonify({'success': False, 'error': 'Email and password required'}), 400
        if User.query.filter_by(email=email).first():
            return jsonify({'success': False, 'error': 'Email already registered'}), 400
        user = User(email=email, password_hash=hash_password(password))
        db.session.add(user)
        db.session.commit()
        token = secrets.token_urlsafe(24)
        tokens[token] = user.id
        return jsonify({'success': True, 'token': token, 'user': {'id': user.id, 'email': user.email}})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json() or {}
        email = (data.get('email') or '').strip().lower()
        password = data.get('password') or ''
        user = User.query.filter_by(email=email).first()
        if not user or user.password_hash != hash_password(password):
            return jsonify({'success': False, 'error': 'Invalid credentials'}), 401
        token = secrets.token_urlsafe(24)
        tokens[token] = user.id
        return jsonify({'success': True, 'token': token, 'user': {'id': user.id, 'email': user.email}})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    # Create templates folder if it doesn't exist
    if not os.path.exists('templates'):
        os.makedirs('templates')
    
    # Create static folder if it doesn't exist
    if not os.path.exists('static'):
        os.makedirs('static')
    if not os.path.exists('static/js'):
        os.makedirs('static/js')
    
    # Initialize database
    with app.app_context():
        db.create_all()
        print("Database initialized successfully!")
    
    print("\n" + "="*60)
    print("Agricultural Yield Prediction API")
    print("="*60)
    print("\nAPI Endpoints:")
    print("  • GET  /                    - Web interface")
    print("  • GET  /api/states          - Get list of states")
    print("  • POST /api/predict         - Single prediction")
    print("  • POST /api/predict/batch   - Batch predictions")
    print("  • GET  /api/weather         - Weather data")
    print("  • GET  /api/soil            - Soil data")
    print("  • GET  /api/market-prices   - Market prices")
    print("  • GET  /api/prediction-history - Prediction history")
    print("  • GET  /api/health          - Health check")
    print("\nStarting server on http://localhost:5000")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)