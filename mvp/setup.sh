#!/bin/bash

#######################################
# SportMonks MVP Setup Script
# Automated setup for quick deployment
#######################################

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
print_header() {
    echo -e "${BLUE}"
    echo "========================================"
    echo "$1"
    echo "========================================"
    echo -e "${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

check_command() {
    if command -v $1 &> /dev/null; then
        print_success "$1 is installed"
        return 0
    else
        print_error "$1 is not installed"
        return 1
    fi
}

# Main setup
main() {
    print_header "SportMonks MVP Setup"

    # Step 1: Check prerequisites
    print_header "Step 1: Checking Prerequisites"

    ALL_DEPS=true

    if ! check_command docker; then
        ALL_DEPS=false
        print_warning "Install Docker from: https://docs.docker.com/get-docker/"
    fi

    if ! check_command docker-compose; then
        # Try docker compose (v2 syntax)
        if ! docker compose version &> /dev/null; then
            ALL_DEPS=false
            print_warning "Install Docker Compose from: https://docs.docker.com/compose/install/"
        else
            print_success "docker compose is installed (v2)"
            alias docker-compose='docker compose'
        fi
    fi

    if ! check_command python3; then
        ALL_DEPS=false
        print_warning "Install Python from: https://www.python.org/downloads/"
    fi

    if [ "$ALL_DEPS" = false ]; then
        print_error "Please install missing dependencies and run again"
        exit 1
    fi

    # Step 2: Environment configuration
    print_header "Step 2: Environment Configuration"

    if [ ! -f .env ]; then
        print_info "Creating .env file..."

        # Ask for API key
        echo -e "${YELLOW}📝 Please enter your SportMonks API key:${NC}"
        read -p "API Key: " api_key

        if [ -z "$api_key" ]; then
            print_error "API key is required"
            exit 1
        fi

        # Create .env from template
        cp .env.example .env

        # Update API key
        if [[ "$OSTYPE" == "darwin"* ]]; then
            # macOS
            sed -i '' "s/your_api_key_here/$api_key/" .env
        else
            # Linux
            sed -i "s/your_api_key_here/$api_key/" .env
        fi

        print_success ".env file created"
    else
        print_info ".env file already exists, skipping..."
    fi

    # Step 3: Docker setup
    print_header "Step 3: Starting Docker Services"

    print_info "Stopping any existing containers..."
    docker-compose down > /dev/null 2>&1 || true

    print_info "Building Docker images..."
    docker-compose build --no-cache

    print_info "Starting services..."
    docker-compose up -d

    print_success "Docker services started"

    # Step 4: Wait for PostgreSQL
    print_header "Step 4: Waiting for PostgreSQL"

    print_info "Waiting for PostgreSQL to be ready..."

    MAX_TRIES=30
    COUNTER=0

    until docker exec sportmonks-postgres pg_isready -U sportmonks > /dev/null 2>&1; do
        COUNTER=$((COUNTER+1))
        if [ $COUNTER -eq $MAX_TRIES ]; then
            print_error "PostgreSQL failed to start"
            docker-compose logs postgres
            exit 1
        fi
        echo -n "."
        sleep 1
    done

    echo ""
    print_success "PostgreSQL is ready"

    # Step 5: Python environment
    print_header "Step 5: Python Environment Setup"

    if [ ! -d "venv" ]; then
        print_info "Creating virtual environment..."
        python3 -m venv venv
    fi

    print_info "Activating virtual environment..."
    source venv/bin/activate || . venv/bin/activate

    print_info "Installing Python dependencies..."
    pip install --quiet --upgrade pip
    pip install --quiet -r requirements.txt

    print_success "Python environment ready"

    # Step 6: Test API connection
    print_header "Step 6: Testing API Connection"

    print_info "Testing SportMonks API..."

    if python3 scripts/sportmonks_client.py > /dev/null 2>&1; then
        print_success "API connection successful"
    else
        print_warning "API connection test failed - please check your API key"
    fi

    # Step 7: Initial data ingestion
    print_header "Step 7: Initial Data Ingestion"

    echo -e "${YELLOW}Would you like to run initial data ingestion? (y/n)${NC}"
    read -p "This will take 2-5 minutes: " -n 1 -r
    echo

    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_info "Running full ingestion..."
        print_warning "This may take a few minutes..."

        python3 scripts/ingest.py full

        print_success "Initial data ingestion completed"
    else
        print_info "Skipping initial ingestion"
        print_warning "Remember to run: python scripts/ingest.py full"
    fi

    # Step 8: Verify setup
    print_header "Step 8: Verifying Setup"

    print_info "Checking services status..."
    docker-compose ps

    # Final summary
    print_header "Setup Complete! 🎉"

    echo -e "${GREEN}"
    echo "Your SportMonks MVP is ready!"
    echo ""
    echo "Access points:"
    echo "  📊 Dashboard:  http://localhost:8501"
    echo "  🗄️  pgAdmin:    http://localhost:5050"
    echo "  🐘 PostgreSQL: localhost:5432"
    echo ""
    echo "Credentials:"
    echo "  pgAdmin:    admin@sportmonks.local / admin123"
    echo "  PostgreSQL: sportmonks / sportmonks123"
    echo ""
    echo "Next steps:"
    echo "  1. Open http://localhost:8501 in your browser"
    echo "  2. Explore the dashboard"
    echo "  3. Run daily updates: python scripts/ingest.py incremental"
    echo ""
    echo "For more info, see: mvp/README.md"
    echo -e "${NC}"

    # Offer to open browser
    if command -v open &> /dev/null; then
        # macOS
        echo -e "${YELLOW}Would you like to open the dashboard now? (y/n)${NC}"
        read -p "> " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            open http://localhost:8501
        fi
    elif command -v xdg-open &> /dev/null; then
        # Linux
        echo -e "${YELLOW}Would you like to open the dashboard now? (y/n)${NC}"
        read -p "> " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            xdg-open http://localhost:8501
        fi
    fi
}

# Error handler
error_handler() {
    print_error "Setup failed at step: $1"
    print_info "Check logs with: docker-compose logs"
    print_info "For help, see: mvp/README.md"
    exit 1
}

# Trap errors
trap 'error_handler "$BASH_COMMAND"' ERR

# Run main
main
