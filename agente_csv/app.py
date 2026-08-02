import streamlit as st
import os
import hashlib
import json
from dotenv import load_dotenv
from modules.data_loader import processar_upload_zip
from modules.agent_core import criar_agente_pandas

# Carrega chaves de API ocultas
load_dotenv()

st.set_page_config(page_title="Agente Analista de Dados", layout="wide")
st.title("📊 Agente de Análise de Arquivos CSV")

# --- FUNÇÕES DE CACHE E HISTÓRICO ---
def obter_hash_arquivo(arquivo_bytes):
    return hashlib.md5(arquivo_bytes).hexdigest()

def carregar_cache_dicionario(hash_arquivo):
    caminho_cache = f"cache_dic_{hash_arquivo}.txt"
    if os.path.exists(caminho_cache):
        with open(caminho_cache, "r", encoding="utf-8") as f:
            return f.read()
    return None

def salvar_cache_dicionario(hash_arquivo, conteudo):
    with open(f"cache_dic_{hash_arquivo}.txt", "w", encoding="utf-8") as f:
        f.write(conteudo)

def carregar_historico_chat(hash_arquivo):
    caminho_chat = f"cache_chat_{hash_arquivo}.json"
    if os.path.exists(caminho_chat):
        with open(caminho_chat, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def salvar_historico_chat(hash_arquivo, mensagens):
    with open(f"cache_chat_{hash_arquivo}.json", "w", encoding="utf-8") as f:
        json.dump(mensagens, f, ensure_ascii=False, indent=4)

# --- GERENCIAMENTO DE ESTADO ---
if "agente" not in st.session_state:
    st.session_state.agente = None
if "mensagens" not in st.session_state:
    st.session_state.mensagens = []
if "hash_atual" not in st.session_state:
    st.session_state.hash_atual = None

# --- INTERFACE 1: Carga de Dados ---
with st.sidebar:
    st.header("1. Carga de Dados")
    arquivo_zip = st.file_uploader("Envie seu arquivo .zip com os CSVs", type="zip")
    
    if arquivo_zip is not None:
        bytes_arquivo = arquivo_zip.getvalue()
        hash_arquivo = obter_hash_arquivo(bytes_arquivo)
        
        # Se for um arquivo NOVO ou a página recarregou
        if st.session_state.hash_atual != hash_arquivo:
            st.session_state.hash_atual = hash_arquivo
            st.session_state.agente = None # Força a recriação do agente
            
            # Carrega o histórico de conversas passado (se existir)
            st.session_state.mensagens = carregar_historico_chat(hash_arquivo)

        if st.session_state.agente is None:
            with st.spinner("Processando arquivos..."):
                try:
                    dfs, dicionario = processar_upload_zip(arquivo_zip)
                    st.session_state.agente = criar_agente_pandas(dfs, dicionario)
                    
                    # Lógica de Cache do Dicionário
                    if not dicionario:
                        dicionario_em_cache = carregar_cache_dicionario(hash_arquivo)
                        if dicionario_em_cache:
                            st.session_state.dicionario_gerado = dicionario_em_cache
                            st.success("Dicionário e histórico recuperados com sucesso!")
                        else:
                            with st.spinner("Analisando colunas e gerando dicionário inicial..."):
                                prompt_perfilamento = """
                                Analise os dataframes carregados. Para cada dataframe:
                                1. Verifique as colunas (df.columns) e os tipos (df.dtypes).
                                2. Olhe as 3 primeiras linhas (df.head(3)).
                                3. Crie um dicionário de dados em Markdown.
                                """
                                resposta = st.session_state.agente.invoke({"input": prompt_perfilamento})
                                st.session_state.dicionario_gerado = resposta["output"]
                                salvar_cache_dicionario(hash_arquivo, resposta["output"])
                    else:
                        st.session_state.dicionario_gerado = dicionario
                        st.success(f"{len(dfs)} arquivo(s) carregado(s).")
                except Exception as e:
                    st.error(f"Erro ao processar: {e}")

    # Exibe o dicionário na barra lateral (fora do spinner)
    if "dicionario_gerado" in st.session_state:
        with st.expander("📚 Ver Dicionário de Dados", expanded=False):
            st.markdown(st.session_state.dicionario_gerado)


# --- INTERFACE 2: Consulta (Chat) ---
st.header("2. Consulta aos Dados")

if st.session_state.agente is None:
    st.info("Por favor, faça o upload de um arquivo .zip na barra lateral para começar.")
else:
    # 1. RENDERIZA O HISTÓRICO DE MENSAGENS E GRÁFICOS ANTIGOS
    for msg in st.session_state.mensagens:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "imagem" in msg and os.path.exists(msg["imagem"]):
                st.image(msg["imagem"])

    # 2. ENTRADA DE NOVA PERGUNTA
    pergunta = st.chat_input("Faça uma pergunta sobre seus dados...")
    
    if pergunta:
        # Registra a pergunta do usuário
        st.session_state.mensagens.append({"role": "user", "content": pergunta})
        with st.chat_message("user"):
            st.markdown(pergunta)
            
        with st.chat_message("assistant"):
            with st.spinner("Analisando os dados..."):
                try:
                    # Remove gráfico temporário velho por precaução
                    if os.path.exists("grafico_temp.png"):
                        os.remove("grafico_temp.png")
                        
                    # Consulta o agente
                    resposta = st.session_state.agente.invoke({"input": pergunta})
                    texto_resposta = resposta["output"]
                    
                    st.markdown(texto_resposta)
                    nova_mensagem = {"role": "assistant", "content": texto_resposta}
                    
                    # 3. TRATAMENTO DE GRÁFICOS INTELIGENTE
                    if os.path.exists("grafico_temp.png"):
                        # Cria um nome único baseado no hash do arquivo e na quantidade de mensagens
                        id_grafico = len(st.session_state.mensagens)
                        nome_definitivo = f"grafico_{st.session_state.hash_atual}_{id_grafico}.png"
                        
                        # Renomeia o arquivo
                        os.rename("grafico_temp.png", nome_definitivo)
                        
                        # Exibe e salva a referência
                        st.image(nome_definitivo)
                        nova_mensagem["imagem"] = nome_definitivo
                    
                    # Salva a nova mensagem na sessão e no disco (JSON)
                    st.session_state.mensagens.append(nova_mensagem)
                    salvar_historico_chat(st.session_state.hash_atual, st.session_state.mensagens)
                    
                except Exception as e:
                    st.error(f"Não foi possível processar a pergunta. Erro: {str(e)}")