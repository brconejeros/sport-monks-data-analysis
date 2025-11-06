# Sport Monks Data Analysis - Plano do Projeto

## 📋 Visão Geral

Projeto de engenharia de dados end-to-end para análise de dados de futebol da SportMonks API, utilizando arquitetura moderna de dados com Medallion Architecture, orquestração com Airflow e visualização com Streamlit.

## 🏗️ Arquitetura

### Diagrama de Fluxo
```
┌─────────────────┐
│ SportMonks API  │
│   (v3.0)        │
└────────┬────────┘
         │ HTTP/REST
         ▼
┌─────────────────┐
│    Airbyte      │ ◄────────────┐
│   (Extração)    │              │
└────────┬────────┘              │
         │                       │
         ▼                       │
┌─────────────────────────────┐ │
│      Databricks             │ │
│  (Azure - Delta Lake)       │ │
│                             │ │
│  ┌─────────────────────┐   │ │
│  │  Bronze Layer       │   │ │
│  │  (Dados Brutos)     │   │ │
│  └──────────┬──────────┘   │ │
│             │               │ │
│             ▼               │ │
│  ┌─────────────────────┐   │ │
│  │  Silver Layer       │   │ │
│  │  (Dados Limpos)     │   │ │
│  └──────────┬──────────┘   │ │
│             │               │ │
│             ▼               │ │
│  ┌─────────────────────┐   │ │
│  │  Gold Layer         │   │ │
│  │  (Dados Agregados)  │   │ │
│  └──────────┬──────────┘   │ │
└─────────────┼──────────────┘ │
              │                │
              ▼                │
     ┌─────────────────┐       │
     │   Snowflake     │       │
     │ (Data Warehouse)│       │
     └────────┬────────┘       │
              │                │
              ▼                │
     ┌─────────────────┐       │
     │   Streamlit     │       │
     │  (Dashboards)   │       │
     └─────────────────┘       │
                               │
     ┌─────────────────────────┤
     │   Apache Airflow        │
     │   (Orquestração)        │
     └─────────────────────────┘
```

## 📁 Estrutura de Pastas

```
sport-monks-data-analysis/
├── README.md
├── PROJECT_PLAN.md
├── .gitignore
├── .env.example
│
├── terraform/                          # Infraestrutura como Código
│   ├── README.md
│   ├── main.tf
│   ├── variables.tf
│   ├── outputs.tf
│   ├── versions.tf
│   ├── modules/
│   │   ├── databricks/                # Módulo Databricks on Azure
│   │   │   ├── main.tf
│   │   │   ├── variables.tf
│   │   │   ├── outputs.tf
│   │   │   └── workspace.tf
│   │   └── snowflake/                 # Módulo Snowflake
│   │       ├── main.tf
│   │       ├── variables.tf
│   │       ├── outputs.tf
│   │       ├── warehouse.tf
│   │       ├── database.tf
│   │       └── schemas.tf
│   └── environments/
│       ├── dev/
│       │   ├── main.tf
│       │   └── terraform.tfvars
│       └── prod/
│           ├── main.tf
│           └── terraform.tfvars
│
├── docker/                            # Containers Docker
│   ├── docker-compose.yml             # Orquestração de containers
│   ├── .env.docker
│   ├── airflow/
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   └── config/
│   │       └── airflow.cfg
│   ├── airbyte/
│   │   └── docker-compose.override.yml
│   └── streamlit/
│       ├── Dockerfile
│       └── requirements.txt
│
├── airflow/                           # Apache Airflow
│   ├── dags/
│   │   ├── sportmonks_ingestion.py    # DAG principal de ingestão
│   │   ├── databricks_processing.py   # DAG de processamento
│   │   └── snowflake_load.py          # DAG de carga no Snowflake
│   ├── plugins/
│   │   └── operators/
│   │       └── sportmonks_operator.py
│   ├── config/
│   │   └── connections.yaml
│   └── tests/
│       └── test_dags.py
│
├── databricks/                        # Notebooks e Jobs Databricks
│   ├── notebooks/
│   │   ├── bronze/
│   │   │   ├── ingest_leagues.py
│   │   │   ├── ingest_fixtures.py
│   │   │   ├── ingest_teams.py
│   │   │   ├── ingest_players.py
│   │   │   └── ingest_standings.py
│   │   ├── silver/
│   │   │   ├── clean_leagues.py
│   │   │   ├── clean_fixtures.py
│   │   │   ├── clean_teams.py
│   │   │   ├── clean_players.py
│   │   │   └── deduplicate.py
│   │   └── gold/
│   │       ├── agg_team_statistics.py
│   │       ├── agg_player_performance.py
│   │       ├── agg_league_insights.py
│   │       └── dim_date.py
│   ├── jobs/
│   │   └── job_configs.json
│   └── libs/
│       ├── utils.py
│       ├── transformations.py
│       └── validators.py
│
├── snowflake/                         # Scripts Snowflake
│   ├── schemas/
│   │   ├── staging/
│   │   │   └── create_staging_tables.sql
│   │   ├── analytics/
│   │   │   ├── dim_teams.sql
│   │   │   ├── dim_players.sql
│   │   │   ├── dim_leagues.sql
│   │   │   ├── dim_date.sql
│   │   │   ├── fact_fixtures.sql
│   │   │   └── fact_player_stats.sql
│   │   └── mart/
│   │       ├── mart_team_performance.sql
│   │       └── mart_player_rankings.sql
│   ├── stored_procedures/
│   │   └── sp_load_from_databricks.sql
│   └── tasks/
│       └── scheduled_tasks.sql
│
├── airbyte/                           # Configurações Airbyte
│   ├── sources/
│   │   └── sportmonks_config.json
│   ├── destinations/
│   │   └── databricks_config.json
│   └── connections/
│       └── sportmonks_to_databricks.json
│
├── streamlit/                         # Aplicação Streamlit
│   ├── app.py                         # App principal
│   ├── pages/
│   │   ├── 1_📊_Team_Analysis.py
│   │   ├── 2_⚽_Player_Performance.py
│   │   ├── 3_🏆_League_Insights.py
│   │   └── 4_📈_Live_Scores.py
│   ├── components/
│   │   ├── charts.py
│   │   ├── filters.py
│   │   └── metrics.py
│   ├── utils/
│   │   ├── snowflake_connector.py
│   │   └── cache.py
│   ├── config.py
│   ├── requirements.txt
│   └── .streamlit/
│       └── config.toml
│
├── scripts/                           # Scripts utilitários
│   ├── setup.sh                       # Setup inicial do projeto
│   ├── deploy.sh                      # Deploy da infraestrutura
│   ├── seed_data.py                   # Dados de exemplo/teste
│   └── validate_connections.py        # Validar conexões
│
├── tests/                             # Testes
│   ├── unit/
│   ├── integration/
│   └── e2e/
│
└── docs/                              # Documentação
    ├── ARCHITECTURE.md
    ├── API_GUIDE.md
    ├── DEPLOYMENT.md
    ├── CONTRIBUTING.md
    └── images/
        └── architecture_diagram.png
```

## 🔧 Componentes Detalhados

### 1. SportMonks API
**Entidades Principais:**
- `leagues` - Ligas de futebol (2500+)
- `fixtures` - Partidas e resultados
- `teams` - Times e informações
- `players` - Jogadores e estatísticas
- `standings` - Classificações
- `livescores` - Dados ao vivo
- `transfers` - Transferências
- `referees` - Árbitros

### 2. Airbyte (Ingestão)
- **Modo**: Docker container
- **Fonte**: Custom API Source para SportMonks
- **Destino**: Databricks Delta Lake (Bronze)
- **Frequência**: Configurável por entidade
  - Livescores: A cada 5 minutos
  - Fixtures: Diário
  - Players/Teams: Semanal
  - Leagues: Mensal

### 3. Databricks (Processamento)

#### Bronze Layer
- Dados brutos em formato JSON/Parquet
- Schema-on-read
- Preservação de metadados (timestamp, source, etc.)
- Particionamento por data de ingestão

#### Silver Layer
- Dados limpos e validados
- Schema bem definido
- Deduplicação
- Normalização de tipos
- Tratamento de nulos
- Validações de qualidade

#### Gold Layer
- Dados agregados e modelados
- Tabelas dimensionais e fatos
- Otimizado para análise
- KPIs pré-calculados

### 4. Snowflake (Data Warehouse)

#### Databases
- `SPORTMONKS_DEV`
- `SPORTMONKS_PROD`

#### Schemas
- `STAGING` - Dados da camada Gold do Databricks
- `ANALYTICS` - Modelo dimensional (star schema)
  - Dimensões: `DIM_TEAMS`, `DIM_PLAYERS`, `DIM_LEAGUES`, `DIM_DATE`
  - Fatos: `FACT_FIXTURES`, `FACT_PLAYER_STATS`
- `MART` - Tabelas agregadas para dashboards

### 5. Airflow (Orquestração)

#### DAGs Principais

**1. `sportmonks_ingestion_dag`**
- Trigger: Diário às 00:00 UTC
- Tasks:
  - Validar conexão API
  - Trigger Airbyte sync
  - Validar carga Bronze
  - Notificar sucesso/falha

**2. `databricks_processing_dag`**
- Trigger: Após ingestion_dag
- Tasks:
  - Bronze → Silver transformations
  - Validação de qualidade
  - Silver → Gold aggregations
  - Otimização de tabelas (OPTIMIZE/VACUUM)

**3. `snowflake_load_dag`**
- Trigger: Após processing_dag
- Tasks:
  - Load staging tables
  - Update dimensional model
  - Refresh materialized views
  - Update statistics

**4. `livescores_dag`**
- Trigger: A cada 5 minutos
- Tasks:
  - Fetch livescores
  - Update real-time tables

### 6. Streamlit (Visualização)

#### Páginas
1. **Home** - Overview e KPIs principais
2. **Team Analysis** - Análise de times
3. **Player Performance** - Performance de jogadores
4. **League Insights** - Insights de ligas
5. **Live Scores** - Placar ao vivo

#### Features
- Filtros interativos (liga, time, jogador, data)
- Gráficos dinâmicos (Plotly)
- Tabelas ordenáveis
- Export de dados (CSV/Excel)
- Refresh automático para livescores

## 🛠️ Stack Tecnológica

### Infraestrutura
- **Cloud Provider**: Azure (Databricks)
- **IaC**: Terraform
- **Container Runtime**: Docker & Docker Compose

### Data Stack
- **Ingestão**: Airbyte
- **Processing**: Databricks (PySpark, Delta Lake)
- **Storage**: Azure Data Lake Storage Gen2
- **Warehouse**: Snowflake
- **Orquestração**: Apache Airflow
- **Visualização**: Streamlit

### Linguagens
- **Python**: 3.11+
- **SQL**: Spark SQL, Snowflake SQL
- **HCL**: Terraform

### Bibliotecas Python Principais
- `pyspark` - Processamento distribuído
- `delta-spark` - Delta Lake
- `snowflake-connector-python` - Conector Snowflake
- `apache-airflow` - Orquestração
- `streamlit` - Dashboards
- `pandas` - Manipulação de dados
- `plotly` - Visualizações
- `pytest` - Testes

## 📊 Modelo de Dados

### Dimensional Model (Snowflake - Analytics Schema)

#### Dimensões

**DIM_TEAMS**
```sql
- team_id (PK)
- team_name
- short_code
- country
- founded_year
- venue_name
- venue_capacity
- valid_from
- valid_to
- is_current
```

**DIM_PLAYERS**
```sql
- player_id (PK)
- player_name
- nationality
- date_of_birth
- position
- height
- weight
- valid_from
- valid_to
- is_current
```

**DIM_LEAGUES**
```sql
- league_id (PK)
- league_name
- country
- tier
- season
- valid_from
- valid_to
- is_current
```

**DIM_DATE**
```sql
- date_id (PK)
- full_date
- year
- quarter
- month
- week
- day_of_week
- is_weekend
- season
```

#### Fatos

**FACT_FIXTURES**
```sql
- fixture_id (PK)
- date_id (FK)
- league_id (FK)
- home_team_id (FK)
- away_team_id (FK)
- home_score
- away_score
- match_status
- attendance
- referee_id
- venue_id
- created_at
```

**FACT_PLAYER_STATS**
```sql
- stat_id (PK)
- fixture_id (FK)
- player_id (FK)
- team_id (FK)
- date_id (FK)
- minutes_played
- goals
- assists
- yellow_cards
- red_cards
- shots
- shots_on_target
- passes_completed
- pass_accuracy
- created_at
```

## 🚀 Plano de Implementação

### Fase 1: Setup Inicial (Semana 1)
- [ ] Configurar repositório Git
- [ ] Estrutura de pastas
- [ ] Docker Compose para serviços locais
- [ ] Documentação básica
- [ ] .gitignore e .env.example

### Fase 2: Infraestrutura (Semana 1-2)
- [ ] Terraform: módulo Databricks
- [ ] Terraform: módulo Snowflake
- [ ] Terraform: configuração de ambientes (dev/prod)
- [ ] Scripts de deploy
- [ ] Validação de conexões

### Fase 3: Ingestão de Dados (Semana 2-3)
- [ ] Setup Airbyte (Docker)
- [ ] Configurar source SportMonks API
- [ ] Configurar destination Databricks
- [ ] Criar conexões por entidade
- [ ] Testar ingestão inicial

### Fase 4: Databricks - Bronze Layer (Semana 3)
- [ ] Configurar Delta Lake
- [ ] Notebooks de ingestão Bronze
- [ ] Schema e particionamento
- [ ] Validação de dados brutos
- [ ] Documentação de schemas

### Fase 5: Databricks - Silver Layer (Semana 4)
- [ ] Notebooks de transformação
- [ ] Limpeza e normalização
- [ ] Deduplicação
- [ ] Validações de qualidade
- [ ] Testes unitários

### Fase 6: Databricks - Gold Layer (Semana 4-5)
- [ ] Notebooks de agregação
- [ ] Cálculo de KPIs
- [ ] Modelagem dimensional
- [ ] Otimização de performance
- [ ] Documentação de métricas

### Fase 7: Snowflake (Semana 5-6)
- [ ] Criar databases e schemas
- [ ] Scripts DDL (dimensões e fatos)
- [ ] Stored procedures
- [ ] Tasks agendadas
- [ ] Views materializadas
- [ ] Testes de carga

### Fase 8: Orquestração - Airflow (Semana 6-7)
- [ ] Setup Airflow (Docker)
- [ ] DAG de ingestão
- [ ] DAG de processamento
- [ ] DAG de carga Snowflake
- [ ] DAG de livescores
- [ ] Alertas e notificações
- [ ] Testes de DAGs

### Fase 9: Visualização - Streamlit (Semana 7-8)
- [ ] Setup Streamlit (Docker)
- [ ] Página Home
- [ ] Página Team Analysis
- [ ] Página Player Performance
- [ ] Página League Insights
- [ ] Página Live Scores
- [ ] Conectores Snowflake
- [ ] Testes de UI

### Fase 10: Testes e Qualidade (Semana 8-9)
- [ ] Testes unitários
- [ ] Testes de integração
- [ ] Testes end-to-end
- [ ] Validação de dados
- [ ] Performance testing
- [ ] Documentação de testes

### Fase 11: Deployment e Monitoramento (Semana 9-10)
- [ ] CI/CD pipeline
- [ ] Deploy em produção
- [ ] Monitoramento Airflow
- [ ] Monitoramento Databricks
- [ ] Logs centralizados
- [ ] Dashboards de observabilidade

### Fase 12: Documentação e Entrega (Semana 10)
- [ ] Documentação completa
- [ ] Guias de uso
- [ ] Troubleshooting guide
- [ ] Video demo
- [ ] Apresentação final

## 💡 Sugestões e Melhorias

### Alternativas de Arquitetura

#### 1. Custo-Otimizado (Para começar)
- Substituir Databricks por **Apache Spark local** ou **DuckDB**
- Usar **PostgreSQL** ao invés de Snowflake (mais barato)
- Manter Airbyte, Airflow e Streamlit

#### 2. Serverless
- Substituir Databricks por **Azure Synapse Analytics** (serverless SQL)
- Usar **Azure Data Factory** ao invés de Airflow
- **Power BI** ao invés de Streamlit

#### 3. Open Source Completo
- **Apache Spark** (local/cluster) ao invés de Databricks
- **MinIO** para object storage
- **Trino/Presto** para query engine
- **PostgreSQL** como warehouse
- Manter Airbyte, Airflow e Streamlit

#### 4. Data Lakehouse com Iceberg
- Usar **Apache Iceberg** ao invés de Delta Lake
- Mais portabilidade entre engines
- Compatível com Spark, Trino, Flink

### Ferramentas Adicionais Sugeridas

#### Data Quality
- **Great Expectations** - Validação de dados
- **dbt** - Transformações SQL e testes
- **Monte Carlo** - Data observability

#### Monitoramento
- **Grafana** - Dashboards de métricas
- **Prometheus** - Coleta de métricas
- **ELK Stack** - Logs centralizados

#### Governança
- **Apache Atlas** - Metadata management
- **OpenMetadata** - Data catalog
- **Amundsen** - Data discovery

#### Testing
- **pytest** - Testes Python
- **pytest-spark** - Testes PySpark
- **locust** - Load testing

### Features Futuras

1. **Machine Learning**
   - Predição de resultados de partidas
   - Análise de sentiment (redes sociais)
   - Clustering de jogadores similares
   - Detecção de anomalias

2. **Real-time Analytics**
   - Kafka para streaming
   - Flink para processamento em tempo real
   - Atualização de dashboards em tempo real

3. **APIs**
   - FastAPI para expor dados
   - GraphQL endpoint
   - Webhooks para notificações

4. **Mobile**
   - Progressive Web App (PWA)
   - Notificações push

## 🔐 Segurança e Governança

### Secrets Management
- **Azure Key Vault** para secrets
- Nunca commitar credenciais
- Usar .env para desenvolvimento local

### Access Control
- RBAC no Databricks
- Role-based access no Snowflake
- IAM roles no Azure

### Data Privacy
- Mascaramento de dados sensíveis
- Compliance com LGPD/GDPR
- Auditoria de acesso

## 📈 Métricas de Sucesso

### Performance
- Latência de ingestão < 5 minutos
- Processamento batch < 30 minutos
- Query Snowflake < 3 segundos (p95)
- Dashboard load time < 2 segundos

### Qualidade
- Data quality score > 95%
- Pipeline success rate > 99%
- Zero data loss

### Custos (Mensal)
- Databricks: ~$500-1000 (depende do uso)
- Snowflake: ~$200-500 (depende do compute)
- Azure Storage: ~$50-100
- **Total estimado**: $750-1600/mês

## 📚 Recursos e Referências

### Documentação Oficial
- [SportMonks API Docs](https://docs.sportmonks.com/football)
- [Databricks Medallion Architecture](https://www.databricks.com/glossary/medallion-architecture)
- [Snowflake Best Practices](https://docs.snowflake.com/)
- [Airbyte Documentation](https://docs.airbyte.com/)
- [Airflow Documentation](https://airflow.apache.org/docs/)

### Tutoriais
- [Terraform Databricks Provider](https://registry.terraform.io/providers/databricks/databricks/latest/docs)
- [Terraform Snowflake Provider](https://registry.terraform.io/providers/Snowflake-Labs/snowflake/latest/docs)
- [Building Streamlit Apps](https://docs.streamlit.io/)

## 🤝 Contribuição

Este é um projeto em desenvolvimento ativo. Sugestões e melhorias são bem-vindas!

### Próximos Passos
1. Revisar e aprovar o plano
2. Definir prioridades
3. Começar implementação pela Fase 1
4. Iterações semanais com reviews

---

**Status**: 📝 Planejamento
**Última atualização**: 2025-11-06
**Versão**: 1.0
