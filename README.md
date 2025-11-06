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

## 🚀 Quick Start

```bash
# 1. Clone o repositório
git clone https://github.com/brconejeros/sport-monks-data-analysis.git
cd sport-monks-data-analysis

# 2. Configure as variáveis de ambiente
cp .env.example .env
# Edite .env com suas credenciais

# 3. Provisione a infraestrutura
cd terraform/environments/dev
terraform init
terraform plan
terraform apply

# 4. Inicie os serviços Docker
cd ../../../docker
docker-compose up -d

# 5. Acesse os serviços
# Airflow: http://localhost:8080
# Airbyte: http://localhost:8000
# Streamlit: http://localhost:8501
```

## 📚 Documentação

- [Plano Completo do Projeto](PROJECT_PLAN.md) - Arquitetura detalhada e plano de implementação
- [Guia de Deployment](docs/DEPLOYMENT.md) - Como fazer deploy
- [API Guide](docs/API_GUIDE.md) - Guia da SportMonks API
- [Arquitetura](docs/ARCHITECTURE.md) - Detalhes da arquitetura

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

- [x] Planejamento e arquitetura
- [ ] Setup inicial e estrutura de pastas
- [ ] Infraestrutura Terraform (Databricks + Snowflake)
- [ ] Ingestão com Airbyte
- [ ] Processamento Databricks (Bronze/Silver/Gold)
- [ ] Carga no Snowflake
- [ ] Orquestração Airflow
- [ ] Dashboards Streamlit
- [ ] Testes e CI/CD
- [ ] Deploy produção

## 📈 Status do Projeto

**Fase Atual**: 📝 Planejamento
**Início**: Nov 2025
**Duração Estimada**: 10 semanas

## 🤝 Contribuindo

Contribuições são bem-vindas! Por favor, leia [CONTRIBUTING.md](docs/CONTRIBUTING.md) para detalhes.

## 📝 Licença

Este projeto está sob a licença MIT.

## 👤 Autor

**brconejeros**

---

Para mais detalhes, consulte o [PROJECT_PLAN.md](PROJECT_PLAN.md)