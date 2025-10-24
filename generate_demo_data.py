#!/usr/bin/env python3
"""
Demo Data Generator for AgriTech
This script populates the database with sample data for demonstration
"""

import os
import sys
import random
from datetime import datetime, timedelta
import numpy as np

# Add current directory to path to import app modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db, WeatherData, SoilData, MarketPrice, PredictionHistory

def generate_demo_data():
    """Generate sample data for demonstration"""
    
    with app.app_context():
        # Create tables if they don't exist
        db.create_all()
        
        print("🌱 Generating demo data for AgriTech...")
        
        # Sample locations
        locations = [
            ('Punjab', 'Amritsar'), ('Haryana', 'Gurgaon'), ('Uttar Pradesh', 'Lucknow'),
            ('Maharashtra', 'Mumbai'), ('Karnataka', 'Bangalore'), ('Tamil Nadu', 'Chennai'),
            ('West Bengal', 'Kolkata'), ('Gujarat', 'Ahmedabad'), ('Rajasthan', 'Jaipur'),
            ('Delhi', 'Delhi')
        ]
        
        # Generate weather data for each location
        print("📊 Generating weather data...")
        for state, district in locations:
            weather = WeatherData(
                state=state,
                district=district,
                temperature=round(np.random.uniform(20, 35), 1),
                humidity=round(np.random.uniform(40, 80), 1),
                rainfall=round(np.random.uniform(0, 20), 1),
                wind_speed=round(np.random.uniform(5, 15), 1),
                pressure=round(np.random.uniform(1000, 1020), 1),
                condition=random.choice(['Sunny', 'Partly Cloudy', 'Cloudy', 'Rainy']),
                timestamp=datetime.utcnow() - timedelta(hours=random.randint(0, 24))
            )
            db.session.add(weather)
        
        # Generate soil data for each location
        print("🌍 Generating soil data...")
        for state, district in locations:
            soil = SoilData(
                state=state,
                district=district,
                ph=round(np.random.uniform(6.0, 8.0), 1),
                moisture=round(np.random.uniform(20, 50), 1),
                nitrogen=round(np.random.uniform(20, 70), 1),
                phosphorus=round(np.random.uniform(10, 40), 1),
                potassium=round(np.random.uniform(50, 150), 1),
                organic_matter=round(np.random.uniform(1.0, 4.0), 1),
                timestamp=datetime.utcnow() - timedelta(days=random.randint(0, 7))
            )
            db.session.add(soil)
        
        # Generate market prices
        print("💰 Generating market prices...")
        crops = ['Rice', 'Wheat', 'Maize', 'Soybean', 'Cotton', 'Sugarcane']
        markets = ['Mumbai', 'Delhi', 'Bangalore', 'Indore', 'Ahmedabad', 'Pune']
        
        for crop in crops:
            base_price = {
                'Rice': 2500, 'Wheat': 2200, 'Maize': 1800,
                'Soybean': 3200, 'Cotton': 6500, 'Sugarcane': 350
            }[crop]
            
            price = MarketPrice(
                crop=crop,
                price=round(base_price + np.random.uniform(-200, 200), 0),
                change_percent=round(np.random.uniform(-3, 3), 1),
                market=random.choice(markets),
                timestamp=datetime.utcnow() - timedelta(hours=random.randint(0, 6))
            )
            db.session.add(price)
        
        # Generate sample predictions
        print("🤖 Generating sample predictions...")
        sample_predictions = [
            ('Rice', 2024, 'Punjab', 500.5, 2500.75),
            ('Wheat', 2024, 'Uttar Pradesh', 800.2, 3200.5),
            ('Rice', 2024, 'West Bengal', 1200.0, 4800.0),
            ('Wheat', 2024, 'Haryana', 600.8, 2400.3),
            ('Rice', 2024, 'Tamil Nadu', 900.5, 3600.2),
        ]
        
        for crop_type, year, state_name, area, production in sample_predictions:
            # Simulate predicted yield (this would normally come from ML model)
            predicted_yield = round(np.random.uniform(2000, 5000), 2)
            expected_production = round((predicted_yield * area) / 1000, 2)
            
            prediction = PredictionHistory(
                crop_type=crop_type,
                year=year,
                state_name=state_name,
                area=area,
                production=production,
                predicted_yield=predicted_yield,
                expected_production=expected_production,
                timestamp=datetime.utcnow() - timedelta(days=random.randint(0, 30))
            )
            db.session.add(prediction)
        
        # Commit all data
        db.session.commit()
        
        print("✅ Demo data generated successfully!")
        print(f"📊 Added {len(locations)} weather records")
        print(f"🌍 Added {len(locations)} soil records") 
        print(f"💰 Added {len(crops)} market price records")
        print(f"🤖 Added {len(sample_predictions)} prediction records")
        print("\n🚀 You can now run the application with: python app.py")

if __name__ == '__main__':
    generate_demo_data()
