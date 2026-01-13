"""Interface web com Streamlit."""
import streamlit as st
from pathlib import Path
from datetime import datetime
from agents import AgentType, AGENTS, get_agent
from llm_client import LLMClient
from deck_generator import generate_deck_from_content, DeckGenerator
from config import settings

# Configuração da página
st.set_page_config(
    page_title="Incubation Agents",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS customizado
st.markdown("""
<style>
    .stApp {
        max-width: 1400px;
        margin: 0 auto;
    }
    .agent-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 12px;
        padding: 20px;
        color: white;
        margin-bottom: 16px;
    }
    .output-box {
        background: #f8f9fa;
        border-radius: 8px;
        padding: 16px;
        border: 1px solid #e9ecef;
    }
    .metric-card {
        background: white;
        border-radius: 8px;
        padding: 16px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# Inicializar estado
if "outputs" not in st.session_state:
    st.session_state.outputs = {
        "research": "",
        "icp": "",
        "deck": ""
    }
if "current_step" not in st.session_state:
    st.session_state.current_step = 0

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/artificial-intelligence.png", width=80)
    st.title("Incubation Agents")
    st.markdown("---")
    
    # Configurações
    st.subheader("⚙️ Configurações")
    
    api_key = st.text_input(
        "API Key (Anthropic)",
        type="password",
        value=settings.anthropic_api_key,
        help="Sua chave da API Anthropic"
    )
    
    model = st.selectbox(
        "Modelo",
        ["claude-sonnet-4-20250514", "claude-opus-4-20250514"],
        index=0
    )
    
    palette = st.selectbox(
        "Paleta de Cores (Deck)",
        ["corporate_blue", "growth_green", "innovation_purple"],
        format_func=lambda x: {
            "corporate_blue": "🔵 Corporate Blue",
            "growth_green": "🟢 Growth Green", 
            "innovation_purple": "🟣 Innovation Purple"
        }[x]
    )
    
    st.markdown("---")
    
    # Status
    st.subheader("📊 Status")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Research", "✅" if st.session_state.outputs["research"] else "⏳")
    with col2:
        st.metric("ICP", "✅" if st.session_state.outputs["icp"] else "⏳")
    with col3:
        st.metric("Deck", "✅" if st.session_state.outputs["deck"] else "⏳")

# Main content
st.title("🚀 AI Consulting Product Incubation")
st.markdown("Sistema multi-agente para pesquisa de mercado e incubação de produtos de consultoria em IA.")

# Tabs para cada agente
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 1. Pesquisa de Mercado",
    "👤 2. ICP & Jornada", 
    "📑 3. Deck Builder",
    "📥 4. Downloads"
])

# Tab 1: Market Research
with tab1:
    st.header("Pesquisa de Mercado")
    st.markdown("Analise TAM/SAM/SOM, concorrência, trends e oportunidades.")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        research_prompt = st.text_area(
            "Descreva o produto/mercado a pesquisar:",
            placeholder="Ex: Analise o mercado de Contact Center as a Service (CCaaS) com IA no Brasil, incluindo TAM/SAM/SOM, principais players (Genesys, NICE, Five9), trends de IA generativa e barreiras de entrada.",
            height=150,
            key="research_input"
        )
    
    with col2:
        st.markdown("**Sugestões de análise:**")
        st.markdown("""
        - TAM/SAM/SOM do mercado
        - Players principais e market share
        - Trends de adoção
        - Barreiras de entrada
        - Oportunidades identificadas
        """)
    
    if st.button("🔍 Executar Pesquisa", type="primary", key="btn_research"):
        if not api_key:
            st.error("Por favor, configure a API Key na barra lateral.")
        elif not research_prompt:
            st.warning("Por favor, descreva o mercado a pesquisar.")
        else:
            with st.spinner("Analisando mercado..."):
                try:
                    # Atualizar settings
                    settings.anthropic_api_key = api_key
                    settings.llm_model = model
                    
                    client = LLMClient()
                    agent = get_agent(AgentType.MARKET_RESEARCHER)
                    
                    response = client.chat(
                        system_prompt=agent.system_prompt,
                        user_message=research_prompt
                    )
                    
                    st.session_state.outputs["research"] = response
                    st.success("✅ Pesquisa concluída!")
                    
                except Exception as e:
                    st.error(f"Erro: {str(e)}")
    
    # Mostrar output
    if st.session_state.outputs["research"]:
        st.markdown("---")
        st.subheader("📄 Resultado da Pesquisa")
        st.markdown(st.session_state.outputs["research"])

# Tab 2: ICP & Journey
with tab2:
    st.header("ICP & Jornada do Cliente")
    st.markdown("Defina o perfil ideal de cliente, personas e jornada de compra.")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        icp_prompt = st.text_area(
            "Descreva o ICP a definir:",
            placeholder="Ex: Com base no mercado de CCaaS com IA, defina o ICP primário, 3 buyer personas (VP CX, CTO, Head de Operações), customer journey e principais pain points.",
            height=150,
            key="icp_input"
        )
        
        use_research = st.checkbox(
            "Usar pesquisa de mercado como contexto",
            value=True,
            disabled=not st.session_state.outputs["research"]
        )
    
    with col2:
        st.markdown("**Elementos do ICP:**")
        st.markdown("""
        - Firmographics (porte, vertical)
        - Technographics (stack, cloud)
        - Buyer Personas
        - Customer Journey
        - Pain Points & Triggers
        """)
    
    if st.button("👤 Definir ICP", type="primary", key="btn_icp"):
        if not api_key:
            st.error("Por favor, configure a API Key na barra lateral.")
        elif not icp_prompt:
            st.warning("Por favor, descreva o ICP a definir.")
        else:
            with st.spinner("Definindo ICP e jornada..."):
                try:
                    settings.anthropic_api_key = api_key
                    settings.llm_model = model
                    
                    client = LLMClient()
                    agent = get_agent(AgentType.ICP_JOURNEY)
                    
                    context = st.session_state.outputs["research"] if use_research else None
                    
                    response = client.chat(
                        system_prompt=agent.system_prompt,
                        user_message=icp_prompt,
                        context=context
                    )
                    
                    st.session_state.outputs["icp"] = response
                    st.success("✅ ICP definido!")
                    
                except Exception as e:
                    st.error(f"Erro: {str(e)}")
    
    if st.session_state.outputs["icp"]:
        st.markdown("---")
        st.subheader("📄 Análise de ICP")
        st.markdown(st.session_state.outputs["icp"])

# Tab 3: Deck Builder
with tab3:
    st.header("Deck Builder")
    st.markdown("Crie apresentação executiva com os insights da pesquisa.")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        deck_title = st.text_input(
            "Título da Apresentação:",
            placeholder="Ex: AI Contact Center - Oportunidade de Mercado",
            key="deck_title"
        )
        
        deck_prompt = st.text_area(
            "Instruções para o deck:",
            placeholder="Ex: Crie um deck executivo para apresentação ao board, com foco em oportunidade de investimento, 15-20 slides, incluindo executive summary, market size, ICP, estratégia e próximos passos.",
            height=150,
            key="deck_input"
        )
        
        author = st.text_input("Autor:", placeholder="Seu nome")
        
        use_all_context = st.checkbox(
            "Usar pesquisa e ICP como contexto",
            value=True,
            disabled=not (st.session_state.outputs["research"] or st.session_state.outputs["icp"])
        )
    
    with col2:
        st.markdown("**Estrutura do Deck:**")
        st.markdown("""
        - Capa
        - Executive Summary
        - Mercado (TAM/SAM/SOM)
        - Cliente Ideal
        - Solução
        - Próximos Passos
        """)
    
    col_struct, col_pptx = st.columns(2)
    
    with col_struct:
        if st.button("📝 Gerar Estrutura", type="secondary", key="btn_deck_struct"):
            if not api_key:
                st.error("Por favor, configure a API Key.")
            elif not deck_prompt:
                st.warning("Por favor, descreva o deck.")
            else:
                with st.spinner("Gerando estrutura do deck..."):
                    try:
                        settings.anthropic_api_key = api_key
                        settings.llm_model = model
                        
                        client = LLMClient()
                        agent = get_agent(AgentType.DECK_BUILDER)
                        
                        context = ""
                        if use_all_context:
                            if st.session_state.outputs["research"]:
                                context += f"## Pesquisa de Mercado\n\n{st.session_state.outputs['research']}\n\n"
                            if st.session_state.outputs["icp"]:
                                context += f"## Análise de ICP\n\n{st.session_state.outputs['icp']}\n\n"
                        
                        response = client.chat(
                            system_prompt=agent.system_prompt,
                            user_message=deck_prompt,
                            context=context if context else None
                        )
                        
                        st.session_state.outputs["deck"] = response
                        st.success("✅ Estrutura gerada!")
                        
                    except Exception as e:
                        st.error(f"Erro: {str(e)}")
    
    with col_pptx:
        if st.button("📊 Gerar PPTX", type="primary", key="btn_deck_pptx"):
            if not deck_title:
                st.warning("Por favor, informe o título.")
            else:
                with st.spinner("Gerando PowerPoint..."):
                    try:
                        output_path = generate_deck_from_content(
                            title=deck_title,
                            research_content=st.session_state.outputs["research"],
                            icp_content=st.session_state.outputs["icp"],
                            deck_structure=st.session_state.outputs["deck"],
                            palette=palette,
                            author=author
                        )
                        
                        st.success(f"✅ PPTX gerado: {output_path}")
                        
                        # Botão de download
                        with open(output_path, "rb") as f:
                            st.download_button(
                                label="⬇️ Download PPTX",
                                data=f,
                                file_name=output_path.name,
                                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
                            )
                        
                    except Exception as e:
                        st.error(f"Erro: {str(e)}")
    
    if st.session_state.outputs["deck"]:
        st.markdown("---")
        st.subheader("📄 Estrutura do Deck")
        st.markdown(st.session_state.outputs["deck"])

# Tab 4: Downloads
with tab4:
    st.header("Downloads")
    st.markdown("Baixe os outputs gerados pelos agentes.")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("📊 Pesquisa de Mercado")
        if st.session_state.outputs["research"]:
            st.download_button(
                label="⬇️ Download MD",
                data=st.session_state.outputs["research"],
                file_name="research-output.md",
                mime="text/markdown"
            )
        else:
            st.info("Execute a pesquisa primeiro.")
    
    with col2:
        st.subheader("👤 Análise de ICP")
        if st.session_state.outputs["icp"]:
            st.download_button(
                label="⬇️ Download MD",
                data=st.session_state.outputs["icp"],
                file_name="icp-analysis.md",
                mime="text/markdown"
            )
        else:
            st.info("Execute a análise de ICP primeiro.")
    
    with col3:
        st.subheader("📑 Estrutura do Deck")
        if st.session_state.outputs["deck"]:
            st.download_button(
                label="⬇️ Download MD",
                data=st.session_state.outputs["deck"],
                file_name="executive-deck.md",
                mime="text/markdown"
            )
        else:
            st.info("Gere a estrutura do deck primeiro.")
    
    st.markdown("---")
    
    # Listar arquivos na pasta output
    st.subheader("📁 Arquivos Gerados")
    
    output_files = list(settings.output_dir.glob("*"))
    if output_files:
        for f in output_files:
            col_name, col_size, col_download = st.columns([3, 1, 1])
            with col_name:
                st.text(f.name)
            with col_size:
                st.text(f"{f.stat().st_size / 1024:.1f} KB")
            with col_download:
                with open(f, "rb") as file:
                    st.download_button(
                        label="⬇️",
                        data=file,
                        file_name=f.name,
                        key=f"download_{f.name}"
                    )
    else:
        st.info("Nenhum arquivo gerado ainda.")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: #666; font-size: 12px;">
        Incubation Agents v1.0 | Powered by Claude API | 
        <a href="https://github.com" target="_blank">GitHub</a>
    </div>
    """,
    unsafe_allow_html=True
)
