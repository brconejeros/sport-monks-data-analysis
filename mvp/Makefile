.PHONY: help setup start stop restart logs status clean ingest-full ingest-incremental ingest-live stats build

# Default target
.DEFAULT_GOAL := help

help: ## Show this help message
	@echo "SportMonks MVP - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo ""

setup: ## Run initial setup (interactive)
	@echo "🚀 Running setup..."
	@./setup.sh

start: ## Start all Docker services
	@echo "🐳 Starting Docker services..."
	@docker-compose up -d
	@echo "✅ Services started!"
	@echo "📊 Dashboard: http://localhost:8501"
	@echo "🗄️  pgAdmin: http://localhost:5050"

stop: ## Stop all Docker services
	@echo "🛑 Stopping services..."
	@docker-compose down
	@echo "✅ Services stopped"

restart: stop start ## Restart all services

logs: ## Show logs from all services
	@docker-compose logs -f

logs-streamlit: ## Show Streamlit logs
	@docker-compose logs -f streamlit

logs-postgres: ## Show PostgreSQL logs
	@docker-compose logs -f postgres

status: ## Show status of all services
	@echo "📊 Service Status:"
	@docker-compose ps
	@echo ""
	@echo "🐘 PostgreSQL Connection Test:"
	@docker exec sportmonks-postgres pg_isready -U sportmonks || echo "❌ PostgreSQL not ready"

build: ## Rebuild Docker images
	@echo "🔨 Building Docker images..."
	@docker-compose build --no-cache
	@echo "✅ Build complete"

clean: ## Stop services and remove volumes (WARNING: deletes all data)
	@echo "⚠️  This will delete all data. Are you sure? [y/N] " && read ans && [ $${ans:-N} = y ]
	@echo "🧹 Cleaning up..."
	@docker-compose down -v
	@rm -rf venv logs/*.log data/*
	@echo "✅ Cleanup complete"

ingest-full: ## Run full data ingestion
	@echo "📥 Running full ingestion..."
	@python3 scripts/ingest.py full
	@echo "✅ Ingestion complete"

ingest-incremental: ## Run incremental ingestion (daily updates)
	@echo "🔄 Running incremental ingestion..."
	@python3 scripts/ingest.py incremental
	@echo "✅ Ingestion complete"

ingest-live: ## Update livescores
	@echo "⚡ Updating livescores..."
	@python3 scripts/ingest.py livescores
	@echo "✅ Livescores updated"

stats: ## Show ingestion statistics
	@python3 scripts/ingest.py stats

db-shell: ## Open PostgreSQL shell
	@docker exec -it sportmonks-postgres psql -U sportmonks -d sportmonks

db-backup: ## Backup database to file
	@echo "💾 Backing up database..."
	@mkdir -p backups
	@docker exec sportmonks-postgres pg_dump -U sportmonks sportmonks > backups/backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "✅ Backup saved to backups/"

db-restore: ## Restore database from latest backup
	@echo "📥 Restoring database..."
	@docker exec -i sportmonks-postgres psql -U sportmonks sportmonks < $(shell ls -t backups/*.sql | head -1)
	@echo "✅ Database restored"

test-api: ## Test SportMonks API connection
	@echo "🔍 Testing API connection..."
	@python3 scripts/sportmonks_client.py

test-db: ## Test database connection
	@echo "🔍 Testing database connection..."
	@python3 scripts/database.py

open-dashboard: ## Open dashboard in browser
	@echo "🌐 Opening dashboard..."
	@open http://localhost:8501 2>/dev/null || xdg-open http://localhost:8501 2>/dev/null || echo "Open http://localhost:8501 manually"

open-pgadmin: ## Open pgAdmin in browser
	@echo "🌐 Opening pgAdmin..."
	@open http://localhost:5050 2>/dev/null || xdg-open http://localhost:5050 2>/dev/null || echo "Open http://localhost:5050 manually"

install-deps: ## Install Python dependencies
	@echo "📦 Installing Python dependencies..."
	@pip install -r requirements.txt
	@echo "✅ Dependencies installed"

venv: ## Create Python virtual environment
	@echo "🐍 Creating virtual environment..."
	@python3 -m venv venv
	@echo "✅ Virtual environment created"
	@echo "Activate with: source venv/bin/activate"

format: ## Format Python code
	@echo "✨ Formatting code..."
	@black scripts/ streamlit/
	@echo "✅ Code formatted"

lint: ## Lint Python code
	@echo "🔍 Linting code..."
	@flake8 scripts/ streamlit/ --max-line-length=120
	@echo "✅ Linting complete"

schedule-daily: ## Add daily ingestion to crontab
	@echo "⏰ Adding daily ingestion to crontab..."
	@(crontab -l 2>/dev/null; echo "0 0 * * * cd $(PWD) && make ingest-incremental >> logs/cron.log 2>&1") | crontab -
	@echo "✅ Daily ingestion scheduled at 00:00"

schedule-live: ## Add live score updates to crontab (every 10 min)
	@echo "⏰ Adding livescore updates to crontab..."
	@(crontab -l 2>/dev/null; echo "*/10 * * * * cd $(PWD) && make ingest-live >> logs/cron.log 2>&1") | crontab -
	@echo "✅ Livescore updates scheduled every 10 minutes"

.PHONY: dev
dev: ## Start development environment
	@echo "🛠️  Starting development environment..."
	@make start
	@sleep 5
	@make open-dashboard
