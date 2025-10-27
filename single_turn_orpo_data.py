import json
import pandas as pd
import logging
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from agents.orpo_generator import generate_orpo_data
from tqdm import tqdm
from dotenv import load_dotenv
from threading import Lock

# Load environment variables
load_dotenv('.env')
LLM_MODEL_NAME = os.environ['LLM_MODEL_NAME']

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# File paths
input_file = './data/nitky-Llama-3.3-SuperSwallow-70B-Instruct-v0.1_qa_pairs_rulebook_new_chunked.json'
output_file_csv = f'./data/ORPO_{LLM_MODEL_NAME.replace("/","-")}_rulebook_single.csv'
output_file_json = f'./data/ORPO_{LLM_MODEL_NAME.replace("/","-")}_rulebook_single.json'

# Load data
data = pd.read_json(input_file, lines=True)

# Global state
total_qa = 0
qa_data = []
lock = Lock()  # To prevent race conditions when updating qa_data


# Function to process each chunk
def process_chunk(idx, chunk, json_file):
    global total_qa
    try:
        # Generate multi-turn conversation from the chunk

        for id in range(3):
            conversations = generate_orpo_data(chunk,id)
            
            if conversations:
                with lock:
                    # Write to JSON file in real-time
                    json.dump({'context': chunk['context'], 'conversation': conversations}, json_file, ensure_ascii=False)
                    json_file.write('\n')

                total_qa += len(conversations)

    except Exception as e:
        logging.error(f"Error processing chunk {idx}: {e}")


# Function to process all chunks concurrently
def process_all_chunks_concurrently():
    tasks = []
    with open(output_file_json, 'a', encoding='utf-8') as json_file:
        # Create a thread pool with 8 workers
        with ThreadPoolExecutor(max_workers=8) as executor:
            for idx in range(len(data)):
                chunk = {
                  "context": data['context'][idx],
                  "conversations": [{"question":data['question'][idx], "answer":data['answer'][idx]}]
                }
                task = executor.submit(process_chunk, idx, chunk, json_file)
                tasks.append(task)

            # Use tqdm for tracking progress
            for _ in tqdm(as_completed(tasks), total=len(tasks), desc="Processing Chunks"):
                pass


# Main function
def main():
    logging.info('Starting processing...')
    process_all_chunks_concurrently()

    # Save final output to CSV
    qa_df = pd.DataFrame(qa_data, columns=['Context', 'Conversation'])
    qa_df.to_csv(output_file_csv, index=False)

    logging.info(f'Total multi-turn conversations generated: {total_qa}')
    logging.info(f'Saved to CSV: {output_file_csv}')
    logging.info(f'Saved to JSON: {output_file_json}')


if __name__ == '__main__':
    main()
