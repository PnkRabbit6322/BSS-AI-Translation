import json
import os
import re
from pathlib import Path
import logging

import argparse
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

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

class SlashPreservingEncoder(json.JSONEncoder):
    def iterencode(self, o, _one_shot=False):
        for chunk in super().iterencode(o, _one_shot):
            yield chunk.replace("/", "\\/")

def escape_for_regex(text):
    return re.escape(text)

def check_valid_files_path(input: Path, output: Path, json: Path) -> bool:
    if not input.exists():
        logger.error(f"Input file not found: {input}")
        return False
    if not output.exists():
        logger.error(f"Output file not found: {output}")
        return False
    if not json.exists():
        logger.error(f"Json file not found: {json}")
        return False
    
    return True

def replace_locales_with_result(language : str = 'japanese', type : str = 'be') -> bool:
    input_file = Path(f"source/{type.lower()}_input.txt")
    output_dir = Path("output") / language
    lang_code = LANGUAGE_CODES.get(language.lower(), language)
    output_file = output_dir / f"{type.lower()}_{lang_code}.txt"

    json_base = os.getenv('JSONPATH')
    if not json_base:
        logger.error("Environment variable JSONPATH not set")
        return False

    if type.lower() == 'fe':
        json_file = Path(json_base) / f"{lang_code}.json"
    else:
        json_file = Path(json_base) / f"{lang_code}.schema.json"
   
    if not check_valid_files_path(input_file, output_file, json_file):
        return False
    
    with open(input_file, 'r', encoding='utf-8') as f:
        input_lines = [line.strip() for line in f if line.strip()] 
    
    with open(output_file, 'r', encoding="utf-8") as f:
        output_lines = [line.strip() for line in f if line.strip()]

    if len(input_lines) != len(output_lines):
        logger.error(f"Line count mismatch in {language}: {input_file} ({len(input_lines)}) vs {output_file} ({len(output_lines)})")
        return False
    
    translation_map = {}
    for original, translated in zip(input_lines, output_lines):
        translation_map[original.replace('\\/', '/')] = translated.replace('\\/', '/')

    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    def replace_values(obj):
        if isinstance(obj, dict):
            return {key: replace_values(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [replace_values(value) for value in obj]
        elif isinstance(obj, str):
            return translation_map.get(obj, obj)
        else:
            return obj

    # Apply translations
    updated_data = replace_values(data)

    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(updated_data, f, ensure_ascii=False, indent=2, cls=SlashPreservingEncoder)

    return True

def format_en_files():
    json_base = os.getenv('JSONPATH')

    json_file_fe = Path(json_base) / "en.default.json"
    json_file_be = Path(json_base) / "en.default.schema.json"

    # --- Process FE JSON ---
    with open(json_file_fe, 'r', encoding='utf-8') as fr:
        data = json.load(fr)

    with open(json_file_fe, 'w', encoding='utf-8') as fw:
        json.dump(data, fw, ensure_ascii=False, indent=2, cls=SlashPreservingEncoder)

    # --- Process BE JSON ---
    with open(json_file_be, 'r', encoding='utf-8') as fr:
        data = json.load(fr)

    with open(json_file_be, 'w', encoding='utf-8') as fw:
        json.dump(data, fw, ensure_ascii=False, indent=2, cls=SlashPreservingEncoder)

def main():
    parser = argparse.ArgumentParser(description="Replace Pipeline")

    parser.add_argument('--type', default='be', help="Specify input (FE/BE)")
    parser.add_argument('--format-en', default=False, help="Check and format json in en files")

    args = parser.parse_args()

    env_languages = os.getenv(f"LANGUAGES_{args.type.upper()}", "japanese")

    languages = [lang.strip() for lang in env_languages.split(",") if lang.strip()]

    for lang in languages: 
        replace_locales_with_result(lang, args.type)

    if args.format_en:
        format_en_files()


if __name__ == "__main__":
    main()
