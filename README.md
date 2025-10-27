# SFT Dataset Generator

A comprehensive pipeline for generating high-quality Supervised Fine-Tuning (SFT) training data from raw text. This tool automatically generates question-answer pairs, multi-turn conversations, and preference data (ORPO/DPO) for training large language models.

## Features

- **QA Pair Generation**: Generate diverse question-answer pairs from text chunks
- **Multi-turn Conversations**: Create natural multi-turn dialogues for conversational AI training
- **ORPO/DPO Data**: Generate preference data with chosen/rejected responses for alignment training
- **Context Validation**: Automatically filter irrelevant or low-quality content
- **QA Validation**: Verify generated QA pairs for accuracy and relevance
- **Concurrent Processing**: Fast parallel processing with configurable workers
- **Flexible Input/Output**: Support for JSONL format with customizable paths
- **Unified CLI Interface**: Single entry point for all generation modes

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure your LLM API
cp .env.example .env
# Edit .env with your API credentials

# 3. Generate QA pairs
python generate_dataset.py --mode qa --input your_data.jsonl --output ./output

# 4. Or generate multi-turn conversations
python generate_dataset.py --mode multi-turn --input your_data.jsonl --output ./output
```

## Architecture

The pipeline consists of several specialized agents:

1. **Context Validator**: Filters out irrelevant content (HTML, links, low-quality text)
2. **QA Generator**: Creates diverse question-answer pairs from validated text
3. **QA Validator**: Ensures generated QA pairs are accurate and relevant
4. **Multi-turn Generator**: Produces natural conversational exchanges
5. **RLHF Generators**: Create preference data for reinforcement learning
   - Incorrect facts generator
   - Irrelevant content generator
   - Offensive tone generator
   - Incomplete response generator
   - Overconfident response generator

## Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd dataset-augmenter
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up your environment:
```bash
cp .env.example .env
# Edit .env with your LLM API credentials
```

## Configuration

### Environment Variables

Edit `.env` file with your LLM API configuration:

```bash
# OpenAI-compatible API (vLLM, Text Generation Inference, etc.)
LLM_MODEL_NAME=your-model-name
LLM_API_KEY=your-api-key
LLM_BASE_URL=http://your-server:port/v1

# Or use Azure OpenAI
# AZURE_OPENAI_API_TYPE=azure
# AZURE_OPENAI_VERSION=2023-03-15-preview
# AZURE_OPENAI_ENGINE=gpt-4o
# AZURE_OPENAI_BASE_URL=your-azure-endpoint
# AZURE_OPENAI_API_KEY=your-azure-key
```

### Agent Configuration

The `config.yaml` file contains system prompts and settings for all agents. You can:
- Enable/disable specific agents by setting `state: True/False`
- Customize system prompts for different use cases
- Adjust generation parameters

## Usage

### Unified Interface (Recommended)

The easiest way to use this tool is through the unified entry point:

```bash
# Generate QA pairs
python generate_dataset.py --mode qa --input data.jsonl --output ./output

# Generate multi-turn conversations
python generate_dataset.py --mode multi-turn --input data.jsonl --output ./output

# Generate ORPO preference data
python generate_dataset.py --mode orpo --input data.jsonl --output ./output

# Generate single-turn ORPO data
python generate_dataset.py --mode orpo-single --input data.jsonl --output ./output
```

**Common Arguments:**
- `--mode`: Type of data to generate (`qa`, `multi-turn`, `orpo`, `orpo-single`)
- `-i, --input`: Path to input JSONL file (required)
- `-o, --output`: Output directory (default: `./output`)
- `-w, --workers`: Number of concurrent workers (default: 8)
- `--output-name`: Custom base name for output files

**Input Format:**
Your input JSONL file should contain a `text` field:
```json
{"text": "Your text content here..."}
{"text": "Another text chunk..."}
```

### Direct Pipeline Scripts

You can also run individual pipeline scripts directly:

```bash
# QA pairs
python main.py -i input.jsonl -o ./output -w 8

# Multi-turn conversations
python multi_turn.py -i input.jsonl -o ./output -w 8

# ORPO data
python orpo_data.py -i input.jsonl -o ./output
python single_turn_orpo_data.py -i input.jsonl -o ./output
```

## Data Pipeline

The complete pipeline works as follows:

```
Raw Text (JSONL)
    ↓
Context Validation (filters low-quality content)
    ↓
QA Generation (creates question-answer pairs)
    ↓
QA Validation (verifies accuracy)
    ↓
Output (JSONL/CSV)
```

For multi-turn conversations:

```
Raw Text (JSONL)
    ↓
Multi-turn Generator (creates conversational exchanges)
    ↓
Output (JSONL)
```

## Output Formats

### QA Pairs
```json
{
  "question": "What is the purpose of this feature?",
  "answer": "This feature enables...",
  "context": "Original text chunk..."
}
```

### Multi-turn Conversations
```json
{
  "context": "Original text...",
  "conversation": [
    {"question": "Tell me about...", "answer": "This is..."},
    {"question": "How does it work?", "answer": "It works by..."}
  ]
}
```

### ORPO/DPO Data
```json
{
  "prompt": "Question here",
  "chosen": "High-quality response",
  "rejected": "Lower-quality response"
}
```

## Customization

### Adding New Agents

1. Create a new file in `agents/` directory
2. Define Pydantic models for input/output
3. Add agent configuration to `config.yaml`
4. Import and use in your pipeline script

### Modifying System Prompts

Edit `config.yaml` to customize how agents process data:

```yaml
agents:
  generator:
    state: True
    system_prompt: |
      Your custom prompt here...
```

## Project Structure

```
dataset-augmenter/
├── agents/
│   ├── chunker.py              # Text chunking agent
│   ├── contextvalidator.py     # Content validation
│   ├── generator.py             # QA pair generation
│   ├── qavalidator.py          # QA validation
│   ├── multiturngenerator.py   # Multi-turn conversations
│   ├── orpo_generator.py       # ORPO data generation
│   └── preference_data.py      # Preference pair creation
├── utils/
│   └── utils.py                # Utility functions
├── main.py                     # QA generation pipeline
├── multi_turn.py               # Multi-turn pipeline
├── orpo_data.py                # ORPO data pipeline
├── single_turn_orpo_data.py    # Single-turn ORPO
├── config.yaml                 # Agent configurations
├── requirements.txt            # Python dependencies
├── .env.example                # Environment template
└── README.md                   # This file
```

## Best Practices

1. **Start Small**: Test with a small dataset first to verify your configuration
2. **Monitor Resources**: Adjust `--workers` based on your system's capabilities
3. **Quality Over Quantity**: Use context and QA validation to maintain data quality
4. **Iterative Refinement**: Review generated data and adjust prompts as needed
5. **Backup Outputs**: Keep backups of generated datasets for reproducibility

## Troubleshooting

### Common Issues

**API Connection Errors:**
- Verify your `LLM_BASE_URL` is correct
- Check that your API server is running
- Ensure `LLM_API_KEY` is properly set

**Low-Quality Outputs:**
- Adjust system prompts in `config.yaml`
- Enable stricter validation by setting validators to `state: True`
- Review and filter input data quality

**Performance Issues:**
- Reduce `--workers` count
- Process smaller batches
- Check API rate limits

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is open-source and available under the MIT License.

## Acknowledgments

This tool is designed for researchers and developers building custom language models. The architecture supports any OpenAI-compatible API, making it flexible for various LLM deployments.

## Citation

If you use this tool in your research, please cite:

```bibtex
@software{sft_dataset_generator,
  title = {SFT Dataset Generator},
  author = {Your Name},
  year = {2025},
  url = {https://github.com/yourusername/dataset-augmenter}
}
```

## Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Check existing documentation
- Review configuration examples

---

**Note**: This tool requires access to a language model API. Ensure you comply with your LLM provider's terms of service and usage policies.
