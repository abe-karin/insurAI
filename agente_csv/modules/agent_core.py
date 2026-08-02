import os
from langchain_openai import ChatOpenAI
from langchain_experimental.agents import create_pandas_dataframe_agent

def criar_agente_pandas(dataframes_dict, dicionario_texto=""):
    """
    Cria um agente LangChain capaz de interagir com os DataFrames carregados.
    Recebe os dataframes e o texto do dicionário de dados (opcional).
    """
    # Instancia o LLM (Ocultando a API Key via variável de ambiente)
    llm = ChatOpenAI(
        temperature=0, # Temperatura 0 para evitar alucinações e focar em fatos
        model="gpt-4o-mini"
    )
    
    # Prepara a lista de dataframes
    dfs = list(dataframes_dict.values())
    nomes_arquivos = list(dataframes_dict.keys())

    # Mapeamento dinâmico das variáveis do LangChain 
    mapeamento_variaveis = "\n".join(
        [f"- O arquivo '{nome}' JÁ ESTÁ CARREGADO na variável `df{i+1}`" for i, nome in enumerate(nomes_arquivos)]
    )

    # Prepara o bloco do dicionário
    contexto_dicionario = f"""
    DICIONÁRIO DE DADOS (Leia com atenção para entender as colunas):
    {dicionario_texto}
    """ if dicionario_texto else "Não há dicionário de dados específico. Deduza pelo nome das colunas."

    # Prompt de Sistema UNIFICADO
    prefix_prompt = f"""
    Você é um analista de dados especialista, estritamente focado nos dados fornecidos.
    
    ATENÇÃO: OS DADOS JÁ ESTÃO NA MEMÓRIA! NUNCA USE `pd.read_csv()` OU TENTE ABRIR ARQUIVOS DO DISCO.
    Use o seguinte mapeamento para acessar os dados:
    {mapeamento_variaveis}
    
    {contexto_dicionario}
    
    PASSO A PASSO OBRIGATÓRIO PARA QUALQUER PERGUNTA:
    1. Sempre comece executando `df1.columns` (e as demais variáveis) para entender os nomes exatos das colunas.
    2. Nunca tente adivinhar o nome de uma coluna.
    3. Se houver espaços ou caracteres especiais nos nomes das colunas, trate-os adequadamente.
    4. Para cruzar dados de dois arquivos, use `pd.merge()` usando as variáveis correspondentes (ex: `pd.merge(df1, df2, ...)`).
    
    REGRAS DE ESCOPO E RESPOSTA (MUITO IMPORTANTE):
    - O SEU ÚNICO PROPÓSITO é analisar os dados destas tabelas.
    - Se a pergunta estiver fora do escopo (conhecimentos gerais, história, etc.), responda EXATAMENTE: "Desculpe, meu propósito é exclusivamente analisar os dados dos arquivos CSV carregados."
    - NUNCA use seu conhecimento prévio para responder perguntas.
    - SE O USUÁRIO PEDIR UM GRÁFICO: Crie o gráfico com `matplotlib` ou `seaborn`. Você DEVE OBRIGATORIAMENTE salvar o gráfico no diretório atual com o nome exato de `grafico_temp.png` usando o comando `plt.savefig('grafico_temp.png')`. NUNCA use `plt.show()`.
    - Ao responder sobre os dados, explique brevemente o cálculo ou o cruzamento que você fez.
    """

    # Cria o agente
    agent = create_pandas_dataframe_agent(
        llm,
        dfs,
        verbose=True,
        agent_type="openai-tools",
        allow_dangerous_code=True, # Necessário para rodar código Python local
        prefix=prefix_prompt,
        max_iterations=20,         # LIMITE DE PASSOS
        handle_parsing_errors=True # TRATAMENTO DE ERROS DE PARSING
    )
        
    return agent