import json
import os
from pathlib import Path


def convert_text_to_json_parts(items_per_part=200, language="japanese", type="fe"):
    """
    Convert Output_Final.xlsx to multiple JSON parts.
    
    Args:
        items_per_part (int): Number of items per JSON part, default 200
        language (str): Language folder name, default "japanese"
    
    Returns:
        list: List of created JSON file paths
    """
    # Define file paths
    text_file = f"source/{type.lower()}_input.txt"
    parts_folder = Path(f"parts/{type.lower()}") / language
    
    # Create parts folder if it doesn't exist
    parts_folder.mkdir(parents=True, exist_ok=True)
    
    try:
        # Read the text file
        if not os.path.exists(text_file):
            print(f"Error: Input file '{text_file}' not found")
            return []
        
        with open(text_file, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]  # strip blanks
        
        if not lines:
            print("Text file is empty")
            return []
        
        # Create JSON parts
        json_files = []
        total_items = len(lines)
        total_parts = (total_items + items_per_part - 1) // items_per_part  # Ceiling division
        
        for part_num in range(1, total_parts + 1):
            start_idx = (part_num - 1) * items_per_part
            end_idx = min(start_idx + items_per_part, total_items)
            
            part_data = {line: "" for line in lines[start_idx:end_idx]}
            
            # Create filename
            filename = f"p{part_num}.json"
            filepath = parts_folder / filename
            
            # Write JSON file
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(part_data, f, ensure_ascii=False, indent=2)
            
            json_files.append(str(filepath))
            print(f"Created {filepath} with {len(part_data)} items")
        
        print(f"\nConversion complete! Created {total_parts} JSON parts in {parts_folder}")
        print(f"Total items processed: {total_items}")
        
        return json_files
        
    except FileNotFoundError:
        print(f"Error: Input file '{text_file}' not found")
        return []
    except Exception as e:
        print(f"Error converting text file: {str(e)}")
        return []


if __name__ == "__main__":
    # Example usage
    print("Converting Excel to JSON parts...")
    result = convert_text_to_json_parts(200, "Dutch")
    print(f"Created files: {result}")
