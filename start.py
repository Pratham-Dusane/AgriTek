#!/usr/bin/env python3
"""
AgriTech Startup Script
This script initializes and runs the AgriTech web application
"""

import os
import sys
import subprocess

def check_requirements():
    """Check if all required files exist"""
    required_files = [
        'rice_yield_model.pkl',
        'wheat_yield_model.pkl', 
        'state_encoder.pkl',
        'ICRISAT-District Level Data.csv'
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("❌ Missing required files:")
        for file in missing_files:
            print(f"   - {file}")
        print("\nPlease ensure all model files and data files are present.")
        return False
    
    print("✅ All required files found!")
    return True

def install_dependencies():
    """Install Python dependencies"""
    print("📦 Installing dependencies...")
    
    # Try Windows-specific requirements first
    requirements_file = 'requirements-windows.txt' if os.name == 'nt' else 'requirements.txt'
    
    try:
        # First, upgrade pip to latest version
        print("🔄 Upgrading pip...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'])
        
        # Install dependencies
        print(f"📦 Installing dependencies from {requirements_file}...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', requirements_file])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        print("\n🔄 Trying alternative installation method...")
        
        # Try installing packages individually
        packages = [
            'Flask==2.3.3',
            'Flask-CORS==4.0.0', 
            'Flask-SQLAlchemy==3.0.5',
            'pandas',
            'numpy',
            'scikit-learn',
            'joblib',
            'requests',
            'matplotlib',
            'seaborn'
        ]
        
        try:
            for package in packages:
                print(f"📦 Installing {package}...")
                subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
            print("✅ Dependencies installed successfully!")
            return True
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies with alternative method")
            print("\n💡 Manual installation suggestions:")
            print("   1. Try: pip install --only-binary=all -r requirements.txt")
            print("   2. Or install packages individually: pip install Flask pandas numpy scikit-learn")
            print("   3. Make sure you have Visual Studio Build Tools installed")
            return False

def main():
    """Main startup function"""
    print("🌱 AgriTech - Smart Farming Solutions")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists('app.py'):
        print("❌ app.py not found. Please run this script from the project root directory.")
        sys.exit(1)
    
    # Check required files
    if not check_requirements():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    print("\n🚀 Starting AgriTech application...")
    print("📱 Open your browser and navigate to: http://localhost:5000")
    print("⏹️  Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Start the Flask application
    try:
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n👋 AgriTech application stopped. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
