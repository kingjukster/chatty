"""Basic usage examples for MC T Blacklight"""

import os
from blacklight.chatbot import BlacklightChatbot
from blacklight.config import Mode, Intensity
from blacklight.dataset import DatasetGenerator
from blacklight.evaluation import EvaluationSuite, ConfigType

# Example 1: Basic chat
def example_basic_chat():
    """Basic chat example"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Please set OPENAI_API_KEY environment variable")
        return
    
    chatbot = BlacklightChatbot(api_key=api_key)
    
    # Simple chat
    response = chatbot.chat("Talk about pressure.")
    print(f"Blacklight: {response}\n")
    
    # Change mode
    chatbot.set_mode(Mode.COACH)
    response = chatbot.chat("Improve this bar: I see everything.")
    print(f"Blacklight (Coach): {response}\n")


# Example 2: Style controls
def example_style_controls():
    """Example with style controls"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Please set OPENAI_API_KEY environment variable")
        return
    
    chatbot = BlacklightChatbot(api_key=api_key)
    
    # Set style controls
    chatbot.set_style_controls(
        intensity=Intensity.HIGH,
        rhyme_density=3,
    )
    
    chatbot.set_mode(Mode.COLLAB)
    response = chatbot.chat("Write 4 bars about surveillance.")
    print(f"Blacklight (High Intensity): {response}\n")


# Example 3: Dataset generation
def example_dataset_generation():
    """Example of generating a dataset"""
    generator = DatasetGenerator()
    
    # Add examples manually
    generator.add_chat_example(
        "Talk about pressure.",
        "Pressure don't announce itself, it compresses the silence until the walls start glowing under UV."
    )
    
    generator.add_coach_example(
        "Improve this bar: I see everything.",
        "The bar is vague and image-light. Consider replacing abstraction with optics: lenses, reflections, or exposure. Example rewrite: 'Peripheral vision catching lies before they blink.'"
    )
    
    generator.add_collab_example(
        "Write 4 bars about surveillance.",
        "Cameras blink Morse code when I move through the frame / every step timestamped, even shadows got names / lenses peel the truth till the pigments complain / what don't fluoresce under pressure get erased"
    )
    
    # Validate
    valid, invalid, invalid_examples = generator.validate_all()
    print(f"Valid: {valid}, Invalid: {invalid}")
    
    # Get statistics
    stats = generator.get_statistics()
    print(f"Statistics: {stats}")
    
    # Save
    from blacklight.config import DATASETS_DIR
    output_path = DATASETS_DIR / "example_dataset.jsonl"
    count = generator.save_to_file(output_path)
    print(f"Saved {count} examples to {output_path}")


# Example 4: Evaluation
def example_evaluation():
    """Example of running evaluation"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Please set OPENAI_API_KEY environment variable")
        return
    
    chatbot = BlacklightChatbot(api_key=api_key)
    suite = EvaluationSuite(chatbot)
    
    # Run evaluation
    results = suite.run_canon_suite(ConfigType.SYSTEM_PROMPT_ONLY)
    
    # Get summary
    summary = suite.calculate_summary()
    print(f"Evaluation Summary:")
    print(f"Overall Average: {summary['overall_average']:.2f}")
    print(f"Passes Threshold: {summary['passes_threshold']}")
    
    # Save results
    from blacklight.config import DATA_DIR
    output_path = DATA_DIR / "evaluation_results.json"
    suite.save_results(output_path)
    print(f"Results saved to {output_path}")


if __name__ == "__main__":
    print("MC T Blacklight - Usage Examples\n")
    print("Uncomment the example you want to run:\n")
    
    # example_basic_chat()
    # example_style_controls()
    # example_dataset_generation()
    # example_evaluation()
    
    print("See examples/basic_usage.py for code examples")

