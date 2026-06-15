#!/usr/bin/env python3
"""Chat interactivo con el sistema RAG."""

import sys
from pathlib import Path
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.core.logger import logger
from src.rag import RAGEngine


console = Console()


def print_welcome():
    """Print welcome message."""
    welcome_text = """
# 💬 Chat RAG Interactivo

Bienvenido al sistema de chat con tus documentos PDF.
Escribe 'salir' o 'exit' para terminar.
Escribe 'ayuda' o 'help' para ver comandos disponibles.
    """
    console.print(Panel(Markdown(welcome_text), title="Local LLM RAG", border_style="cyan"))


def print_help():
    """Print help message."""
    table = Table(title="Comandos Disponibles")
    table.add_column("Comando", style="cyan", no_wrap=True)
    table.add_column("Descripción", style="white")
    
    table.add_row("ayuda / help", "Muestra esta ayuda")
    table.add_row("stats", "Muestra estadísticas del sistema")
    table.add_row("limpiar / clear", "Limpia la pantalla")
    table.add_row("salir / exit", "Termina el chat")
    
    console.print(table)


def print_stats(rag_engine):
    """Print system statistics."""
    try:
        stats = rag_engine.get_statistics()
        
        table = Table(title="📊 Estadísticas del Sistema")
        table.add_column("Métrica", style="cyan")
        table.add_column("Valor", style="green")
        
        table.add_row("Documentos", str(stats['database']['document_count']))
        table.add_row("Chunks totales", str(stats['database']['chunk_count']))
        table.add_row("Modelo LLM", stats['model']['name'])
        table.add_row("Top K", str(stats['configuration']['top_k']))
        table.add_row("Umbral similitud", f"{stats['configuration']['similarity_threshold']:.2f}")
        
        console.print(table)
    except Exception as e:
        console.print(f"[red]Error obteniendo estadísticas: {str(e)}[/red]")


def format_sources(sources):
    """Format sources for display."""
    if not sources:
        return ""
    
    table = Table(title="📚 Fuentes Consultadas", show_header=True)
    table.add_column("Documento", style="cyan")
    table.add_column("Relevancia", style="green")
    table.add_column("Fragmento", style="dim")
    
    for source in sources[:3]:  # Show top 3 sources
        table.add_row(
            source['filename'],
            f"{source['score']*100:.1f}%",
            source['content_preview'][:100] + "..."
        )
    
    return table


def main():
    """Main chat loop."""
    print_welcome()
    
    # Initialize RAG engine
    console.print("[yellow]Inicializando sistema RAG...[/yellow]")
    try:
        rag_engine = RAGEngine()
        console.print("[green]✓ Sistema listo[/green]\n")
    except Exception as e:
        console.print(f"[red]Error inicializando sistema: {str(e)}[/red]")
        return
    
    # Chat loop
    while True:
        try:
            # Get user input
            question = Prompt.ask("\n[bold cyan]Tú[/bold cyan]")
            
            # Handle commands
            if question.lower() in ['salir', 'exit', 'quit']:
                console.print("\n[yellow]¡Hasta luego! 👋[/yellow]")
                break
            elif question.lower() in ['ayuda', 'help']:
                print_help()
                continue
            elif question.lower() == 'stats':
                print_stats(rag_engine)
                continue
            elif question.lower() in ['limpiar', 'clear']:
                console.clear()
                print_welcome()
                continue
            
            # Process query
            console.print("\n[yellow]🤔 Pensando...[/yellow]")
            
            result = rag_engine.query(
                question=question,
                include_sources=True
            )
            
            # Clear thinking message
            console.print("\033[F\033[K", end="")  # Move up and clear line
            
            # Print response
            console.print("\n[bold green]🤖 Asistente:[/bold green]")
            console.print(Panel(
                Markdown(result['answer']),
                border_style="green",
                padding=(1, 2)
            ))
            
            # Print sources if available
            if result.get('sources'):
                console.print(format_sources(result['sources']))
            
            # Print processing time
            console.print(
                f"\n[dim]Tiempo de procesamiento: {result['processing_time']:.2f}s | "
                f"Documentos consultados: {result['documents_retrieved']}[/dim]"
            )
            
        except KeyboardInterrupt:
            console.print("\n\n[yellow]Chat interrumpido. Usa 'salir' para terminar.[/yellow]")
            continue
        except Exception as e:
            console.print(f"\n[red]Error: {str(e)}[/red]")
            logger.error(f"Error in chat: {str(e)}")


if __name__ == "__main__":
    main()










