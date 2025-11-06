# ⚽ SportMonks MVP - Quick Start Guide

Minimum Viable Product for SportMonks data analysis using Python, PostgreSQL, and Streamlit.

## 🎯 What's Included

- **PostgreSQL Database**: Stores raw and processed data
- **Python Ingestion Scripts**: Fetch data from SportMonks API
- **Streamlit Dashboard**: Interactive analytics interface
- **Docker Compose**: Easy setup and deployment

## 📋 Prerequisites

Before you start, make sure you have:

- [ ] **Docker & Docker Compose** installed
- [ ] **Python 3.11+** installed (for local development)
- [ ] **SportMonks API Key** ([Get one here](https://www.sportmonks.com/))
- [ ] **Git** installed

## 🚀 Quick Start (5 minutes)

### Step 1: Get Your API Key

1. Go to https://www.sportmonks.com/
2. Sign up for an account
3. Get your API key from the dashboard

### Step 2: Configure Environment

```bash
# Navigate to MVP directory
cd mvp

# Copy environment template
cp .env.example .env

# Edit .env and add your API key
nano .env  # or use your favorite editor

# Update this line:
SPORTMONKS_API_KEY=your_actual_api_key_here
```

### Step 3: Start Services with Docker

```bash
# Start all services (PostgreSQL + Streamlit)
docker-compose up -d

# Wait for services to be ready (30 seconds)
sleep 30

# Check status
docker-compose ps
```

You should see:
- ✅ `sportmonks-postgres` - Running on port 5432
- ✅ `sportmonks-pgadmin` - Running on port 5050
- ✅ `sportmonks-streamlit` - Running on port 8501

### Step 4: Run Initial Data Ingestion

```bash
# Install Python dependencies (if running locally)
pip install -r requirements.txt

# Run full ingestion
python scripts/ingest.py full

# This will take 2-5 minutes and fetch:
# - Leagues data
# - Fixtures (past week + next week)
# - Livescores
```

### Step 5: Access Dashboard

Open your browser and go to:
- **Dashboard**: http://localhost:8501
- **pgAdmin** (optional): http://localhost:5050

🎉 **Done!** You should see your dashboard with data!

---

## 📊 Dashboard Features

### Main Page
- Overview metrics (leagues, teams, fixtures)
- Fixtures timeline chart
- Top leagues chart
- Recent and upcoming matches

### Teams Analysis Page
- Team details and information
- Recent match history
- Performance metrics
- Win/loss statistics

### Live Scores Page
- Real-time match updates
- Today's fixtures
- Match status tracking
- Auto-refresh option

---

## 🔄 Regular Usage

### Daily Data Updates

```bash
# Run incremental ingestion (recommended daily)
python scripts/ingest.py incremental

# Or schedule with cron:
# Add to crontab: 0 0 * * * cd /path/to/mvp && python scripts/ingest.py incremental
```

### Update Live Scores

```bash
# Update livescores (recommended every 5-10 minutes during match times)
python scripts/ingest.py livescores
```

### View Statistics

```bash
# Show ingestion statistics
python scripts/ingest.py stats
```

---

## 📁 Project Structure

```
mvp/
├── docker-compose.yml          # Docker services configuration
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (create from .env.example)
│
├── sql/                        # Database schemas
│   └── init/
│       ├── 01_create_schema.sql    # Database schema
│       └── 02_create_functions.sql # SQL functions
│
├── scripts/                    # Python scripts
│   ├── sportmonks_client.py    # API client
│   ├── database.py             # Database manager
│   └── ingest.py              # Main ingestion script
│
└── streamlit/                  # Streamlit dashboard
    ├── app.py                  # Main dashboard page
    ├── pages/                  # Additional pages
    │   ├── 1_Teams_Analysis.py
    │   └── 2_Live_Scores.py
    ├── components/             # Reusable components
    │   ├── metrics.py
    │   └── charts.py
    └── utils/                  # Utility modules
        └── database_connector.py
```

---

## 🛠️ Advanced Usage

### Local Development (Without Docker)

If you want to run without Docker:

```bash
# 1. Start PostgreSQL locally or use a cloud instance
# Update .env with your local DATABASE_URL

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Initialize database
psql -U postgres -c "CREATE DATABASE sportmonks;"
psql -U sportmonks -d sportmonks -f sql/init/01_create_schema.sql
psql -U sportmonks -d sportmonks -f sql/init/02_create_functions.sql

# 5. Run ingestion
python scripts/ingest.py full

# 6. Start Streamlit
cd streamlit
streamlit run app.py
```

### Database Access

**Via pgAdmin:**
1. Open http://localhost:5050
2. Login: admin@sportmonks.local / admin123
3. Add server: postgres / sportmonks / sportmonks123

**Via psql:**
```bash
docker exec -it sportmonks-postgres psql -U sportmonks -d sportmonks
```

**Via Python:**
```python
from scripts.database import DatabaseManager

db = DatabaseManager()
stats = db.get_ingestion_stats()
print(stats)
```

### Custom Queries

```sql
-- Recent fixtures
SELECT * FROM analytics.upcoming_fixtures LIMIT 10;

-- Top scorers
SELECT * FROM analytics.top_scorers;

-- League standings
SELECT * FROM analytics.league_standings
WHERE league_name = 'Premier League';

-- Data quality
SELECT * FROM metadata.check_data_quality();
```

---

## 🐛 Troubleshooting

### Issue: "API Key Invalid"

**Solution:**
1. Check your API key in `.env`
2. Ensure no extra spaces
3. Verify key is active on SportMonks dashboard

### Issue: "Database Connection Failed"

**Solution:**
```bash
# Check if PostgreSQL is running
docker-compose ps

# Restart PostgreSQL
docker-compose restart postgres

# Check logs
docker-compose logs postgres
```

### Issue: "No Data in Dashboard"

**Solution:**
1. Run ingestion first: `python scripts/ingest.py full`
2. Check ingestion logs: `cat logs/ingestion_*.log`
3. Verify API key is working: `python scripts/sportmonks_client.py`

### Issue: "Streamlit Not Loading"

**Solution:**
```bash
# Rebuild Streamlit container
docker-compose build streamlit
docker-compose up -d streamlit

# Check logs
docker-compose logs streamlit
```

### Issue: "Rate Limit Exceeded"

**Solution:**
- SportMonks free tier: 3000 requests/hour
- Wait 1 hour or upgrade your plan
- Reduce ingestion frequency

---

## 📊 Data Model

### Raw Layer (JSONB)
- `raw.leagues` - League data as-is from API
- `raw.teams` - Team data as-is from API
- `raw.fixtures` - Fixture data as-is from API
- `raw.livescores` - Livescore snapshots

### Staging Layer (Normalized)
- `staging.leagues` - Cleaned league data
- `staging.teams` - Cleaned team data
- `staging.fixtures` - Cleaned fixture data
- `staging.player_statistics` - Player stats per match

### Analytics Layer (Aggregated)
- `analytics.team_performance` - Team metrics by season
- `analytics.player_performance` - Player metrics by season
- `analytics.latest_livescores` - Latest livescore data (view)
- `analytics.upcoming_fixtures` - Upcoming matches (view)
- `analytics.top_scorers` - Top scoring players (view)
- `analytics.league_standings` - League tables (view)

---

## 🔧 Configuration

### Environment Variables

Edit `.env` to configure:

```bash
# API Configuration
SPORTMONKS_API_KEY=your_key_here
SPORTMONKS_RATE_LIMIT=3000

# Database
DATABASE_URL=postgresql://sportmonks:sportmonks123@postgres:5432/sportmonks

# Logging
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR
```

### Docker Compose

Edit `docker-compose.yml` to change:
- Port mappings
- Resource limits
- Volume mounts

---

## 📈 Performance Tips

1. **Incremental Ingestion**: Use `incremental` mode for daily updates
2. **Cache Control**: Streamlit caches data for 5 minutes (TTL=300)
3. **Database Indexes**: Already optimized in schema
4. **Rate Limiting**: Configured to respect API limits
5. **Batch Processing**: Ingestion processes in batches

---

## 🎓 Next Steps

Once your MVP is running, you can:

1. **Add More Data**:
   - Players data
   - Standings
   - Transfer news

2. **Enhance Dashboard**:
   - Player analysis page
   - League comparison
   - Predictive analytics

3. **Scale Up**:
   - Move to cloud (see main PROJECT_PLAN.md)
   - Add Airflow for scheduling
   - Integrate dbt for transformations

4. **Automate**:
   - Set up cron jobs for ingestion
   - Configure alerts
   - Add data quality checks

---

## 🆘 Getting Help

- **Documentation**: See main [PROJECT_PLAN.md](../PROJECT_PLAN.md)
- **API Docs**: https://docs.sportmonks.com/football
- **Issues**: Check logs in `logs/` directory
- **Database**: Use pgAdmin at http://localhost:5050

---

## 📝 Commands Cheat Sheet

```bash
# Start everything
docker-compose up -d

# Stop everything
docker-compose down

# View logs
docker-compose logs -f [service_name]

# Rebuild services
docker-compose build
docker-compose up -d

# Run ingestion
python scripts/ingest.py full          # Initial full load
python scripts/ingest.py incremental   # Daily updates
python scripts/ingest.py livescores    # Live scores only
python scripts/ingest.py stats         # Show statistics

# Access database
docker exec -it sportmonks-postgres psql -U sportmonks -d sportmonks

# Restart service
docker-compose restart [service_name]

# Remove all data (careful!)
docker-compose down -v
```

---

## ✅ Success Checklist

After setup, verify:

- [ ] Docker containers are running
- [ ] Database has data: `SELECT COUNT(*) FROM staging.fixtures;`
- [ ] Dashboard loads at http://localhost:8501
- [ ] Dashboard shows metrics
- [ ] Teams page lists teams
- [ ] Live scores page accessible
- [ ] No errors in logs

---

## 🎉 You're All Set!

Your SportMonks MVP is now running!

**Access Points:**
- 📊 Dashboard: http://localhost:8501
- 🗄️ pgAdmin: http://localhost:5050
- 🐘 PostgreSQL: localhost:5432

**Recommended Schedule:**
- Daily at 00:00: `python scripts/ingest.py incremental`
- Every 10 min during matches: `python scripts/ingest.py livescores`

Happy analyzing! ⚽📊
