# ⚽ SportMonks Data Analysis Platform

Pipeline completo de engenharia de dados para análise de dados de futebol da SportMonks API, utilizando arquitetura moderna com Medallion Architecture, Databricks, Snowflake e Streamlit.

## 🎯 Objetivo

Criar uma plataforma end-to-end de análise de dados esportivos que:
- Ingere dados de 2500+ ligas de futebol
- Processa e transforma dados usando Medallion Architecture (Bronze/Silver/Gold)
- Armazena em Data Warehouse dimensional
- Fornece dashboards interativos para análise

## 🏗️ Arquitetura

```
SportMonks API → Airbyte → Databricks (Bronze/Silver/Gold) → Snowflake → Streamlit
                                  ↑
                              Airflow (Orquestração)
```

## 🛠️ Stack Tecnológica

- **Ingestão**: Airbyte (Docker)
- **Processamento**: Databricks on Azure (PySpark, Delta Lake)
- **Warehouse**: Snowflake
- **Orquestração**: Apache Airflow (Docker)
- **Visualização**: Streamlit (Docker)
- **IaC**: Terraform
- **Containerização**: Docker & Docker Compose

## 📋 Pré-requisitos

- Docker & Docker Compose
- Terraform >= 1.5
- Python >= 3.11
- Conta Azure (para Databricks)
- Conta Snowflake
- SportMonks API Key

## 🚀 Quick Start - MVP (5 minutos)

**Comece rapidamente com o MVP!** Tenha seu dashboard funcionando em minutos.

```bash
# 1. Clone o repositório
git clone https://github.com/brconejeros/sport-monks-data-analysis.git
cd sport-monks-data-analysis

# 2. Execute o setup automático do MVP
cd mvp
./setup.sh

# 3. Acesse o dashboard
# 📊 Dashboard: http://localhost:8501
# 🗄️  pgAdmin:   http://localhost:5050
```

📖 **Veja o guia completo**: [QUICKSTART.md](QUICKSTART.md) | [mvp/README.md](mvp/README.md)

---

## 🏢 Produção - Stack Completa

Para deployment em produção com Databricks, Snowflake e Airflow:

```bash
# 1. Configure as variáveis de ambiente
cp .env.example .env
# Edite .env com suas credenciais Azure, Databricks e Snowflake

# 2. Provisione a infraestrutura
cd terraform/environments/dev
terraform init
terraform plan
terraform apply

# 3. Inicie os serviços Docker
cd ../../../docker
docker-compose up -d

# 4. Acesse os serviços
# Airflow: http://localhost:8080
# Airbyte: http://localhost:8000
# Streamlit: http://localhost:8501
```

📖 **Veja o plano completo**: [PROJECT_PLAN.md](PROJECT_PLAN.md)

## 📚 Documentação

### 🚀 Começar Agora
- **[Quick Start](QUICKSTART.md)** - ⚡ Comece em 5 minutos com o MVP
- **[MVP Guide](mvp/README.md)** - 📖 Documentação completa do MVP

### 📋 Planejamento
- [Plano Completo do Projeto](PROJECT_PLAN.md) - Arquitetura detalhada e plano de implementação (10 semanas)
- [Executive Summary](EXECUTIVE_SUMMARY.md) - Resumo executivo com diagramas
- [Alternativas](ALTERNATIVES.md) - Comparação de 6 opções de arquitetura
- [Próximos Passos](NEXT_STEPS.md) - Guia prático de implementação

### 🛠️ Implementação (Em breve)
- [Guia de Deployment](docs/DEPLOYMENT.md) - Como fazer deploy em produção
- [API Guide](docs/API_GUIDE.md) - Guia da SportMonks API
- [Arquitetura](docs/ARCHITECTURE.md) - Detalhes da arquitetura completa

## 📊 Entidades da SportMonks API

- **Leagues** - 2500+ ligas de futebol
- **Fixtures** - Partidas e resultados
- **Teams** - Times e informações
- **Players** - Jogadores e estatísticas
- **Standings** - Classificações
- **Livescores** - Dados ao vivo
- **Transfers** - Transferências
- **Referees** - Árbitros

## 🔄 Fluxo de Dados

1. **Bronze Layer**: Dados brutos da API (JSON/Parquet)
2. **Silver Layer**: Dados limpos, normalizados e deduplicados
3. **Gold Layer**: Dados agregados e modelados (star schema)
4. **Snowflake**: Data Warehouse dimensional
5. **Streamlit**: Dashboards interativos

## 🎯 Roadmap

### Fase MVP (Completo! ✅)
- [x] Planejamento e arquitetura
- [x] MVP: PostgreSQL + Python + Streamlit
- [x] Ingestão de dados via Python scripts
- [x] Dashboard interativo com 3 páginas
- [x] Docker Compose setup
- [x] Documentação completa do MVP
- [x] Scripts de setup automatizado

### Fase Produção (Próximos Passos)
- [ ] Infraestrutura Terraform (Databricks + Snowflake)
- [ ] Ingestão com Airbyte
- [ ] Processamento Databricks (Bronze/Silver/Gold)
- [ ] Carga no Snowflake
- [ ] Orquestração Airflow
- [ ] Dashboards Streamlit avançados
- [ ] Testes e CI/CD
- [ ] Deploy produção

## 📈 Status do Projeto

**Fase Atual**: ✅ MVP Completo - Pronto para uso!
**Próxima Fase**: 🚀 Produção (Databricks + Snowflake)
**Início**: Nov 2025
**Duração Estimada Total**: 10 semanas

## 🤝 Contribuindo

Contribuições são bem-vindas! Por favor, leia [CONTRIBUTING.md](docs/CONTRIBUTING.md) para detalhes.

## 📝 Licença

Este projeto está sob a licença MIT.

## 👤 Autor

**brconejeros**

---

Para mais detalhes, consulte o [PROJECT_PLAN.md](PROJECT_PLAN.md)