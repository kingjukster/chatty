"""Command-line interface for MC T Blacklight"""

import os
import sys
from pathlib import Path
from typing import Optional

try:
    from dotenv import load_dotenv
    load_dotenv()  # Load .env file if it exists
except ImportError:
    pass  # python-dotenv is optional

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.prompt import Prompt
    from rich.markdown import Markdown
    from rich.table import Table
except ImportError:
    Console = None
    Panel = None
    Prompt = None
    Markdown = None
    Table = None

from blacklight.chatbot import BlacklightChatbot
from blacklight.config import Mode, Intensity, RhymeScheme, Cleanliness, DATASETS_DIR
from blacklight.dataset import DatasetGenerator
from blacklight.evaluation import EvaluationSuite, ConfigType


def setup_console():
    """Setup rich console"""
    if Console is None:
        print("Warning: rich not installed. Install with: pip install rich")
        return None
    return Console()


def chat_mode(console: Optional[Console], chatbot: BlacklightChatbot):
    """Interactive chat mode"""
    if console:
        console.print(Panel.fit(
            "[bold cyan]MC T Blacklight[/bold cyan]\n"
            "Type your message (or 'quit' to exit, 'mode' to change mode, 'reset' to clear history)",
            title="Chat Mode"
        ))
    else:
        print("MC T Blacklight - Chat Mode")
        print("Type 'quit' to exit, 'mode' to change mode, 'reset' to clear history")
    
    while True:
        try:
            if console:
                user_input = Prompt.ask("\n[bold]You[/bold]")
            else:
                user_input = input("\nYou: ")
            
            if not user_input.strip():
                continue
            
            # Handle commands
            if user_input.lower() in ["quit", "exit", "q"]:
                break
            
            if user_input.lower() == "reset":
                chatbot.reset()
                if console:
                    console.print("[dim]Conversation history cleared.[/dim]")
                else:
                    print("Conversation history cleared.")
                continue
            
            if user_input.lower() == "mode":
                if console:
                    console.print("\n[bold]Current mode:[/bold]", chatbot.mode.value)
                    mode_choice = Prompt.ask(
                        "Change mode",
                        choices=["chat", "coach", "collab", "cancel"],
                        default="cancel"
                    )
                else:
                    print(f"\nCurrent mode: {chatbot.mode.value}")
                    mode_choice = input("Change mode (chat/coach/collab/cancel): ").lower()
                
                if mode_choice != "cancel":
                    try:
                        chatbot.set_mode(Mode(mode_choice))
                        if console:
                            console.print(f"[green]Mode changed to: {mode_choice}[/green]")
                        else:
                            print(f"Mode changed to: {mode_choice}")
                    except ValueError:
                        if console:
                            console.print("[red]Invalid mode[/red]")
                        else:
                            print("Invalid mode")
                continue
            
            # Get response
            response = chatbot.chat(user_input)
            
            if console:
                console.print(Panel(
                    Markdown(response),
                    title="[bold cyan]Blacklight[/bold cyan]",
                    border_style="cyan"
                ))
            else:
                print(f"\nBlacklight: {response}\n")
        
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            if console:
                console.print(f"[red]Error: {e}[/red]")
            else:
                print(f"Error: {e}")


def dataset_mode(args):
    """Dataset generation mode"""
    console = setup_console()
    
    generator = DatasetGenerator()
    
    if args.load:
        load_path = Path(args.load)
        try:
            generator.load_from_file(load_path)
            if console:
                console.print(f"[green]Loaded {len(generator.examples)} examples from {load_path}[/green]")
            else:
                print(f"Loaded {len(generator.examples)} examples")
        except Exception as e:
            if console:
                console.print(f"[red]Error loading file: {e}[/red]")
            else:
                print(f"Error: {e}")
            return
    
    if args.validate:
        valid, invalid, invalid_examples = generator.validate_all()
        if console:
            table = Table(title="Validation Results")
            table.add_column("Status")
            table.add_column("Count")
            table.add_row("Valid", str(valid))
            table.add_row("Invalid", str(invalid))
            console.print(table)
            
            if invalid_examples:
                console.print("\n[red]Invalid Examples:[/red]")
                for ex in invalid_examples[:5]:  # Show first 5
                    console.print(f"Errors: {', '.join(ex['errors'])}")
        else:
            print(f"Valid: {valid}, Invalid: {invalid}")
        return
    
    if args.stats:
        stats = generator.get_statistics()
        if console:
            table = Table(title="Dataset Statistics")
            for key, value in stats.items():
                table.add_row(key.replace("_", " ").title(), str(value))
            console.print(table)
        else:
            for key, value in stats.items():
                print(f"{key}: {value}")
        return
    
    # Generate dataset
    output_path = Path(args.output) if args.output else DATASETS_DIR / "dataset.jsonl"
    
    # For now, just save what we have
    if generator.examples:
        count = generator.save_to_file(output_path, deduplicate=args.deduplicate)
        if console:
            console.print(f"[green]Saved {count} examples to {output_path}[/green]")
        else:
            print(f"Saved {count} examples to {output_path}")
    else:
        if console:
            console.print("[yellow]No examples to save. Add examples programmatically or load from file.[/yellow]")
        else:
            print("No examples to save.")


def evaluate_mode(args):
    """Evaluation mode"""
    console = setup_console()
    
    # Initialize chatbot
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        if console:
            console.print("[red]OPENAI_API_KEY environment variable not set[/red]")
        else:
            print("Error: OPENAI_API_KEY not set")
        return
    
    chatbot = BlacklightChatbot(api_key=api_key, enable_rag=args.rag)
    
    # Initialize evaluation suite
    suite = EvaluationSuite(chatbot)
    
    # Determine config type
    if args.rag:
        config_type = ConfigType.WITH_RAG
    elif args.finetune:
        config_type = ConfigType.WITH_FINETUNE
    else:
        config_type = ConfigType.SYSTEM_PROMPT_ONLY
    
    if console:
        console.print(f"[bold]Running evaluation suite (Config: {config_type.value})...[/bold]")
    else:
        print(f"Running evaluation suite (Config: {config_type.value})...")
    
    # Run suite
    results = suite.run_canon_suite(config_type=config_type)
    
    # Calculate summary
    summary = suite.calculate_summary()
    
    # Display results
    if console:
        table = Table(title="Evaluation Summary")
        table.add_column("Metric")
        table.add_column("Score")
        table.add_row("Overall Average", f"{summary['overall_average']:.2f}")
        table.add_row("Persona", f"{summary['average_scores']['persona']:.2f}")
        table.add_row("Imagery", f"{summary['average_scores']['imagery']:.2f}")
        table.add_row("Craft", f"{summary['average_scores']['craft']:.2f}")
        table.add_row("Constraints", f"{summary['average_scores']['constraints']:.2f}")
        table.add_row("Passes Threshold", "✓" if summary['passes_threshold'] else "✗")
        console.print(table)
    else:
        print(f"\nEvaluation Summary:")
        print(f"Overall Average: {summary['overall_average']:.2f}")
        print(f"Persona: {summary['average_scores']['persona']:.2f}")
        print(f"Imagery: {summary['average_scores']['imagery']:.2f}")
        print(f"Craft: {summary['average_scores']['craft']:.2f}")
        print(f"Constraints: {summary['average_scores']['constraints']:.2f}")
        print(f"Passes Threshold: {summary['passes_threshold']}")
    
    # Save results
    if args.output:
        output_path = Path(args.output)
        suite.save_results(output_path)
        if console:
            console.print(f"[green]Results saved to {output_path}[/green]")
        else:
            print(f"Results saved to {output_path}")


def main():
    """Main CLI entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="MC T Blacklight — AI Persona Chatbot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # GUI command
    gui_parser = subparsers.add_parser("gui", help="Launch GUI interface")
    gui_parser.add_argument(
        "--qt",
        action="store_true",
        help="Use PySide6/Qt GUI (requires PySide6)",
    )
    
    # Chat command
    chat_parser = subparsers.add_parser("chat", help="Start interactive chat")
    chat_parser.add_argument(
        "--rag",
        action="store_true",
        help="Enable RAG retrieval",
    )
    chat_parser.add_argument(
        "--model",
        default="gpt-4",
        help="OpenAI model to use (default: gpt-4)",
    )
    chat_parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch GUI instead of CLI",
    )
    
    # Dataset command
    dataset_parser = subparsers.add_parser("dataset", help="Dataset generation utilities")
    dataset_parser.add_argument(
        "--output",
        "-o",
        help="Output file path",
    )
    dataset_parser.add_argument(
        "--load",
        "-l",
        help="Load examples from file",
    )
    dataset_parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate dataset",
    )
    dataset_parser.add_argument(
        "--stats",
        action="store_true",
        help="Show dataset statistics",
    )
    dataset_parser.add_argument(
        "--deduplicate",
        action="store_true",
        default=True,
        help="Deduplicate examples when saving",
    )
    
    # Evaluate command
    eval_parser = subparsers.add_parser("evaluate", help="Run evaluation suite")
    eval_parser.add_argument(
        "--rag",
        action="store_true",
        help="Test with RAG enabled",
    )
    eval_parser.add_argument(
        "--finetune",
        action="store_true",
        help="Test with fine-tuning (placeholder)",
    )
    eval_parser.add_argument(
        "--output",
        "-o",
        help="Save results to file",
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    console = setup_console()
    
    if args.command == "gui":
        # Launch GUI
        if args.qt:
            # PySide6/Qt GUI
            try:
                from blacklight.app_qt import main as qt_main
                qt_main()
            except ImportError as e:
                if console:
                    console.print("[red]PySide6 not installed. Install with: pip install PySide6[/red]")
                else:
                    print("Error: PySide6 not installed. Install with: pip install PySide6")
                sys.exit(1)
        else:
            # Tkinter GUI (default)
            try:
                from blacklight.gui import main as gui_main
                gui_main()
            except ImportError as e:
                if console:
                    console.print("[red]GUI requires tkinter. tkinter should be included with Python.[/red]")
                else:
                    print("Error: GUI requires tkinter")
                sys.exit(1)
    
    elif args.command == "chat":
        if args.gui:
            # Launch GUI
            try:
                from blacklight.gui import main as gui_main
                gui_main()
            except ImportError as e:
                if console:
                    console.print("[red]GUI requires tkinter. Install tkinter or use --no-gui[/red]")
                else:
                    print("Error: GUI requires tkinter")
                sys.exit(1)
        else:
            # CLI mode
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                if console:
                    console.print("[red]OPENAI_API_KEY environment variable not set[/red]")
                else:
                    print("Error: OPENAI_API_KEY not set")
                sys.exit(1)
            
            chatbot = BlacklightChatbot(
                api_key=api_key,
                model=args.model,
                enable_rag=args.rag,
            )
            chat_mode(console, chatbot)
    
    elif args.command == "dataset":
        dataset_mode(args)
    
    elif args.command == "evaluate":
        evaluate_mode(args)
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

