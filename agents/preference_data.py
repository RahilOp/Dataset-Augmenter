import os
import json
import random
import logging
from typing import Dict, List, Optional, Any

from openai import OpenAI
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from utils.utils import load_config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv(".env")

# Agent types for ORPO data generation
AGENT_TYPES = [
    "rlhf_irrelevant_content_generator",
    "rlhf_incorrect_facts_generator", 
    "rlhf_offensive_tone_generator",
    "rlhf_incomplete_response_generator",
    "rlhf_overconfident_response_generator"
]

class ORPODataGenerator:
    """Generator for ORPO (Odds Ratio Preference Optimization) training data."""
    
    def __init__(self, config_path: str = './config.yaml'):
        """Initialize the ORPO data generator.
        
        Args:
            config_path: Path to the configuration file
        """
        self.config = self._load_config(config_path)
        self.client = self._initialize_client()
        
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from file with error handling."""
        try:
            return load_config(config_path)
        except Exception as e:
            logger.error(f"Failed to load config from {config_path}: {e}")
            raise
    
    def _initialize_client(self) -> OpenAI:
        """Initialize OpenAI client with proper error handling."""
        try:
            api_key = os.environ.get('LLM_API_KEY')
            base_url = os.environ.get('LLM_BASE_URL')
            
            if not api_key:
                raise ValueError("LLM_API_KEY environment variable not set")
            if not base_url:
                raise ValueError("LLM_BASE_URL environment variable not set")
                
            return OpenAI(api_key=api_key, base_url=base_url)
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI client: {e}")
            raise
    
    def _validate_chunk(self, chunk: Dict[str, Any]) -> bool:
        """Validate input chunk structure."""
        required_fields = ['conversations', 'context']
        if not all(field in chunk for field in required_fields):
            logger.error(f"Missing required fields in chunk: {required_fields}")
            return False
            
        if not isinstance(chunk['conversations'], list) or not chunk['conversations']:
            logger.error("Conversations must be a non-empty list")
            return False
            
        for conv in chunk['conversations']:
            if not isinstance(conv, dict) or 'question' not in conv or 'answer' not in conv:
                logger.error("Each conversation must have 'question' and 'answer' fields")
                return False
                
        return True
    
    def _get_agent_prompt(self, agent_id: int, num_conversations: int) -> str:
        """Get system prompt for the specified agent."""
        try:
            # For single conversation, randomly select an agent
            if num_conversations == 1:
                agent_id = random.randint(0, len(AGENT_TYPES) - 1)
                
            agent_name = AGENT_TYPES[agent_id]
            return self.config["agents"].get(agent_name, {}).get("prompt", "Default system prompt")
        except (IndexError, KeyError) as e:
            logger.warning(f"Failed to get agent prompt for ID {agent_id}: {e}")
            return "Default system prompt"
    
    def _build_conversation_history(self, conversations: List[Dict], prefix_length: int) -> List[Dict]:
        """Build conversation history up to the specified length."""
        history = [{
            "from": "system", 
            "value": "You are a helpful AI assistant. Please answer questions in the same language as of the question."
        }]
        
        for i in range(prefix_length):
            history.extend([
                {"from": "human", "value": conversations[i]['question']},
                {"from": "gpt", "value": conversations[i]['answer']}
            ])
            
        return history
    
    def _create_prompt_messages(self, system_prompt: str, chunk: Dict, 
                              conversations: List[Dict], target_index: int) -> List[Dict]:
        """Create the prompt messages for the LLM."""
        return [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"""Now, do the task for the following:
                Context: {chunk['context']}
                {conversations}
                Question: {chunk['conversations'][target_index]['question']}
                Correct Answer: {chunk['conversations'][target_index]['answer']}
                
                Don't deviate from the instructions otherwise you will be penalized heavily."""
            }
        ]
    
    def generate_orpo_data(self, chunk: Dict[str, Any], agent_id: int) -> Optional[Dict[str, Any]]:
        """Generate ORPO training data from input chunk.
        
        Args:
            chunk: Input data containing conversations and context
            agent_id: ID of the agent to use for generation
            
        Returns:
            Dictionary containing conversations, chosen, and rejected responses
        """
        try:
            # Validate input
            if not self._validate_chunk(chunk):
                return None
                
            # Calculate target conversation index
            num_conversations = len(chunk['conversations'])
            target_index = num_conversations - agent_id - 1
            
            if target_index < 0:
                logger.warning(f"Target index {target_index} is negative, skipping")
                return None
            
            # Get system prompt
            system_prompt = self._get_agent_prompt(agent_id, num_conversations)
            
            # Build conversation history
            conversation_history = self._build_conversation_history(
                chunk['conversations'], target_index
            )
            
            # Create prompt messages
            prompt_messages = self._create_prompt_messages(
                system_prompt, chunk, conversation_history, target_index
            )
            
            # Generate response
            model_name = os.environ.get('LLM_MODEL_NAME')
            if not model_name:
                raise ValueError("LLM_MODEL_NAME environment variable not set")
                
            response = self.client.chat.completions.create(
                model=model_name,
                messages=prompt_messages,
                temperature=0
            )
            
            # Add target question to conversation history
            conversation_history.append({
                "from": "human", 
                "value": chunk['conversations'][target_index]['question']
            })
            
            # Build result
            result = {
                "conversations": conversation_history,
                "chosen": {
                    "from": "gpt", 
                    "value": chunk['conversations'][target_index]['answer']
                },
                "rejected": {
                    "from": "gpt", 
                    "value": response.choices[0].message.content
                }
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to generate ORPO data: {e}")
            return None


# Initialize global generator instance
_generator = None

def get_generator() -> ORPODataGenerator:
    """Get or create the global ORPO data generator instance."""
    global _generator
    if _generator is None:
        _generator = ORPODataGenerator()
    return _generator

def generate_orpo_data(chunk: Dict[str, Any], agent_id: int) -> Optional[Dict[str, Any]]:
    """Legacy function for backward compatibility."""
    return get_generator().generate_orpo_data(chunk, agent_id)