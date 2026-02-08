import os
import subprocess
import sys

def setup_environment():
    """Setup the air quality forecasting environment"""
    
    print("🌍 Setting up Air Quality Forecasting System...")
    
    # Create necessary directories
    directories = ['data', 'models', 'chroma_db']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    # Install requirements
    print("📦 Installing Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError:
        print("❌ Error installing dependencies")
        return False
    
    # Google Earth Engine authentication
    print("\n🛰️ Google Earth Engine Setup:")
    print("1. Go to https://earthengine.google.com/")
    print("2. Sign up for Earth Engine access")
    print("3. Run: earthengine authenticate")
    print("4. Follow the authentication process")
    
    # API Keys setup
    print("\n🔑 API Keys Setup:")
    print("1. Copy .env.example to .env")
    print("2. Get OpenAQ API key from: https://openaq.org/")
    print("3. Add your API keys to .env file")
    
    # Usage instructions
    print("\n🚀 Usage Instructions:")
    print("1. Authenticate with Google Earth Engine")
    print("2. Set up your API keys in .env file")
    print("3. Run: streamlit run app.py")
    print("4. Open your browser to the provided URL")
    
    print("\n✅ Setup complete! Ready to forecast air quality.")
    return True

if __name__ == "__main__":
    setup_environment()