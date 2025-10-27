#!/usr/bin/env python3
"""
SFT Dataset Generator - Unified Entry Point

Generate various types of training data for supervised fine-tuning:
- QA pairs (question-answer)
- Multi-turn conversations
- ORPO/DPO preference data

Usage:
    python generate_dataset.py --mode qa --input data.jsonl --output ./output
    python generate_dataset.py --mode multi-turn --input data.jsonl --output ./output
    python generate_dataset.py --mode orpo --input data.jsonl --output ./output
"""

import argparse
import sys
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


def main():
    """Main entry point for dataset generation"""

    parser = argparse.ArgumentParser(
        description='Generate SFT training data from raw text',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate QA pairs
  python generate_dataset.py --mode qa --input data.jsonl --output ./output

  # Generate multi-turn conversations
  python generate_dataset.py --mode multi-turn --input data.jsonl --output ./output

  # Generate ORPO preference data
  python generate_dataset.py --mode orpo --input data.jsonl --output ./output

Input Format:
  Your input JSONL file should contain a 'text' field:
  {"text": "Your text content here..."}
  {"text": "Another text chunk..."}
        """
    )

    parser.add_argument(
        '--mode',
        type=str,
        required=True,
        choices=['qa', 'multi-turn', 'orpo', 'orpo-single'],
        help='Type of data to generate'
    )

    parser.add_argument(
        '-i', '--input',
        type=str,
        required=True,
        help='Path to input JSONL file with "text" field'
    )

    parser.add_argument(
        '-o', '--output',
        type=str,
        default='./output',
        help='Output directory (default: ./output)'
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
        help='Custom base name for output files (default: derived from input filename)'
    )

    args = parser.parse_args()

    # Validate input file exists
    input_path = Path(args.input)
    if not input_path.exists():
        logging.error(f"Input file not found: {args.input}")
        sys.exit(1)

    # Import and run the appropriate pipeline
    if args.mode == 'qa':
        logging.info("Starting QA pair generation pipeline...")
        from main import main as qa_main
        # Temporarily modify sys.argv to pass arguments to the subcommand
        sys.argv = [
            'main.py',
            '--input', args.input,
            '--output-dir', args.output,
            '--workers', str(args.workers)
        ]
        if args.output_name:
            sys.argv.extend(['--output-name', args.output_name])
        qa_main()

    elif args.mode == 'multi-turn':
        logging.info("Starting multi-turn conversation generation pipeline...")
        from multi_turn import main as multi_turn_main
        sys.argv = [
            'multi_turn.py',
            '--input', args.input,
            '--output-dir', args.output,
            '--workers', str(args.workers)
        ]
        if args.output_name:
            sys.argv.extend(['--output-name', args.output_name])
        multi_turn_main()

    elif args.mode == 'orpo':
        logging.info("Starting ORPO preference data generation pipeline...")
        try:
            from orpo_data import main as orpo_main
            sys.argv = [
                'orpo_data.py',
                '--input', args.input,
                '--output-dir', args.output,
                '--workers', str(args.workers)
            ]
            if args.output_name:
                sys.argv.extend(['--output-name', args.output_name])
            orpo_main()
        except ImportError:
            logging.error("ORPO data generation not available. Check orpo_data.py implementation.")
            sys.exit(1)

    elif args.mode == 'orpo-single':
        logging.info("Starting single-turn ORPO data generation pipeline...")
        try:
            from single_turn_orpo_data import main as orpo_single_main
            sys.argv = [
                'single_turn_orpo_data.py',
                '--input', args.input,
                '--output-dir', args.output,
                '--workers', str(args.workers)
            ]
            if args.output_name:
                sys.argv.extend(['--output-name', args.output_name])
            orpo_single_main()
        except ImportError:
            logging.error("Single-turn ORPO data generation not available. Check single_turn_orpo_data.py implementation.")
            sys.exit(1)

    logging.info("✅ Dataset generation complete!")


if __name__ == '__main__':
    main()
