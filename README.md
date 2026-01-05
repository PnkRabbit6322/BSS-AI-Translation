## Original Repo: https://github.com/BSSCommerce/ai-xslx-translation

## Setup
1. Install python virtual environment
   ```bash
   python -m venv .venv
   ```
2. Active virtual environment
   
   Linux:
   ```bash
   source .venv/bin/activate
   ```

   Windows:

   ```bash
   .venv/Scripts/Activate
   ```
   
   ```cmd
   start.bat
   ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   Create a `.env` file in the project root:
   ```
   LANGUAGES_FE=Languages for --type fe
   LANGUAGES_BE=Languages for --type be
   NVIDIA_NIM_KEY=
   JSONPATH=path to locale files
   ```
5. **Input files:**
   Input files are newline separated text files:
   be_input.txt: input file for --type = be (Default)
   fe_input.txt: input file for --type = fe 

## Usage Examples

**Run Full Pipeline (Text → JSON → Translate → Merge → Replace):**
```bash
python main.py --full
```
**Run Full Pipeline with type (Excel → JSON → Translate → Merge → Replace):**
```bash
python main.py --full --type be
```
#### Command Line Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--language` | `-l` | Target language for translation | `japanese` |
| `--items-per-part` | `-i` | Number of items per JSON part | `200` |
| `--file` | `-f` | Translate single file (without extension) | None |
| `--status` | `-s` | Show pipeline status only | False |
| `--convert-to-json` | `-c` | Convert Excel to JSON parts first | False |
| `--full` | | Run complete pipeline | False |
| `--type` | | Specify input file | BE |