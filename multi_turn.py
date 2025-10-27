import json
import pandas as pd
import logging
import os
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from agents.multiturngenerator import generate_multi_turn_conversation
from tqdm import tqdm
from dotenv import load_dotenv
from threading import Lock

# Load environment variables
load_dotenv('.env')
LLM_MODEL_NAME = os.environ.get('LLM_MODEL_NAME', 'default-model')

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Global state
lock = Lock()  # To prevent race conditions when updating qa_data


# Function to process each chunk
def process_chunk(idx, chunk, json_file, total_turns_list):
    """Process a single text chunk to generate multi-turn conversations"""
    try:
        # Generate multi-turn conversation from the chunk
        conversations = generate_multi_turn_conversation(chunk)

        if conversations:
            with lock:
                # Write to JSON file in real-time
                json.dump({'context': chunk, 'conversation': conversations}, json_file, ensure_ascii=False)
                json_file.write('\n')
                total_turns_list[0] += len(conversations)

    except Exception as e:
        logging.error(f"Error processing chunk {idx}: {e}")


# Function to process all chunks concurrently
def process_all_chunks_concurrently(data, output_file_json, max_workers=8):
    """Process all text chunks concurrently using ThreadPoolExecutor"""
    total_turns = [0]  # Use list to allow modification in nested function
    tasks = []

    with open(output_file_json, 'w', encoding='utf-8') as json_file:
        # Create a thread pool with configurable workers
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            for idx, chunk in enumerate(data['text']):
                task = executor.submit(process_chunk, idx, chunk, json_file, total_turns)
                tasks.append(task)

            # Use tqdm for tracking progress
            for _ in tqdm(as_completed(tasks), total=len(tasks), desc="Processing Chunks"):
                pass

    return total_turns[0]


# Main function
def main():
    """Main function to generate multi-turn conversations from text data"""
    parser = argparse.ArgumentParser(
        description='Generate multi-turn conversations from text data for SFT training',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        '-i', '--input',
        type=str,
        required=True,
        help='Path to input JSONL file with "text" field'
    )

    parser.add_argument(
        '-o', '--output-dir',
        type=str,
        default='./output',
        help='Directory to save output files (default: ./output)'
    )

    parser.add_argument(
        '-w', '--workers',
        type=int,
        default=8,
        help='Number of concurrent workers (default: 8)'
    )

    parser.add_argument(
        '--output-name',
        type=str,
        default=None,
        help='Base name for output files (default: derived from input filename)'
    )

    args = parser.parse_args()

    # Create output directory if it doesn't exist
    os.makedirs(args.output_dir, exist_ok=True)

    # Determine output file names
    if args.output_name:
        base_name = args.output_name
    else:
        base_name = os.path.splitext(os.path.basename(args.input))[0]

    model_name = LLM_MODEL_NAME.replace("/", "-")
    output_file_json = os.path.join(args.output_dir, f'{model_name}_{base_name}_multi_turn.jsonl')

    logging.info(f'Loading data from: {args.input}')

    # Load data
    try:
        data = pd.read_json(args.input, lines=True)
        logging.info(f'Loaded {len(data)} text chunks')
    except Exception as e:
        logging.error(f'Error loading input file: {e}')
        return

    logging.info('Starting multi-turn conversation generation...')

    # Process all chunks concurrently
    total_turns = process_all_chunks_concurrently(data, output_file_json, args.workers)

    logging.info(f'Total conversation turns generated: {total_turns}')
    logging.info(f'Saved to JSON: {output_file_json}')


if __name__ == '__main__':
    main()
