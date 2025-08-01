# Financial Operations Automation - Makefile
# Convenient commands for development and deployment

.PHONY: help install install-dev test lint format clean run-streamlit run-flask docker-build docker-run deploy backup

# Default target
help:
	@echo "Financial Operations Automation - Available Commands:"
	@echo ""
	@echo "🚀 Setup & Installation:"
	@echo "  make install          Install production dependencies"
	@echo "  make install-dev      Install development dependencies"
	@echo "  make setup            Complete setup (virtual env + dependencies)"
	@echo ""
	@echo "🧪 Development & Testing:"
	@echo "  make test             Run test suite"
	@echo "  make test-coverage    Run tests with coverage report"
	@echo "  make lint             Run code linting (flake8)"
	@echo "  make format           Format code (black)"
	@echo "  make clean            Clean up temporary files"
	@echo ""
	@echo "▶️  Running Applications:"
	@echo "  make run-streamlit    Run Streamlit dashboard"
	@echo "  make run-flask        Run Flask dashboard"
	@echo "  make run-both         Run both dashboards (different ports)"
	@echo ""
	@echo "🐳 Docker Operations:"
	@echo "  make docker-build     Build Docker images"
	@echo "  make docker-run       Run with Docker Compose"
	@echo "  make docker-stop      Stop Docker containers"
	@echo "  make docker-clean     Clean Docker images and containers"
	@echo ""
	@echo "🚀 Deployment:"
	@echo "  make deploy-heroku    Deploy to Heroku"
	@echo "  make deploy-railway   Deploy to Railway"
	@echo "  make backup           Backup data and configuration"
	@echo ""

# Variables
PYTHON := python3
PIP := pip3
STREAMLIT_PORT := 8501
FLASK_PORT := 5000

# Setup and Installation
install:
	@echo "📦 Installing production dependencies..."
	$(PIP) install -r requirements/streamlit_requirements.txt
	@echo "✅ Production dependencies installed"

install-dev:
	@echo "📦 Installing development dependencies..."
	$(PIP) install -r requirements/streamlit_requirements.txt
	$(PIP) install -r requirements/flask_requirements.txt
	$(PIP) install pytest pytest-cov black flake8 pre-commit
	@echo "✅ Development dependencies installed"

setup:
	@echo "🏗️  Setting up development environment..."
	chmod +x scripts/setup.sh
	./scripts/setup.sh
	@echo "✅ Setup completed"

# Development and Testing
test:
	@echo "🧪 Running test suite..."
	$(PYTHON) -m pytest tests/ -v
	@echo "✅ Tests completed"

test-coverage:
	@echo "🧪 Running tests with coverage..."
	$(PYTHON) -m pytest tests/ --cov=. --cov-report=html --cov-report=term
	@echo "📊 Coverage report generated in htmlcov/"
	@echo "✅ Tests with coverage completed"

lint:
	@echo "🔍 Running code linting..."
	$(PYTHON) -m flake8 --max-line-length=100 --ignore=E203,W503 .
	@echo "✅ Linting completed"

format:
	@echo "🎨 Formatting code..."
	$(PYTHON) -m black --line-length=100 .
	@echo "✅ Code formatting completed"

clean:
	@echo "🧹 Cleaning up temporary files..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type f -name ".coverage" -delete
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	rm -rf dist/
	rm -rf build/
	@echo "✅ Cleanup completed"

# Running Applications
run-streamlit:
	@echo "🚀 Starting Streamlit dashboard on port $(STREAMLIT_PORT)..."
	@echo "📊 Dashboard will be available at: http://localhost:$(STREAMLIT_PORT)"
	streamlit run streamlit_dashboard/app.py --server.port=$(STREAMLIT_PORT)

run-flask:
	@echo "🚀 Starting Flask dashboard on port $(FLASK_PORT)..."
	@echo "📊 Dashboard will be available at: http://localhost:$(FLASK_PORT)"
	cd flask_dashboard && $(PYTHON) app.py

run-both:
	@echo "🚀 Starting both dashboards..."
	@echo "📊 Streamlit: http://localhost:$(STREAMLIT_PORT)"  
	@echo "📊 Flask: http://localhost:$(FLASK_PORT)"
	@echo "🛑 Press Ctrl+C to stop both"
	make run-streamlit & make run-flask

# Docker Operations
docker-build:
	@echo "🐳 Building Docker images..."
	docker-compose build
	@echo "✅ Docker images built"

docker-run:
	@echo "🐳 Starting Docker containers..."
	docker-compose up -d
	@echo "📊 Streamlit dashboard: http://localhost:8501"
	@echo "📊 Flask dashboard: http://localhost:5005"
	@echo "✅ Docker containers started"

docker-stop:
	@echo "🐳 Stopping Docker containers..."
	docker-compose down
	@echo "✅ Docker containers stopped"

docker-clean:
	@echo "🐳 Cleaning Docker images and containers..."
	docker-compose down --volumes --remove-orphans
	docker system prune -f
	@echo "✅ Docker cleanup completed"

docker-logs:
	@echo "📋 Viewing Docker container logs..."
	docker-compose logs -f

# Deployment
deploy-heroku:
	@echo "🚀 Deploying to Heroku..."
	@if [ ! -f "Procfile" ]; then \
		echo "web: streamlit run streamlit_dashboard/app.py --server.port=$PORT --server.address=0.0.0.0" > Procfile; \
	fi
	git add .
	git commit -m "Deploy to Heroku" || true
	git push heroku main
	@echo "✅ Deployed to Heroku"

deploy-railway:
	@echo "🚀 Deploying to Railway..."
	@if [ ! -f "railway.toml" ]; then \
		echo "[build]" > railway.toml; \
		echo "builder = \"NIXPACKS\"" >> railway.toml; \
		echo "[deploy]" >> railway.toml; \
		echo "startCommand = \"streamlit run streamlit_dashboard/app.py --server.port=$PORT --server.address=0.0.0.0\"" >> railway.toml; \
	fi
	railway login
	railway deploy
	@echo "✅ Deployed to Railway"

deploy-streamlit-cloud:
	@echo "🚀 Deploying to Streamlit Cloud..."
	@echo "1. Push your code to GitHub"
	@echo "2. Go to https://share.streamlit.io"
	@echo "3. Connect your GitHub repository"
	@echo "4. Set main file path: streamlit_dashboard/app.py"
	@echo "5. Add environment variables from .env file"
	@echo "📖 See docs/deployment.md for detailed instructions"

# Data Operations
backup:
	@echo "💾 Creating backup..."
	mkdir -p backups/$(shell date +%Y%m%d_%H%M%S)
	cp -r data/ backups/$(shell date +%Y%m%d_%H%M%S)/
	cp -r logs/ backups/$(shell date +%Y%m%d_%H%M%S)/ || true
	cp .env backups/$(shell date +%Y%m%d_%H%M%S)/.env.backup || true
	@echo "✅ Backup created in backups/$(shell date +%Y%m%d_%H%M%S)"

restore:
	@echo "📥 Available backups:"
	@ls -la backups/
	@echo "💡 To restore: cp -r backups/BACKUP_FOLDER/* ."

# Database Operations (if using database)
init-db:
	@echo "🗄️  Initializing database..."
	$(PYTHON) -c "from flask_dashboard.models import init_db; init_db()"
	@echo "✅ Database initialized"

migrate-db:
	@echo "🗄️  Running database migrations..."
	$(PYTHON) -c "from flask_dashboard.models import migrate_db; migrate_db()"
	@echo "✅ Database migrations completed"

# Security and Maintenance
security-check:
	@echo "🔒 Running security checks..."
	$(PIP) install safety bandit
	safety check
	bandit -r . -f json -o security_report.json || true
	@echo "🔍 Security report generated: security_report.json"
	@echo "✅ Security check completed"

update-deps:
	@echo "📦 Updating dependencies..."
	$(PIP) list --outdated
	@echo "💡 To update: pip install --upgrade <package_name>"
	@echo "💡 Or use: pip-review --local --interactive"

# Development Helpers
create-env:
	@echo "📝 Creating .env file from template..."
	@if [ ! -f ".env" ]; then \
		cp .env.example .env; \
		echo "✅ .env file created from .env.example"; \
		echo "📝 Please edit .env with your actual API keys"; \
	else \
		echo "⚠️  .env file already exists"; \
	fi

pre-commit-install:
	@echo "🔧 Installing pre-commit hooks..."
	pre-commit install
	@echo "✅ Pre-commit hooks installed"

pre-commit-run:
	@echo "🔧 Running pre-commit hooks..."
	pre-commit run --all-files
	@echo "✅ Pre-commit hooks completed"

# Monitoring and Logs
logs:
	@echo "📋 Viewing application logs..."
	@if [ -f "logs/financial_operations.log" ]; then \
		tail -f logs/financial_operations.log; \
	else \
		echo "❌ No log file found"; \
	fi

monitor:
	@echo "📊 Starting system monitoring..."
	@echo "💡 Install htop for better monitoring: sudo apt install htop"
	htop

# Quick Development Setup
dev-setup: clean create-env install-dev pre-commit-install
	@echo "🎉 Development environment ready!"
	@echo ""
	@echo "📋 Next steps:"
	@echo "1. Edit .env file with your API keys"
	@echo "2. Run: make test"
	@echo "3. Run: make run-streamlit"

# Production Setup
prod-setup: clean create-env install
	@echo "🏭 Production environment ready!"
	@echo ""
	@echo "📋 Next steps:"
	@echo "1. Edit .env with production values"
	@echo "2. Run: make docker-run"

# Quick Commands for Common Tasks
quick-test: format lint test
	@echo "✅ Quick test cycle completed"

quick-deploy: quick-test backup deploy-streamlit-cloud
	@echo "🚀 Quick deployment completed"

# Help for specific topics
help-docker:
	@echo "🐳 Docker Commands Help:"
	@echo ""
	@echo "build:   Build Docker images for both dashboards"
	@echo "run:     Start all services with Docker Compose"
	@echo "stop:    Stop all running containers"  
	@echo "clean:   Remove containers, images, and volumes"
	@echo "logs:    View logs from all containers"
	@echo ""
	@echo "🔧 Services included:"
	@echo "- Streamlit Dashboard (port 8501)"
	@echo "- Flask Dashboard (port 5005)"
	@echo "- PostgreSQL Database (port 5432)"
	@echo "- Redis Cache (port 6379)"
	@echo "- Nginx Reverse Proxy (port 80)"

help-deploy:
	@echo "🚀 Deployment Options Help:"
	@echo ""
	@echo "🌟 Streamlit Cloud (Recommended):"
	@echo "  - Free hosting for Streamlit apps"
	@echo "  - Auto-deploy from GitHub"
	@echo "  - Command: make deploy-streamlit-cloud"
	@echo ""
	@echo "🚀 Heroku:"
	@echo "  - Full-stack hosting"
	@echo "  - Supports both Flask and Streamlit"
	@echo "  - Command: make deploy-heroku"
	@echo ""
	@echo "🚄 Railway:"
	@echo "  - Modern deployment platform"
	@echo "  - Great for Python apps"
	@echo "  - Command: make deploy-railway"
	@echo ""
	@echo "🐳 Docker:"
	@echo "  - Self-hosted with Docker"
	@echo "  - Command: make docker-run"

# Version and Status
version:
	@echo "📊 Financial Operations Automation Dashboard"
	@echo "Version: 1.0.0"
	@echo "Python: $(shell $(PYTHON) --version)"
	@echo "Pip: $(shell $(PIP) --version)"
	@echo "Git: $(shell git --version)"

status:
	@echo "📊 System Status:"
	@echo ""
	@echo "🐍 Python Environment:"
	@$(PYTHON) --version
	@echo ""
	@echo "📦 Key Dependencies:"
	@$(PIP) show streamlit pandas plotly stripe requests 2>/dev/null | grep "Name:\|Version:" || echo "❌ Some dependencies missing"
	@echo ""
	@echo "📁 Project Structure:"
	@echo "✅ streamlit_dashboard/" && ls -la streamlit_dashboard/ > /dev/null 2>&1 || echo "❌ streamlit_dashboard/ missing"
	@echo "✅ flask_dashboard/" && ls -la flask_dashboard/ > /dev/null 2>&1 || echo "❌ flask_dashboard/ missing"  
	@echo "✅ requirements/" && ls -la requirements/ > /dev/null 2>&1 || echo "❌ requirements/ missing"
	@echo ""
	@echo "🔧 Configuration:"
	@echo "✅ .env file exists" && ls -la .env > /dev/null 2>&1 || echo "⚠️  .env file missing (run: make create-env)"