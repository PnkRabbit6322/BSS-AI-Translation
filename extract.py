import json
import os
from pathlib import Path
import logging

import argparse
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SlashPreservingEncoder(json.JSONEncoder):
    def iterencode(self, o, _one_shot=False):
        for chunk in super().iterencode(o, _one_shot):
            yield chunk.replace("/", "\\/")

def get_complete_input(type: str = 'be') -> bool:
    json_base = os.getenv('JSONPATH')
    
    if not json_base:
        logger.error("Environment variable JSONPATH not set")
        return False 
    
    if type.lower() == 'fe':
        json_file = Path(json_base) / f"en.default.json"
    else:
        json_file = Path(json_base) / f"en.default.schema.json"

    output_file = Path(f"source/{type.lower()}_input.txt")

    if not json_file.exists():
        logger.error(f"Json file not found: {json_file}")
        return False

    def extract_value(obj): 
        values = []

        if isinstance(obj, dict):
            for v in obj.values():
                values.extend(extract_value(v))
        elif isinstance(obj, list):
            for item in obj:
                values.extend(extract_value(item))
        else:
            values.append(str(obj))
        
        return values
    
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    values = extract_value(data)
    escaped_values = list(dict.fromkeys([str(v).replace("\n", "\\n").replace("/", "\\/") for v in values]))

    with open(output_file, "w", encoding="utf-8") as f:
        f.write("\n".join(escaped_values))

    return True

def main():
    parser = argparse.ArgumentParser(description="Replace Pipeline")

    parser.add_argument('--type', default='be', help="Specify input (FE/BE)")

    args = parser.parse_args()

    get_complete_input(args.type)


if __name__ == "__main__":
    main()