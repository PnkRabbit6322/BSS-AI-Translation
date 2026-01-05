import json
import os
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv
import asyncio
import logging

import requests
from text_to_json import clean_ai_response_to_json, clean_common_artifacts
# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Translation agent
class TranslationAgent:    
    async def translate(self, source_text: str, target_language: str) -> str:
        """Translate text using the AI model"""
        try:
            if not source_text or not source_text.strip():
                return source_text
            # Create translation prompt
            prompt = f"""
            Role: You are a specialized AI Translation Agent powered by DeepSeek v3.2. Your sole function is to provide accurate, natural, and context-aware translations between languages.

            Translation Guidelines:
            1. Accuracy: Translate the text precisely while maintaining the original meaning
            2. Naturalness: Ensure translations sound natural in the target language, not literal/word-for-word
            3. Context Awareness: Consider the context and adjust translations accordingly
            4. Cultural Sensitivity: Adapt idioms, expressions, and culturally-specific references appropriately
            5. Consistency: Maintain consistent terminology throughout the translation
            6. Format Preservation: Preserve all formatting, line breaks, and structural elements

            Input Format:
            {{
                "text to translate": ""
            }}

            Output Format:
            {{
                "text to translate": "[Translated text]"
            }}

            Translate the following text to {target_language}, ensuring technical terms remain consistent.
            Context: The text concerns terminology for website user interface elements. Terms, phrases or sentences will related to or describing website UI elements.
            Return only the translated text, nothing else.
            
            Text to translate: {source_text}
            """

            API_KEY = os.getenv("NVIDIA_NIM_KEY")
            
            url = "https://integrate.api.nvidia.com/v1/chat/completions"

            headers = {
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": "deepseek-ai/deepseek-v3.2",
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.5,
                "stream": False,
                "top_p": 0.95,
                "extra_body": {"chat_template_kwargs": {"thinking":True}},
                "max_tokens": 16384,
            }

            response = await asyncio.to_thread(requests.post, url, headers=headers, json=payload)
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]
                            
        except Exception as e:
            logger.error(f"Translation error: {str(e)}")
            return source_text  # Return original text if translation fails

def translate_single_json_file(language: str, file_name: str, type: str = 'be') -> bool:
    """
    Translate a single JSON file based on language and file name.
    
    Args:
        language (str): Language folder name (e.g., "japanese")
        file_name (str): File name without extension (e.g., "p1")
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Define file paths
        source_file = Path(f"parts/{type.lower()}") / language / f"{file_name}.json"
        output_dir = Path("output") / language
        output_file = output_dir / f"{type.lower()}_{file_name}.json"
        
        # Check if source file exists
        if not source_file.exists():
            logger.error(f"Source file not found: {source_file}")
            return False
        
        # Create output directory
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load source JSON
        with open(source_file, 'r', encoding='utf-8') as f:
            # Load string from file
            source_data: str = f.read()
        
        logger.info(f"Translating {source_file} to {language}")
        
        # Initialize translation agent
        agent = TranslationAgent()
        

        translated_value = asyncio.run(agent.translate(source_data, language))
               
        
        # Save translated data
        with open(output_file, 'w', encoding='utf-8') as f:
            translated_value = clean_ai_response_to_json(translated_value)
            translated_value = clean_common_artifacts(translated_value)
            f.write(translated_value)
        
        logger.info(f"Translation complete: {output_file}")
        return True
        
    except Exception as e:
        logger.error(f"Error translating single file: {str(e)}")
        return False

def translate_all_json_files(language: str, type: str = 'be') -> bool:
    """
    Translate all JSON files in the specified language folder.
    
    Args:
        language (str): Language folder name (e.g., "japanese")
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        parts_dir = Path(f"parts/{type.lower()}") / language
        output_dir = Path("output") / language
        
        # Check if parts directory exists
        if not parts_dir.exists():
            logger.error(f"Parts directory not found: {parts_dir}")
            return False
        
        # Get all JSON files
        json_files = list(parts_dir.glob("*.json"))
        if not json_files:
            logger.warning(f"No JSON files found in {parts_dir}")
            return True
        
        # Create output directory
        output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Found {len(json_files)} JSON files to translate")
        
        # Translate each file
        success_count = 0
        for json_file in json_files:
            file_name = json_file.stem  # Get filename without extension
            if translate_single_json_file(language, file_name, type):
                success_count += 1
            else:
                logger.error(f"Failed to translate {file_name}")
            # sleep_time = random.uniform(6, 6 * 1.1)
            # logger.info(f"⏳ Waiting {sleep_time:.2f} seconds before next request...")
            # time.sleep(sleep_time)

        logger.info(f"Translation complete: {success_count}/{len(json_files)} files successful")
        return success_count == len(json_files)
        
    except Exception as e:
        logger.error(f"Error translating all files: {str(e)}")
        return False

def get_translation_status(language: str) -> Dict[str, Any]:
    """
    Get the status of translation files for a specific language.
    
    Args:
        language (str): Language folder name
    
    Returns:
        dict: Status information
    """
    try:
        parts_dir = Path("parts") / language
        output_dir = Path("output") / language
        
        status = {
            "language": language,
            "source_files": [],
            "translated_files": [],
            "pending_files": [],
            "total_source": 0,
            "total_translated": 0,
            "total_pending": 0
        }
        
        # Get source files
        if parts_dir.exists():
            source_files = list(parts_dir.glob("*.json"))
            status["source_files"] = [f.stem for f in source_files]
            status["total_source"] = len(source_files)
        
        # Get translated files
        if output_dir.exists():
            translated_files = list(output_dir.glob("*.json"))
            status["translated_files"] = [f.stem for f in translated_files]
            status["total_translated"] = len(translated_files)
        
        # Calculate pending files
        status["pending_files"] = list(set(status["source_files"]) - set(status["translated_files"]))
        status["total_pending"] = len(status["pending_files"])
        
        return status
        
    except Exception as e:
        logger.error(f"Error getting translation status: {str(e)}")
        return {"error": str(e)}

if __name__ == "__main__":
    # Example usage
    print("Translation System")
    print("=" * 50)
    
    # Check environment
    if not os.getenv("NVIDIA_NIM_KEY"):
        print("ERROR: NVIDIA_NIM_KEY not found in .env file")
        print("Please create a .env file with your Gemini API key")
        exit(1)
    
    # Example: Translate single file
    print("\n1. Translating single file (p1.json)...")
    success = translate_single_json_file("japanese", "p1")
    print(f"Single file translation: {'Success' if success else 'Failed'}")
    
    # # Example: Translate all files
    # print("\n2. Translating all files...")
    # success = translate_all_json_files("japanese")
    # print(f"All files translation: {'Success' if success else 'Failed'}")
    
    # Example: Get status
    print("\n3. Translation status:")
    status = get_translation_status("japanese")
    print(f"Language: {status['language']}")
    print(f"Source files: {status['total_source']}")
    print(f"Translated files: {status['total_translated']}")
    print(f"Pending files: {status['total_pending']}")
