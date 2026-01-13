#!/usr/bin/env python3
"""Interface CLI para os agentes de incubação."""
import typer
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.markdown import Markdown
from rich.prompt import Prompt, Confirm
from rich.table import Table

from agents import AgentType, AGENTS, get_agent
from config import settings

app = typer.Typer(
    name="incubation",
    help="🤖 Sistema Multi-Agente para Incubação de Produtos de Consultoria em IA",
    add_completion=False
)
console = Console()

# Estado global para contexto entre agentes
context_store = {
    "research": "",
    "icp": "",
    "deck": ""
}

def print_banner():
    """Exibe banner da aplicação."""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║  🤖 INCUBATION AGENTS                                        ║
║  Sistema Multi-Agente para Incubação de Produtos de IA       ║
╚══════════════════════════════════════════════════════════════╝
    """
    console.print(banner, style="bold blue")

def save_output(content: str, filename: str) -> Path:
    """Salva output em arquivo."""
    output_path = settings.output_dir / filename
    output_path.write_text(content, encoding="utf-8")
    return output_path

@app.command()
def research(
    prompt: str = typer.Option(
        None, "--prompt", "-p",
        help="Prompt para pesquisa de mercado"
    ),
    output: str = typer.Option(
        "research-output.md", "--output", "-o",
        help="Nome do arquivo de saída"
    ),
    interactive: bool = typer.Option(
        False, "--interactive", "-i",
        help="Modo interativo"
    )
):
    """📊 Executa pesquisa de mercado (TAM/SAM/SOM, concorrência, trends)."""
    print_banner()
    
    from llm_client import LLMClient
    
    agent = get_agent(AgentType.MARKET_RESEARCHER)
    
    console.print(Panel(
        f"[bold]{agent.name}[/bold]\n{agent.description}",
        title="🔍 Agente Ativo",
        border_style="blue"
    ))
    
    # Obter prompt
    if not prompt:
        if interactive:
            prompt = Prompt.ask(
                "\n[bold]Descreva o mercado a pesquisar[/bold]",
                default="Analise o mercado de AI Contact Center no Brasil"
            )
        else:
            console.print("[red]Por favor, forneça um prompt com --prompt ou use --interactive[/red]")
            raise typer.Exit(1)
    
    # Executar agente
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Analisando mercado...", total=None)
        
        try:
            client = LLMClient()
            response = client.chat(
                system_prompt=agent.system_prompt,
                user_message=prompt
            )
            
            # Salvar no contexto
            context_store["research"] = response
            
            # Salvar arquivo
            output_path = save_output(response, output)
            
            progress.remove_task(task)
            
        except Exception as e:
            console.print(f"[red]Erro: {e}[/red]")
            raise typer.Exit(1)
    
    # Exibir resultado
    console.print("\n")
    console.print(Panel(
        Markdown(response[:2000] + "..." if len(response) > 2000 else response),
        title="📄 Resultado",
        border_style="green"
    ))
    
    console.print(f"\n[green]✅ Salvo em: {output_path}[/green]")

@app.command()
def icp(
    prompt: str = typer.Option(
        None, "--prompt", "-p",
        help="Prompt para definição de ICP"
    ),
    output: str = typer.Option(
        "icp-analysis.md", "--output", "-o",
        help="Nome do arquivo de saída"
    ),
    use_context: bool = typer.Option(
        True, "--context/--no-context",
        help="Usar pesquisa anterior como contexto"
    ),
    interactive: bool = typer.Option(
        False, "--interactive", "-i",
        help="Modo interativo"
    )
):
    """👤 Define ICP, personas e jornada do cliente."""
    print_banner()
    
    from llm_client import LLMClient
    
    agent = get_agent(AgentType.ICP_JOURNEY)
    
    console.print(Panel(
        f"[bold]{agent.name}[/bold]\n{agent.description}",
        title="👤 Agente Ativo",
        border_style="blue"
    ))
    
    # Verificar contexto
    context = None
    if use_context and context_store["research"]:
        console.print("[dim]Usando pesquisa de mercado como contexto[/dim]")
        context = context_store["research"]
    
    # Obter prompt
    if not prompt:
        if interactive:
            prompt = Prompt.ask(
                "\n[bold]Descreva o ICP a definir[/bold]",
                default="Defina ICP e personas para solução de AI Contact Center"
            )
        else:
            console.print("[red]Por favor, forneça um prompt com --prompt ou use --interactive[/red]")
            raise typer.Exit(1)
    
    # Executar agente
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Definindo ICP...", total=None)
        
        try:
            client = LLMClient()
            response = client.chat(
                system_prompt=agent.system_prompt,
                user_message=prompt,
                context=context
            )
            
            context_store["icp"] = response
            output_path = save_output(response, output)
            
            progress.remove_task(task)
            
        except Exception as e:
            console.print(f"[red]Erro: {e}[/red]")
            raise typer.Exit(1)
    
    console.print("\n")
    console.print(Panel(
        Markdown(response[:2000] + "..." if len(response) > 2000 else response),
        title="📄 Resultado",
        border_style="green"
    ))
    
    console.print(f"\n[green]✅ Salvo em: {output_path}[/green]")

@app.command()
def deck(
    prompt: str = typer.Option(
        None, "--prompt", "-p",
        help="Prompt para criação do deck"
    ),
    title: str = typer.Option(
        "Apresentação Executiva", "--title", "-t",
        help="Título da apresentação"
    ),
    output: str = typer.Option(
        "executive-deck.md", "--output", "-o",
        help="Nome do arquivo de saída (markdown)"
    ),
    pptx: bool = typer.Option(
        False, "--pptx",
        help="Gerar também arquivo PPTX"
    ),
    palette: str = typer.Option(
        "corporate_blue", "--palette",
        help="Paleta de cores: corporate_blue, growth_green, innovation_purple"
    ),
    author: str = typer.Option(
        "", "--author", "-a",
        help="Nome do autor"
    ),
    use_context: bool = typer.Option(
        True, "--context/--no-context",
        help="Usar análises anteriores como contexto"
    ),
    interactive: bool = typer.Option(
        False, "--interactive", "-i",
        help="Modo interativo"
    )
):
    """📑 Cria estrutura de deck executivo e gera PPTX."""
    print_banner()
    
    from llm_client import LLMClient
    from deck_generator import generate_deck_from_content
    
    agent = get_agent(AgentType.DECK_BUILDER)
    
    console.print(Panel(
        f"[bold]{agent.name}[/bold]\n{agent.description}",
        title="📑 Agente Ativo",
        border_style="blue"
    ))
    
    # Construir contexto
    context = ""
    if use_context:
        if context_store["research"]:
            context += f"## Pesquisa de Mercado\n\n{context_store['research']}\n\n"
            console.print("[dim]Usando pesquisa de mercado como contexto[/dim]")
        if context_store["icp"]:
            context += f"## Análise de ICP\n\n{context_store['icp']}\n\n"
            console.print("[dim]Usando análise de ICP como contexto[/dim]")
    
    # Obter prompt
    if not prompt:
        if interactive:
            prompt = Prompt.ask(
                "\n[bold]Descreva o deck a criar[/bold]",
                default="Crie deck executivo para board com foco em investimento"
            )
        else:
            console.print("[red]Por favor, forneça um prompt com --prompt ou use --interactive[/red]")
            raise typer.Exit(1)
    
    # Gerar estrutura
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Gerando estrutura do deck...", total=None)
        
        try:
            client = LLMClient()
            response = client.chat(
                system_prompt=agent.system_prompt,
                user_message=prompt,
                context=context if context else None
            )
            
            context_store["deck"] = response
            output_path = save_output(response, output)
            
            progress.remove_task(task)
            
        except Exception as e:
            console.print(f"[red]Erro: {e}[/red]")
            raise typer.Exit(1)
    
    console.print(f"\n[green]✅ Estrutura salva em: {output_path}[/green]")
    
    # Gerar PPTX se solicitado
    if pptx:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Gerando PPTX...", total=None)
            
            try:
                pptx_path = generate_deck_from_content(
                    title=title,
                    research_content=context_store["research"],
                    icp_content=context_store["icp"],
                    deck_structure=response,
                    palette=palette,
                    author=author
                )
                
                progress.remove_task(task)
                console.print(f"[green]✅ PPTX salvo em: {pptx_path}[/green]")
                
            except Exception as e:
                console.print(f"[red]Erro ao gerar PPTX: {e}[/red]")
    
    # Preview
    console.print("\n")
    console.print(Panel(
        Markdown(response[:1500] + "..." if len(response) > 1500 else response),
        title="📄 Preview",
        border_style="green"
    ))

@app.command()
def pipeline(
    topic: str = typer.Option(
        ..., "--topic", "-t",
        help="Tópico/produto a analisar"
    ),
    pptx: bool = typer.Option(
        True, "--pptx/--no-pptx",
        help="Gerar PPTX ao final"
    ),
    palette: str = typer.Option(
        "corporate_blue", "--palette",
        help="Paleta de cores"
    ),
    author: str = typer.Option(
        "", "--author", "-a",
        help="Nome do autor"
    )
):
    """🚀 Executa pipeline completo: Research → ICP → Deck."""
    print_banner()
    
    from llm_client import LLMClient
    from deck_generator import generate_deck_from_content
    
    console.print(Panel(
        f"[bold]Pipeline Completo[/bold]\nTópico: {topic}",
        title="🚀 Iniciando Pipeline",
        border_style="blue"
    ))
    
    client = LLMClient()
    
    # Step 1: Research
    console.print("\n[bold blue]Step 1/3: Pesquisa de Mercado[/bold blue]")
    with Progress(SpinnerColumn(), TextColumn("{task.description}"), console=console) as progress:
        task = progress.add_task("Analisando mercado...", total=None)
        
        agent = get_agent(AgentType.MARKET_RESEARCHER)
        research_response = client.chat(
            system_prompt=agent.system_prompt,
            user_message=f"Analise o mercado de {topic} no Brasil, incluindo TAM/SAM/SOM, concorrência, trends e oportunidades."
        )
        context_store["research"] = research_response
        save_output(research_response, "research-output.md")
        
        progress.remove_task(task)
    console.print("[green]✅ Pesquisa concluída[/green]")
    
    # Step 2: ICP
    console.print("\n[bold blue]Step 2/3: Definição de ICP[/bold blue]")
    with Progress(SpinnerColumn(), TextColumn("{task.description}"), console=console) as progress:
        task = progress.add_task("Definindo ICP...", total=None)
        
        agent = get_agent(AgentType.ICP_JOURNEY)
        icp_response = client.chat(
            system_prompt=agent.system_prompt,
            user_message=f"Com base na pesquisa de mercado, defina ICP, 3 buyer personas e jornada de compra para {topic}.",
            context=research_response
        )
        context_store["icp"] = icp_response
        save_output(icp_response, "icp-analysis.md")
        
        progress.remove_task(task)
    console.print("[green]✅ ICP definido[/green]")
    
    # Step 3: Deck
    console.print("\n[bold blue]Step 3/3: Criação do Deck[/bold blue]")
    with Progress(SpinnerColumn(), TextColumn("{task.description}"), console=console) as progress:
        task = progress.add_task("Gerando deck...", total=None)
        
        agent = get_agent(AgentType.DECK_BUILDER)
        deck_response = client.chat(
            system_prompt=agent.system_prompt,
            user_message=f"Crie estrutura de deck executivo para {topic}, com executive summary, market size, ICP, solução e próximos passos.",
            context=f"{research_response}\n\n{icp_response}"
        )
        context_store["deck"] = deck_response
        save_output(deck_response, "executive-deck.md")
        
        progress.remove_task(task)
    console.print("[green]✅ Deck estruturado[/green]")
    
    # Gerar PPTX
    if pptx:
        console.print("\n[bold blue]Gerando PPTX...[/bold blue]")
        try:
            pptx_path = generate_deck_from_content(
                title=topic,
                research_content=research_response,
                icp_content=icp_response,
                deck_structure=deck_response,
                palette=palette,
                author=author
            )
            console.print(f"[green]✅ PPTX: {pptx_path}[/green]")
        except Exception as e:
            console.print(f"[red]Erro ao gerar PPTX: {e}[/red]")
    
    # Summary
    console.print("\n")
    table = Table(title="📊 Pipeline Concluído")
    table.add_column("Output", style="cyan")
    table.add_column("Arquivo", style="green")
    
    table.add_row("Pesquisa de Mercado", "research-output.md")
    table.add_row("Análise de ICP", "icp-analysis.md")
    table.add_row("Estrutura do Deck", "executive-deck.md")
    if pptx:
        table.add_row("Apresentação", f"{topic.lower().replace(' ', '-')}.pptx")
    
    console.print(table)

@app.command()
def status():
    """📋 Mostra status e arquivos gerados."""
    print_banner()
    
    # Status do contexto
    table = Table(title="📊 Status dos Agentes")
    table.add_column("Agente", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Tamanho", style="yellow")
    
    for name, content in [
        ("Market Research", context_store["research"]),
        ("ICP & Journey", context_store["icp"]),
        ("Deck Builder", context_store["deck"])
    ]:
        status = "✅ Concluído" if content else "⏳ Pendente"
        size = f"{len(content)} chars" if content else "-"
        table.add_row(name, status, size)
    
    console.print(table)
    
    # Arquivos
    console.print("\n")
    files_table = Table(title="📁 Arquivos em ./outputs")
    files_table.add_column("Arquivo", style="cyan")
    files_table.add_column("Tamanho", style="green")
    
    for f in settings.output_dir.glob("*"):
        files_table.add_row(f.name, f"{f.stat().st_size / 1024:.1f} KB")
    
    console.print(files_table)

@app.command()
def config():
    """⚙️ Mostra configuração atual."""
    print_banner()
    
    table = Table(title="⚙️ Configuração")
    table.add_column("Parâmetro", style="cyan")
    table.add_column("Valor", style="green")
    
    table.add_row("Provider", settings.llm_provider)
    table.add_row("Model", settings.llm_model)
    table.add_row("Output Dir", str(settings.output_dir))
    table.add_row("Language", settings.language)
    table.add_row("API Key", "✅ Configurada" if settings.anthropic_api_key else "❌ Não configurada")
    
    console.print(table)
    
    console.print("\n[dim]Configure via arquivo .env ou variáveis de ambiente[/dim]")

if __name__ == "__main__":
    app()
