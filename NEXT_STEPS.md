# 🚀 Próximos Passos - SportMonks Data Analysis

## 📋 Checklist de Decisão

Antes de começar a implementação, responda estas perguntas:

### 1. Orçamento
- [ ] Qual é o orçamento mensal disponível?
  - [ ] < $50/mês → **MVP Mínimo**
  - [ ] $50-300/mês → **Open Source**
  - [ ] $300-1000/mês → **Hybrid**
  - [ ] > $1000/mês → **Stack Proposta**

### 2. Equipe
- [ ] Quantas pessoas vão trabalhar no projeto?
- [ ] Qual a expertise em cloud? (Iniciante/Intermediário/Avançado)
- [ ] Há alguém com experiência em Databricks/Snowflake?
- [ ] Há alguém com experiência em DevOps/Docker?

### 3. Objetivo
- [ ] É um MVP/POC? → Comece simples
- [ ] É um produto de longo prazo? → Stack Proposta
- [ ] É para aprendizado? → Open Source
- [ ] É enterprise? → Azure/AWS Native

### 4. Requisitos Técnicos
- [ ] Volume de dados estimado por dia: _______
- [ ] Necessidade de real-time? (Sim/Não)
- [ ] Número de usuários dos dashboards: _______
- [ ] SLA requerido: _______ % uptime

---

## 🎯 Decisão Tomada: [PREENCHER AQUI]

**Stack escolhida**: _______________________

**Justificativa**: _______________________

---

## 📅 Cronograma Sugerido

### Abordagem Recomendada: Start Small, Scale Fast

#### Semana 1-2: Quick Win (MVP)
**Objetivo**: Ter o primeiro dashboard funcionando

**Tarefas**:
```bash
✅ Dia 1-2: Setup Ambiente
- [ ] Configurar conta SportMonks API
- [ ] Configurar ambiente Python local
- [ ] Instalar PostgreSQL (local ou Docker)
- [ ] Instalar Streamlit

✅ Dia 3-4: Primeira Ingestão
- [ ] Criar script Python para fetch da API
- [ ] Testar chamadas às principais entidades (leagues, fixtures)
- [ ] Armazenar dados no PostgreSQL
- [ ] Validar qualidade dos dados

✅ Dia 5-7: Primeiro Dashboard
- [ ] Criar app Streamlit básico
- [ ] Conectar ao PostgreSQL
- [ ] Criar 2-3 visualizações simples
- [ ] Deploy local

✅ Dia 8-10: Automação Básica
- [ ] Criar cron job para ingestão diária
- [ ] Adicionar logs
- [ ] Documentar processo
- [ ] Review e ajustes
```

**Entregável**: Dashboard funcionando com dados reais

---

#### Semana 3-4: Profissionalização
**Objetivo**: Adicionar Airbyte e Airflow

**Tarefas**:
```bash
✅ Configuração Docker
- [ ] Criar docker-compose.yml
- [ ] Setup Airbyte
- [ ] Setup Airflow
- [ ] Configurar redes Docker

✅ Airbyte Setup
- [ ] Criar connector customizado SportMonks
- [ ] Configurar destination PostgreSQL
- [ ] Testar sync incremental
- [ ] Agendar syncs

✅ Airflow DAGs
- [ ] DAG de ingestão (trigger Airbyte)
- [ ] DAG de validação de dados
- [ ] DAG de transformações básicas
- [ ] Alertas por email/Slack

✅ Melhorias Dashboard
- [ ] Adicionar mais visualizações
- [ ] Melhorar UI/UX
- [ ] Adicionar filtros
- [ ] Cache de queries
```

**Entregável**: Pipeline automatizado e monitorado

---

#### Semana 5-6: Escalabilidade (Opcional)
**Objetivo**: Migrar para cloud se necessário

**Se volume cresceu OU performance é problema OU orçamento permite:**

```bash
✅ Infraestrutura Cloud
- [ ] Provisionar Databricks (Azure) via Terraform
- [ ] Provisionar Snowflake via Terraform
- [ ] Configurar ADLS Gen2
- [ ] Configurar conectividade

✅ Migração de Dados
- [ ] Migrar dados PostgreSQL → Databricks Bronze
- [ ] Implementar transformações Silver
- [ ] Implementar agregações Gold
- [ ] Migrar Gold → Snowflake

✅ Atualizar Pipeline
- [ ] Atualizar Airbyte destination (PostgreSQL → Databricks)
- [ ] Criar DAGs Databricks
- [ ] Criar DAG Snowflake load
- [ ] Atualizar Streamlit (PostgreSQL → Snowflake)

✅ Testes
- [ ] Validar integridade de dados
- [ ] Performance testing
- [ ] Load testing
- [ ] Failover testing
```

**Entregável**: Sistema escalável em produção

---

## 🛠️ Setup Inicial - Passo a Passo

### Pré-requisitos

```bash
# 1. Instalar ferramentas necessárias
- Git
- Docker & Docker Compose
- Python 3.11+
- Terraform (se for usar cloud)

# 2. Clonar repositório (se ainda não clonou)
git clone https://github.com/brconejeros/sport-monks-data-analysis.git
cd sport-monks-data-analysis

# 3. Configurar variáveis de ambiente
cp .env.example .env
# Editar .env com suas credenciais
```

### Credenciais Necessárias

#### Para MVP (Mínimo):
- [ ] **SportMonks API Key** - https://www.sportmonks.com/
- [ ] **PostgreSQL** - Usar Docker ou PostgreSQL local

#### Para Stack Completa:
- [ ] **SportMonks API Key**
- [ ] **Azure Account** - portal.azure.com
  - Subscription ID
  - Tenant ID
  - Service Principal (para Terraform)
- [ ] **Databricks** - azure.databricks.net
  - Workspace URL
  - Access Token
- [ ] **Snowflake** - snowflake.com
  - Account identifier
  - Username/Password
  - Warehouse name

---

## 📝 Opção A: Começar com MVP

### 1. Criar estrutura mínima

```bash
mkdir -p {scripts,sql,streamlit}

# Criar script de ingestão
cat > scripts/ingest_sportmonks.py << 'EOF'
import os
import requests
import pandas as pd
from sqlalchemy import create_engine
from datetime import datetime

API_KEY = os.getenv('SPORTMONKS_API_KEY')
API_URL = "https://api.sportmonks.com/v3/football"
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://user:pass@localhost:5432/sportmonks')

def fetch_fixtures():
    """Busca fixtures da API"""
    response = requests.get(
        f"{API_URL}/fixtures",
        headers={"Authorization": f"{API_KEY}"},
        params={"include": "participants,scores"}
    )
    response.raise_for_status()
    return response.json()['data']

def save_to_postgres(data, table_name):
    """Salva dados no PostgreSQL"""
    engine = create_engine(DATABASE_URL)
    df = pd.DataFrame(data)
    df['ingested_at'] = datetime.now()
    df.to_sql(table_name, engine, if_exists='append', index=False)
    print(f"✅ {len(df)} registros salvos em {table_name}")

if __name__ == "__main__":
    print("🔄 Iniciando ingestão...")
    fixtures = fetch_fixtures()
    save_to_postgres(fixtures, 'fixtures')
    print("✅ Ingestão concluída!")
EOF

# Criar dashboard Streamlit
cat > streamlit/app.py << 'EOF'
import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
import os

st.set_page_config(page_title="SportMonks Dashboard", page_icon="⚽", layout="wide")

DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://user:pass@localhost:5432/sportmonks')

@st.cache_data(ttl=300)
def load_data():
    engine = create_engine(DATABASE_URL)
    return pd.read_sql("SELECT * FROM fixtures ORDER BY ingested_at DESC LIMIT 1000", engine)

st.title("⚽ SportMonks Data Analysis")
st.markdown("Dashboard de análise de dados de futebol")

df = load_data()

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total de Partidas", len(df))
with col2:
    st.metric("Ligas", df['league_id'].nunique() if 'league_id' in df.columns else 0)
with col3:
    st.metric("Times", df['participant_id'].nunique() if 'participant_id' in df.columns else 0)

st.subheader("📊 Últimas Partidas")
st.dataframe(df.head(20))

st.subheader("📈 Distribuição por Status")
if 'status' in df.columns:
    fig = px.pie(df, names='status', title='Status das Partidas')
    st.plotly_chart(fig)
EOF
```

### 2. Executar MVP

```bash
# Criar ambiente virtual Python
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Instalar dependências
pip install requests pandas sqlalchemy psycopg2-binary streamlit plotly

# Configurar PostgreSQL (Docker)
docker run -d \
  --name sportmonks-postgres \
  -e POSTGRES_PASSWORD=mysecretpassword \
  -e POSTGRES_DB=sportmonks \
  -p 5432:5432 \
  postgres:16

# Aguardar PostgreSQL iniciar
sleep 10

# Configurar variáveis de ambiente
export SPORTMONKS_API_KEY="your_api_key_here"
export DATABASE_URL="postgresql://postgres:mysecretpassword@localhost:5432/sportmonks"

# Executar ingestão
python scripts/ingest_sportmonks.py

# Executar dashboard
cd streamlit
streamlit run app.py
```

### 3. Acessar Dashboard

Abra o browser em: http://localhost:8501

---

## 📝 Opção B: Começar com Stack Completa

### 1. Criar estrutura completa

```bash
# Executar script de setup
./scripts/setup.sh

# Ou manualmente:
mkdir -p {terraform/{modules/{databricks,snowflake},environments/{dev,prod}},docker,airflow/{dags,plugins,config},databricks/notebooks/{bronze,silver,gold},snowflake/{schemas,procedures},airbyte/{sources,destinations,connections},streamlit/{pages,components,utils},scripts,tests,docs}
```

### 2. Provisionar infraestrutura

```bash
# Configurar Terraform
cd terraform/environments/dev

# Editar terraform.tfvars com suas configurações
cat > terraform.tfvars << EOF
environment = "dev"
project_name = "sportmonks"
azure_subscription_id = "your-subscription-id"
azure_tenant_id = "your-tenant-id"
azure_location = "eastus"
databricks_sku = "standard"
snowflake_account = "your-account"
snowflake_username = "your-username"
EOF

# Inicializar Terraform
terraform init

# Validar configuração
terraform validate

# Ver plano de execução
terraform plan

# Aplicar (criar recursos)
terraform apply
```

### 3. Iniciar serviços Docker

```bash
cd docker

# Iniciar todos os serviços
docker-compose up -d

# Verificar status
docker-compose ps

# Ver logs
docker-compose logs -f airflow
```

### 4. Configurar Airbyte

```bash
# Acessar Airbyte UI
open http://localhost:8000

# Ou via linha de comando
# (script de configuração automática será criado)
```

---

## ✅ Critérios de Sucesso

### Semana 1-2 (MVP)
- [ ] Script Python puxa dados da API ✓
- [ ] Dados salvos no PostgreSQL ✓
- [ ] Dashboard Streamlit mostra dados ✓
- [ ] Processo rodando diariamente ✓

### Semana 3-4 (Automação)
- [ ] Airbyte configurado e funcionando ✓
- [ ] Airflow orquestrando pipeline ✓
- [ ] Alertas configurados ✓
- [ ] Dashboard melhorado ✓

### Semana 5-6 (Cloud)
- [ ] Databricks provisionado ✓
- [ ] Snowflake provisionado ✓
- [ ] Dados migrando Bronze → Silver → Gold ✓
- [ ] Dashboard conectado ao Snowflake ✓

---

## 🆘 Troubleshooting

### Problema: API Rate Limit
**Solução**:
```python
import time
from functools import wraps

def rate_limit(calls=3, period=1):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            time.sleep(period / calls)
            return func(*args, **kwargs)
        return wrapper
    return decorator

@rate_limit(calls=2, period=1)
def fetch_data():
    # your API call
    pass
```

### Problema: Docker Out of Memory
**Solução**:
```bash
# Aumentar memória do Docker
# Docker Desktop > Settings > Resources > Memory: 8GB+

# Ou limpar recursos não utilizados
docker system prune -a
```

### Problema: Terraform Authentication
**Solução**:
```bash
# Azure
az login
az account set --subscription "your-subscription-id"

# Criar Service Principal
az ad sp create-for-rbac --name "terraform-sp" --role="Contributor"
```

---

## 📚 Recursos Úteis

### Documentação
- [SportMonks API Docs](https://docs.sportmonks.com/football)
- [Airbyte Docs](https://docs.airbyte.com/)
- [Airflow Docs](https://airflow.apache.org/docs/)
- [Streamlit Docs](https://docs.streamlit.io/)
- [Databricks Docs](https://docs.databricks.com/)
- [Snowflake Docs](https://docs.snowflake.com/)

### Tutoriais
- [Building ETL Pipelines with Airbyte and Airflow](https://airbyte.com/tutorials/etl-pipeline-airflow)
- [Medallion Architecture Best Practices](https://www.databricks.com/glossary/medallion-architecture)
- [Snowflake Star Schema Design](https://docs.snowflake.com/en/user-guide/tables-clustering-micropartitions)

### Comunidade
- [Airbyte Slack](https://airbyte.com/community)
- [Airflow Slack](https://apache-airflow-slack.herokuapp.com/)
- [Databricks Community](https://community.databricks.com/)
- [Snowflake Community](https://community.snowflake.com/)

---

## 🎯 Próxima Ação Recomendada

### Se você está lendo isso agora:

1. **Responda o Checklist de Decisão** (topo do documento)
2. **Escolha a stack** baseado nas respostas
3. **Obtenha as credenciais necessárias** (SportMonks API Key no mínimo)
4. **Execute a Opção A (MVP)** para validar rapidamente
5. **Se MVP funciona bem**, decida se continua ou migra para Stack Completa

### Comando para começar AGORA:

```bash
# 1. Obter API Key da SportMonks
echo "🔑 Obtenha sua API key em: https://www.sportmonks.com/"

# 2. Configurar ambiente
export SPORTMONKS_API_KEY="your_key_here"

# 3. Criar script mínimo de teste
cat > test_api.py << 'EOF'
import requests
import os

api_key = os.getenv('SPORTMONKS_API_KEY')
response = requests.get(
    "https://api.sportmonks.com/v3/football/leagues",
    headers={"Authorization": api_key}
)

if response.status_code == 200:
    print("✅ API funcionando!")
    print(f"📊 {len(response.json()['data'])} ligas encontradas")
else:
    print(f"❌ Erro: {response.status_code}")
    print(response.text)
EOF

# 4. Testar
python test_api.py
```

Se o teste acima funcionar, você está pronto para começar! 🚀

---

**Dúvidas?** Consulte:
- [PROJECT_PLAN.md](PROJECT_PLAN.md) - Plano completo
- [ALTERNATIVES.md](ALTERNATIVES.md) - Comparação de stacks
- [EXECUTIVE_SUMMARY.md](EXECUTIVE_SUMMARY.md) - Resumo executivo

**Status**: ✅ Pronto para começar
**Última atualização**: 2025-11-06
