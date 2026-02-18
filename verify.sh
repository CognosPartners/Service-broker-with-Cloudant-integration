#!/bin/bash
#
# Service Broker Verification Checklist
# Verifies all components are in place and ready
#

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}=========================================="
echo "Service Broker Verification Checklist"
echo "==========================================${NC}"
echo ""

CHECKS_PASSED=0
CHECKS_FAILED=0

# Helper functions
check_file() {
    if [ -f "$1" ]; then
        echo -e "${GREEN}✓${NC} $2"
        ((CHECKS_PASSED++))
    else
        echo -e "${RED}✗${NC} $2 - File not found: $1"
        ((CHECKS_FAILED++))
    fi
}

check_dir() {
    if [ -d "$1" ]; then
        echo -e "${GREEN}✓${NC} $2"
        ((CHECKS_PASSED++))
    else
        echo -e "${RED}✗${NC} $2 - Directory not found: $1"
        ((CHECKS_FAILED++))
    fi
}

check_python_syntax() {
    if python3 -m py_compile "$1" 2>/dev/null; then
        echo -e "${GREEN}✓${NC} $2 - Valid Python syntax"
        ((CHECKS_PASSED++))
    else
        echo -e "${RED}✗${NC} $2 - Invalid Python syntax: $1"
        ((CHECKS_FAILED++))
    fi
}

# ========================================================================
# Directory Structure
# ========================================================================

echo -e "${BLUE}[1/5] Directory Structure${NC}"
echo ""
check_dir "$PROJECT_DIR" "Project directory"
check_dir "$PROJECT_DIR/app" "App directory"
check_dir "$PROJECT_DIR/tests" "Tests directory"
echo ""

# ========================================================================
# Core Application Files
# ========================================================================

echo -e "${BLUE}[2/5] Core Application Files${NC}"
echo ""
check_file "$PROJECT_DIR/run.py" "Entry point"
check_file "$PROJECT_DIR/requirements.txt" "Dependencies"
check_file "$PROJECT_DIR/app/__init__.py" "Flask factory"
check_file "$PROJECT_DIR/app/config.py" "Configuration"
check_file "$PROJECT_DIR/app/auth.py" "Authentication"
check_file "$PROJECT_DIR/app/routes.py" "API endpoints"
check_file "$PROJECT_DIR/app/catalog.py" "Service catalog"
check_file "$PROJECT_DIR/app/storage.py" "Data storage"
check_file "$PROJECT_DIR/app/errors.py" "Error handling"
check_file "$PROJECT_DIR/app/database_storage_example.py" "Database template"
echo ""

# ========================================================================
# Docker & Deployment
# ========================================================================

echo -e "${BLUE}[3/5] Docker & Deployment Files${NC}"
echo ""
check_file "$PROJECT_DIR/Dockerfile" "Docker image"
check_file "$PROJECT_DIR/.dockerignore" "Docker ignore"
check_file "$PROJECT_DIR/deploy.sh" "Deployment script"
check_file "$PROJECT_DIR/code-engine-manifest.json" "Code Engine config"
echo ""

# ========================================================================
# Testing & Scripts
# ========================================================================

echo -e "${BLUE}[4/5] Testing & Scripts${NC}"
echo ""
check_file "$PROJECT_DIR/tests/test_broker.py" "Unit tests"
check_file "$PROJECT_DIR/tests/test_integration.py" "Integration tests"
check_file "$PROJECT_DIR/test-broker.sh" "API test script"
check_file "$PROJECT_DIR/local-dev.sh" "Development setup"
echo ""

# ========================================================================
# Documentation
# ========================================================================

echo -e "${BLUE}[5/5] Documentation${NC}"
echo ""
check_file "$PROJECT_DIR/README.md" "Main README"
check_file "$PROJECT_DIR/QUICKSTART.md" "Quick start guide"
check_file "$PROJECT_DIR/IMPLEMENTATION_SUMMARY.md" "Implementation summary"
check_file "$PROJECT_DIR/INDEX.md" "Navigation index"
check_file "$PROJECT_DIR/.gitignore" "Git ignore"
echo ""

# ========================================================================
# Python Syntax Check
# ========================================================================

echo -e "${BLUE}[BONUS] Python Syntax Validation${NC}"
echo ""
check_python_syntax "$PROJECT_DIR/run.py" "run.py"
check_python_syntax "$PROJECT_DIR/app/__init__.py" "app/__init__.py"
check_python_syntax "$PROJECT_DIR/app/auth.py" "app/auth.py"
check_python_syntax "$PROJECT_DIR/app/routes.py" "app/routes.py"
check_python_syntax "$PROJECT_DIR/app/catalog.py" "app/catalog.py"
check_python_syntax "$PROJECT_DIR/app/storage.py" "app/storage.py"
check_python_syntax "$PROJECT_DIR/app/errors.py" "app/errors.py"
check_python_syntax "$PROJECT_DIR/app/config.py" "app/config.py"
check_python_syntax "$PROJECT_DIR/tests/test_broker.py" "tests/test_broker.py"
check_python_syntax "$PROJECT_DIR/tests/test_integration.py" "tests/test_integration.py"
echo ""

# ========================================================================
# Summary
# ========================================================================

echo -e "${BLUE}=========================================="
echo "Verification Summary"
echo "==========================================${NC}"
echo ""
echo -e "${GREEN}Passed: $CHECKS_PASSED${NC}"
echo -e "${RED}Failed: $CHECKS_FAILED${NC}"
echo ""

if [ $CHECKS_FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All checks passed! Service broker is ready.${NC}"
    echo ""
    echo "Next steps:"
    echo "  1. Read QUICKSTART.md for 5-minute setup"
    echo "  2. Run: python run.py"
    echo "  3. Test: bash test-broker.sh"
    echo "  4. Deploy: bash deploy.sh broker-name registry"
    echo ""
    exit 0
else
    echo -e "${RED}✗ Some checks failed. Review the errors above.${NC}"
    exit 1
fi
