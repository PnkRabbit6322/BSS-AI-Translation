import json
import re
from pathlib import Path
import logging
from typing import Dict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def natural_key(path):
    # Split text into chunks of digits and non-digits
    return [int(s) if s.isdigit() else s for s in re.split(r'(\d+)', path.name)]

def merge_json_files_to_txt(language: str, type = "be") -> bool:
    """
    Merge all JSON files in output/{language} folder into a single text file
    containing only the translated values (one per line),
    preserving the order across p1.json, p2.json, etc.
    Also creates a summary text file.
    
    Args:
        language (str): Language folder name (e.g., "japanese")
    
    Returns:
        bool: True if successful, False otherwise
    """

    LANGUAGE_CODES = {
        "arabic": "ar",
        "czech": "cs",
        "danish": "da",
        "german": "de",
        "greek": "el",
        "spanish": "es",
        "finnish": "fi",
        "french": "fr",
        "hebrew": "he",
        "hindi": "hi",
        "hungarian": "hu",
        "indonesian": "id",
        "italian": "it",
        "japanese": "ja",
        "korean": "ko",
        "latvian": "lv",
        "dutch": "nl",
        "norwegian bokmal": "nb",
        "polish": "pl",
        "portuguese": "pt",
        "romanian": "ro",
        "slovak": "sk",
        "serbian": "sr",
        "swedish": "sv",
        "thai": "th",
        "turkish": "tr",
        "ukrainian": "uk",
        "simplified chinese": "zh-cn",
        "traditional chinese": "zh-tw"
    }

    try:
        # Define paths
        input_dir = Path("output") / language
        lang_code = LANGUAGE_CODES.get(language.lower(), language)
        output_file = input_dir / f"{type.lower()}_{lang_code}.txt"
        summary_file = input_dir / f"{type.lower()}_summary_{language}.txt"
        
        if not input_dir.exists():
            logger.error(f"Input directory not found: {input_dir}")
            return False
        
        # Collect JSON files, sorted by name (so p1.json, p2.json, ...)
        json_files = sorted((f for f in input_dir.glob("*.json") if not f.name.startswith("final") and f.name.startswith(type.lower())), key=natural_key)
        
        if not json_files:
            logger.warning(f"No JSON files found in {input_dir}")
            return False
        
        logger.info(f"Found {len(json_files)} JSON files to merge")
        
        all_values = []
        file_stats = {}
        
        # Read each JSON file in order
        for json_file in json_files:
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                
                values = list(data.values())  # preserve insertion order from file
                file_stats[json_file.name] = len(values)
                all_values.extend(values)
                
                logger.info(f"Processed {json_file.name}: {len(values)} items")
            except Exception as e:
                logger.error(f"Error reading {json_file}: {str(e)}")
                continue
        
        if not all_values:
            logger.error("No valid data found in any JSON files")
            return False
        
        # Write all translations to a single txt file
        with open(output_file, "w", encoding="utf-8") as f:
            for value in all_values:
                f.write(f"{value.replace('\n', '\\n')}\n")
        
        # Write summary file
        with open(summary_file, "w", encoding="utf-8") as f:
            f.write(f"📊 Merge Summary for {language}\n")
            f.write("=" * 40 + "\n")
            f.write(f"JSON files processed: {len(json_files)}\n")
            f.write(f"Total lines written: {len(all_values)}\n")
            f.write(f"Output file: {output_file}\n\n")
            f.write("File sizes:\n")
            for filename, count in file_stats.items():
                f.write(f"  {filename}: {count} items\n")
        
        logger.info(f"Final translations written to {output_file}")
        logger.info(f"Summary written to {summary_file}")
        return True
    
    except Exception as e:
        logger.error(f"Error merging JSON files: {str(e)}")
        return False

def get_merge_status(language: str) -> Dict:
    """
    Get the status of JSON files in a language folder.
    
    Args:
        language (str): Language folder name
    
    Returns:
        dict: Status information
    """
    try:
        input_dir = Path("output") / language
        output_file = input_dir / "final.xlsx"
        
        status = {
            "language": language,
            "input_directory": str(input_dir),
            "output_file": str(output_file),
            "json_files": [],
            "total_items": 0,
            "final_xlsx_exists": False,
            "can_merge": False
        }
        
        if not input_dir.exists():
            return status
        
        # Get JSON files
        json_files = list(input_dir.glob("*.json"))
        json_files = [f for f in json_files if f.name != "final.xlsx"]
        
        status["json_files"] = [f.name for f in json_files]
        status["total_files"] = len(json_files)
        
        # Check if final.xlsx exists
        status["final_xlsx_exists"] = output_file.exists()
        
        # Count total items
        total_items = 0
        for json_file in json_files:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    total_items += len(data)
            except:
                continue
        
        status["total_items"] = total_items
        status["can_merge"] = len(json_files) > 0
        
        return status
        
    except Exception as e:
        logger.error(f"Error getting merge status: {str(e)}")
        return {"error": str(e)}

def merge_all_languages() -> Dict[str, bool]:
    """
    Merge JSON files for all available languages.
    
    Returns:
        dict: Results for each language
    """
    try:
        output_dir = Path("output")
        if not output_dir.exists():
            logger.error("Output directory not found")
            return {}
        
        # Get all language directories
        language_dirs = [d for d in output_dir.iterdir() if d.is_dir()]
        results = {}
        
        for lang_dir in language_dirs:
            language = lang_dir.name
            logger.info(f"Processing language: {language}")
            success = merge_json_files_to_txt(language)
            results[language] = success
        
        return results
        
    except Exception as e:
        logger.error(f"Error merging all languages: {str(e)}")
        return {}

if __name__ == "__main__":
    print("JSON to Excel Merger")
    print("=" * 40)
    
    # Example: Merge Japanese files
    print("\n1. Merging Japanese JSON files...")
    success = merge_json_files_to_txt("japanese")
    print(f"Merge result: {'Success' if success else 'Failed'}")
    
    # Example: Get merge status
    print("\n2. Merge status:")
    status = get_merge_status("japanese")
    if 'error' not in status:
        print(f"Language: {status['language']}")
        # print(f"JSON files: {status['total_files']}")
        print(f"Total items: {status['total_items']}")
        print(f"Final XLSX exists: {status['final_xlsx_exists']}")
        print(f"Can merge: {status['can_merge']}")
    else:
        print(f"Error: {status['error']}")
    
    # Example: Merge all languages
    print("\n3. Merging all languages...")
    all_results = merge_all_languages()
    for lang, result in all_results.items():
        print(f"  {lang}: {'✓' if result else '✗'}")
