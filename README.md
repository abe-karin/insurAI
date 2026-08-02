# Agente de Análise de Arquivos CSV

Este projeto oferece uma interface em Streamlit para fazer upload de um arquivo ZIP contendo um ou mais CSVs e conversar com um agente de IA para analisar os dados em linguagem natural.

## O que o projeto faz

- Faz upload de arquivos ZIP com CSVs
- Extrai e carrega automaticamente os dados para DataFrames do pandas
- Permite fazer perguntas sobre os dados em linguagem natural
- Gera gráficos a partir das respostas, quando solicitado
- Apresenta os resultados em uma interface simples e interativa

## Estrutura do projeto

```text
InsurAi/
├── README.md
└── agente_csv/
    ├── app.py
    ├── requirements.txt
    └── modules/
        ├── __init__.py
        ├── agent_core.py
        └── data_loader.py
```

## Requisitos

- Python 3.10 ou superior
- Acesso a uma chave da OpenAI
- Ambiente Windows, Linux ou macOS com suporte ao Streamlit

## Instalação

1. Entre na pasta do projeto:

```bash
cd agente_csv
```

2. Crie e ative um ambiente virtual:

```bash
python -m venv .venv
.venv\Scripts\activate
```

3. Instale as dependências:

```bash
pip install -r requirements.txt
```

4. Crie um arquivo `.env` dentro da pasta `agente_csv` com sua chave da OpenAI:

```env
OPENAI_API_KEY=sua_chave_aqui
```

## Execução

Inicie a aplicação com:

```bash
streamlit run app.py
```

A interface deverá abrir no navegador local.

## Como usar

1. No painel lateral, envie um arquivo `.zip` contendo um ou mais arquivos CSV.
2. Aguarde o processamento dos arquivos.
3. Faça perguntas como:
   - "Qual é a média da coluna X?"
   - "Mostre um gráfico da coluna Y"
   - "Quais são os top 10 registros?"

## Fluxo interno

- O arquivo `app.py` controla a interface Streamlit
- O módulo `modules/data_loader.py` lê e converte os CSVs do ZIP em DataFrames
- O módulo `modules/agent_core.py` cria o agente que conversa com os dados usando LangChain e OpenAI

## Observações

- O agente usa o modelo `gpt-4o-mini` por padrão
- Os gráficos gerados são salvos como `grafico_temp.png` na pasta do projeto
- As respostas são baseadas apenas nos dados carregados
- A leitura de CSV assume o separador padrão por vírgula
