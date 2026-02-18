#!/bin/bash
#
# Local development setup script
# Installs dependencies and runs the broker locally
#

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_VERSION="3.11"

echo "=========================================="
echo "Service Broker Local Setup"
echo "=========================================="
echo ""

# Check Python version
echo "1. Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

INSTALLED_VERSION=$(python3 --version | awk '{print $2}')
echo "   ✓ Python $INSTALLED_VERSION found"
echo ""

# Create virtual environment
echo "2. Creating virtual environment..."
if [ ! -d "$PROJECT_DIR/venv" ]; then
    python3 -m venv "$PROJECT_DIR/venv"
    echo "   ✓ Virtual environment created"
else
    echo "   ✓ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "3. Activating virtual environment..."
source "$PROJECT_DIR/venv/bin/activate"
echo "   ✓ Virtual environment activated"
echo ""

# Install dependencies
echo "4. Installing dependencies..."
pip install -r "$PROJECT_DIR/requirements.txt" --quiet
echo "   ✓ Dependencies installed"
echo ""

# Create .env file if it doesn't exist
echo "5. Setting up configuration..."
if [ ! -f "$PROJECT_DIR/.env" ]; then
    cat > "$PROJECT_DIR/.env" << 'EOF'
FLASK_ENV=development
FLASK_DEBUG=1
BROKER_USERNAME=username
BROKER_PASSWORD=password
SERVICE_ID=service-guid-here
SERVICE_NAME=example-service
PLAN_ID=plan-guid-here
PLAN_NAME=standard
EOF
    echo "   ✓ Configuration file created (.env)"
else
    echo "   ✓ Configuration file already exists"
fi
echo ""

# Run tests
echo "6. Running tests..."
if python -m pytest tests/ -v 2>/dev/null; then
    echo "   ✓ All tests passed"
else
    echo "   ⚠ Some tests failed (continuing anyway)"
fi
echo ""

# Start broker
echo "=========================================="
echo "Starting Service Broker"
echo "=========================================="
echo ""
echo "Broker running at: http://localhost:8080"
echo ""
echo "Test the broker:"
echo "  curl -u username:password \\"
echo "    -H 'X-Broker-Api-Version: 2.12' \\"
echo "    http://localhost:8080/v2/catalog"
echo ""
echo "Run tests in another terminal:"
echo "  bash test-broker.sh"
echo ""
echo "Press Ctrl+C to stop the broker"
echo ""

python run.py
