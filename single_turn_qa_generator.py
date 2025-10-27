import json
import pandas as pd
import logging
import os
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from agents.chunker import create_smaller_chunks
from agents.contextvalidator import validate_context
from agents.generator import generate_qa
from agents.qavalidator import validate_qa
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
def process_chunk(idx, chunk, json_file, qa_data_list, total_qa_list):
    """Process a single text chunk to generate and validate QA pairs"""
    local_qa = []
    try:
        # Validate context
        if validate_context(chunk):
            # Generate QA pairs
            qa_pairs = generate_qa(chunk)
            for qa in qa_pairs:
                question = qa['question']
                answer = qa['answer']

                # Validate QA pairs
                if validate_qa(question, answer, chunk):
                    local_qa.append({'question': question, 'answer': answer, 'context': chunk})

                    # Write to JSON file in real-time
                    with lock:
                        json.dump({'question': question, 'answer': answer, 'context': chunk}, json_file, ensure_ascii=False)
                        json_file.write('\n')

        # Update global state under lock to prevent race conditions
        with lock:
            qa_data_list.extend(local_qa)
            total_qa_list[0] += len(local_qa)

    except Exception as e:
        logging.error(f'Error processing chunk {idx}: {e}')


# Function to process all chunks concurrently
def process_all_chunks_concurrently(data, output_file_json, max_workers=8):
    """Process all text chunks concurrently using ThreadPoolExecutor"""
    qa_data = []
    total_qa = [0]  # Use list to allow modification in nested function
    tasks = []

    with open(output_file_json, 'w', encoding='utf-8') as json_file:
        # Use ThreadPoolExecutor with configurable workers
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            for idx, chunk in enumerate(data['text']):
                task = executor.submit(process_chunk, idx, chunk, json_file, qa_data, total_qa)
                tasks.append(task)

            # Use tqdm for tracking progress
            for _ in tqdm(as_completed(tasks), total=len(tasks), desc="Processing Chunks"):
                pass

    return qa_data, total_qa[0]


# Main function
def main():
    """Main function to generate QA pairs from text data"""
    parser = argparse.ArgumentParser(
        description='Generate QA pairs from text data for SFT training',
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
    output_file_csv = os.path.join(args.output_dir, f'{model_name}_{base_name}_qa.csv')
    output_file_json = os.path.join(args.output_dir, f'{model_name}_{base_name}_qa.jsonl')

    logging.info(f'Loading data from: {args.input}')

    # Load data
    try:
        data = pd.read_json(args.input, lines=True)
        logging.info(f'Loaded {len(data)} text chunks')
    except Exception as e:
        logging.error(f'Error loading input file: {e}')
        return

    logging.info('Starting QA generation...')

    # Process all chunks concurrently
    qa_data, total_qa = process_all_chunks_concurrently(data, output_file_json, args.workers)

    # Save QA pairs to CSV
    if qa_data:
        qa_df = pd.DataFrame(qa_data)
        qa_df.to_csv(output_file_csv, index=False)
        logging.info(f'Total QA pairs generated: {total_qa}')
        logging.info(f'Saved QA pairs to {output_file_csv}')
        logging.info(f'Saved QA pairs to {output_file_json}')
    else:
        logging.warning('No QA pairs were generated!')


if __name__ == '__main__':
    main()
