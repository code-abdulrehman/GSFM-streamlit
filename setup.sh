#!/bin/bash

# Google Cloud Storage File Manager Setup & Run Script
echo "🚀 Setting up Google Cloud Storage File Manager..."

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.7 or higher."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt

echo "✅ Dependencies installed successfully"

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️ .env file not found!"
    echo "📝 Please create a .env file with the following variables:"
    echo ""
    echo "GOOGLE_APPLICATION_CREDENTIALS_JSON_BASE64=your_base64_encoded_service_account_json"
    echo "PHOTO_STORAGE_BUCKET=your-bucket-name"
    echo "PUBLIC_BUCKET=your-public-bucket-name"
    echo ""
    echo "See README.md for detailed instructions."
    echo ""
    echo "❌ Cannot start application without .env file"
    echo "Please create the .env file and run this script again."
    exit 1
else
    echo "✅ .env file found"
fi

# Check if main-gui.py exists
if [ ! -f "main-gui.py" ]; then
    echo "❌ main-gui.py not found!"
    echo "Please ensure you're in the correct directory."
    exit 1
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "🚀 Starting Google Cloud Storage File Manager..."
echo "📱 The app will open in your default browser"
echo "🌐 If it doesn't open automatically, go to: http://localhost:8501"
echo ""
echo "⏹️  To stop the application, press Ctrl+C"
echo ""

# Start the Streamlit app
streamlit run main-gui.py --server.port 8501 --server.address localhost --browser.gatherUsageStats false
