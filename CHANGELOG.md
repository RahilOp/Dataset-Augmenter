# Changelog

All notable changes to the SFT Dataset Generator project.

## [2.0.0] - 2025-10-27

### Added
- Unified CLI interface (`generate_dataset.py`) for all generation modes
- Comprehensive English documentation
- Command-line argument support for all pipelines
- `.env.example` template for easy setup
- `.gitignore` for proper version control
- `requirements.txt` with all dependencies
- Detailed README with usage examples
- Support for customizable output directories and file names
- Configurable number of concurrent workers

### Changed
- **BREAKING**: Replaced all Japanese prompts with English equivalents
- **BREAKING**: Removed domain-specific information (Otsuka Corporation references)
- Refactored `main.py` to accept CLI arguments instead of hardcoded paths
- Refactored `multi_turn.py` to accept CLI arguments
- Updated Pydantic model descriptions from Japanese to English
- Improved error handling and logging
- Made file paths configurable via command-line arguments

### Removed
- Hardcoded file paths in pipeline scripts
- Internal API keys and URLs from `.env`
- Domain-specific company information from prompts
- Japanese language comments and field descriptions

### Security
- Removed sensitive API keys and internal URLs
- Added `.env` to `.gitignore` to prevent credential leaks
- Created `.env.example` as a safe template

## [1.0.0] - Original

### Features
- QA pair generation pipeline
- Multi-turn conversation generation
- ORPO/DPO preference data generation
- Context validation
- QA validation
- Concurrent processing with ThreadPoolExecutor
