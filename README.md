# 🤖 Incubation Agents

Sistema multi-agente standalone para pesquisa de mercado e incubação de produtos de consultoria em IA.

**Funciona sem IDE!** Execute via linha de comando ou interface web.

## ✨ Features

- 📊 **Market Researcher**: Análise TAM/SAM/SOM, concorrência, trends
- 👤 **ICP & Journey**: Definição de ICP, personas, jornada do cliente
- 📑 **Deck Builder**: Criação de estrutura de deck + geração de PPTX
- 🚀 **Pipeline**: Execução automática dos 3 agentes em sequência
- 🌐 **Interface Web**: UI completa com Streamlit
- 💻 **CLI**: Comandos de terminal para automação

## 🚀 Instalação

### Pré-requisitos

- Python 3.10+
- API Key da Anthropic ou OpenAI

### Opção 1: Com uv (Recomendado)

```bash
# Instalar uv se não tiver
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clonar/baixar o projeto
cd incubation-app

# Criar ambiente e instalar dependências
uv sync

# Ativar ambiente
source .venv/bin/activate  # Linux/Mac
# ou
.venv\Scripts\activate     # Windows
```

### Opção 2: Com pip

```bash
cd incubation-app

# Criar ambiente virtual
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# Instalar dependências
pip install anthropic openai streamlit python-pptx pydantic rich typer python-dotenv jinja2
```

### Configuração

```bash
# Copiar arquivo de exemplo
cp .env.example .env

# Editar com sua API key
# Linux/Mac
nano .env

# Windows
notepad .env
```

Conteúdo do `.env`:
```
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-seu-token-aqui
LLM_MODEL=claude-sonnet-4-20250514
OUTPUT_DIR=./outputs
```

## 💻 Uso via CLI

### Comandos Individuais

```bash
# Pesquisa de mercado
python main.py research --prompt "Analise mercado de AI Contact Center no Brasil" --output research.md

# Definir ICP (usa pesquisa como contexto)
python main.py icp --prompt "Defina ICP para solução CCaaS enterprise" --context

# Criar deck (usa pesquisa + ICP como contexto)
python main.py deck --prompt "Crie deck para board" --title "AI CCaaS" --pptx --author "Felipe"

# Ver status
python main.py status

# Ver configuração
python main.py config
```

### Pipeline Completo (Recomendado)

```bash
# Executa Research → ICP → Deck automaticamente
python main.py pipeline --topic "AI Contact Center" --author "Felipe" --pptx
```

### Modo Interativo

```bash
# Pesquisa interativa
python main.py research -i

# ICP interativo
python main.py icp -i

# Deck interativo
python main.py deck -i
```

### Exemplos de Uso

```bash
# Cenário 1: CCaaS com IA
python main.py pipeline -t "Contact Center as a Service com IA Generativa" --author "Felipe Santos"

# Cenário 2: Dynamics 365 Copilot
python main.py pipeline -t "Dynamics 365 Copilot para Varejo" --palette growth_green

# Cenário 3: Document Intelligence
python main.py pipeline -t "Azure AI Document Intelligence para Escritórios de Advocacia" --palette innovation_purple

# Cenário 4: Apenas pesquisa de mercado
python main.py research -p "Mercado de RPA e automação no Brasil 2024-2027"

# Cenário 5: Apenas gerar PPTX de análises existentes
python main.py deck -p "Compile as análises em deck executivo" --pptx -t "Análise Estratégica"
```

## 🌐 Uso via Interface Web

```bash
# Iniciar servidor Streamlit
streamlit run app.py

# Ou especificando porta
streamlit run app.py --server.port 8080
```

Acesse `http://localhost:8501` no navegador.

### Features da Interface Web

- ⚙️ Configuração de API Key na sidebar
- 📊 4 tabs: Research, ICP, Deck, Downloads
- 🔄 Contexto automático entre agentes
- ⬇️ Download de todos os outputs
- 🎨 Seleção de paleta de cores para PPTX

## 📁 Estrutura de Arquivos

```
incubation-app/
├── main.py              # CLI principal (Typer)
├── app.py               # Interface web (Streamlit)
├── agents.py            # Definições dos agentes
├── llm_client.py        # Cliente LLM (Anthropic/OpenAI)
├── deck_generator.py    # Gerador de PPTX
├── config.py            # Configurações
├── pyproject.toml       # Dependências
├── .env.example         # Exemplo de configuração
├── .env                 # Suas configurações (criar)
└── outputs/             # Arquivos gerados
    ├── research-output.md
    ├── icp-analysis.md
    ├── executive-deck.md
    └── *.pptx
```

## 🎨 Paletas de Cores Disponíveis

| Paleta | Descrição | Uso Recomendado |
|--------|-----------|-----------------|
| `corporate_blue` | Azul corporativo | Boards, investidores |
| `growth_green` | Verde crescimento | Startups, sustentabilidade |
| `innovation_purple` | Roxo inovação | Tech, produtos novos |

## 🔧 Configurações Avançadas

### Usar OpenAI em vez de Anthropic

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-seu-token
LLM_MODEL=gpt-4o
```

### Mudar diretório de output

```env
OUTPUT_DIR=/caminho/para/outputs
```

### Rodar em servidor (produção)

```bash
# Com Streamlit
streamlit run app.py --server.address 0.0.0.0 --server.port 80

# Ou criar serviço systemd
sudo nano /etc/systemd/system/incubation.service
```

Exemplo de service:
```ini
[Unit]
Description=Incubation Agents
After=network.target

[Service]
Type=simple
User=seu-usuario
WorkingDirectory=/caminho/para/incubation-app
ExecStart=/caminho/para/.venv/bin/streamlit run app.py --server.port 8501
Restart=always

[Install]
WantedBy=multi-user.target
```

## 📝 Outputs Gerados

### research-output.md
- Executive Summary
- Definição de Mercado
- TAM/SAM/SOM com metodologia
- Análise Competitiva
- Trends e Drivers
- Recomendações

### icp-analysis.md
- Ideal Customer Profile
- Buyer Personas (2-3)
- Customer Journey Map
- DMU e Processo de Compra
- Pain Points e Triggers

### executive-deck.md
- Estrutura slide-by-slide
- Conteúdo de cada slide
- Notas do apresentador
- Design guidelines

### *.pptx
- Apresentação PowerPoint pronta
- Design profissional
- TAM/SAM/SOM visual
- Próximos passos

## 🐛 Troubleshooting

### "API Key não configurada"
```bash
# Verificar .env
cat .env

# Ou exportar diretamente
export ANTHROPIC_API_KEY=sk-ant-xxx
```

### "Módulo não encontrado"
```bash
# Reinstalar dependências
pip install -r requirements.txt
# ou
uv sync
```

### "Erro ao gerar PPTX"
```bash
# Verificar python-pptx
pip install --upgrade python-pptx
```

## 📄 Licença

MIT License
