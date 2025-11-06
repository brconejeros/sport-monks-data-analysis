# 🚀 Quick Start - SportMonks MVP

Get your SportMonks analytics dashboard running in **5 minutes**!

## 🎯 What You'll Get

- **Interactive Dashboard** with fixtures, teams, and live scores
- **PostgreSQL Database** with optimized schemas
- **Automated Data Ingestion** from SportMonks API
- **Docker Setup** for easy deployment

## ⚡ Super Quick Start

```bash
# 1. Get your SportMonks API key from https://www.sportmonks.com/

# 2. Navigate to MVP directory
cd mvp

# 3. Run automated setup
./setup.sh

# 4. Open dashboard
open http://localhost:8501  # or visit manually
```

That's it! 🎉

## 📋 Prerequisites

Before running setup, ensure you have:

- ✅ Docker & Docker Compose
- ✅ Python 3.11+
- ✅ SportMonks API Key ([Get one here](https://www.sportmonks.com/))

## 🛠️ Alternative: Manual Setup

If you prefer manual setup or the script fails:

```bash
cd mvp

# 1. Configure environment
cp .env.example .env
nano .env  # Add your API key

# 2. Start Docker services
docker-compose up -d

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Run initial ingestion
python scripts/ingest.py full

# 5. Access dashboard
open http://localhost:8501
```

## 🔄 Using Makefile (Recommended)

The MVP includes a Makefile for common operations:

```bash
cd mvp

# Setup (one time)
make setup

# Start services
make start

# Run data ingestion
make ingest-full

# Show statistics
make stats

# Open dashboard
make open-dashboard

# See all commands
make help
```

## 📊 Access Points

After setup, access:

| Service | URL | Credentials |
|---------|-----|-------------|
| **Dashboard** | http://localhost:8501 | None |
| **pgAdmin** | http://localhost:5050 | admin@sportmonks.local / admin123 |
| **PostgreSQL** | localhost:5432 | sportmonks / sportmonks123 |

## 🎓 Next Steps

1. **Explore Dashboard**: Browse leagues, teams, and live scores
2. **Schedule Updates**: Run daily ingestion
   ```bash
   make schedule-daily
   ```
3. **Learn More**: Read [mvp/README.md](mvp/README.md) for detailed docs
4. **Scale Up**: When ready, see [PROJECT_PLAN.md](PROJECT_PLAN.md) for production deployment

## 🐛 Troubleshooting

### Dashboard won't load
```bash
# Check services
docker-compose ps

# Restart services
make restart

# Check logs
make logs-streamlit
```

### No data showing
```bash
# Run ingestion
make ingest-full

# Check status
make stats
```

### API errors
- Verify API key in `mvp/.env`
- Check rate limits (3000 requests/hour on free tier)

## 📚 Documentation

- **MVP Guide**: [mvp/README.md](mvp/README.md) - Detailed MVP documentation
- **Full Plan**: [PROJECT_PLAN.md](PROJECT_PLAN.md) - Complete architecture & roadmap
- **Alternatives**: [ALTERNATIVES.md](ALTERNATIVES.md) - Different stack options
- **Executive Summary**: [EXECUTIVE_SUMMARY.md](EXECUTIVE_SUMMARY.md) - High-level overview

## 💡 Common Commands

```bash
# Navigate to MVP
cd mvp

# Start everything
make start

# Run daily update
make ingest-incremental

# Update live scores
make ingest-live

# Show statistics
make stats

# Stop services
make stop

# View logs
make logs

# Database shell
make db-shell

# Backup database
make db-backup
```

## 🎉 Success!

Once running, you'll have:

✅ Real-time sports data dashboard
✅ Historical fixtures and results
✅ Team analysis
✅ Live scores tracking
✅ Automated data pipeline

**Enjoy analyzing football data!** ⚽📊

---

Need help? Check [mvp/README.md](mvp/README.md) or open an issue.
