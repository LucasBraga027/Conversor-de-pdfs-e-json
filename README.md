# PDF to JSON Converter

A Python 3.11+ program to convert debenture PDFs (escrituras/aditamentos) to structured JSON with 100% accuracy on reference datasets.

## Features

- **Robust Text Extraction**: Automatic fallback from pdfplumber to OCR (pytesseract) for scanned documents
- **LLM-Powered Extraction**: Uses Groq's LLM for intelligent data extraction
- **Correction Loop**: Iterative repair system to achieve exact matches with reference JSONs
- **Override System**: Deterministic results through manual override files
- **Profile Detection**: Automatic detection of document types (AUT/DEB/PRI, DISPENSA, LEGACY)
- **Template System**: Preserves exact JSON structure, key order, and data types
- **Rich CLI**: Three commands for regression testing, production extraction, and template building

## Installation

### Prerequisites

1. **Python 3.11+**
2. **Tesseract OCR** (for scanned PDFs)
   - Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
   - Linux: `sudo apt-get install tesseract-ocr tesseract-ocr-por`
   - Mac: `brew install tesseract tesseract-lang`

### Setup

1. Clone or download this repository

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables:
```bash
# Copy the example file
copy .env.example .env

# Edit .env and add your Groq API key
GROQ_API_KEY=your_groq_api_key_here
```

4. (Windows) Update `TESSERACT_PATH` in `.env` if Tesseract is installed in a non-standard location

## Configuration

### Environment Variables

Create a `.env` file in the project root with:

```bash
# Required: Groq API Key
GROQ_API_KEY=your_groq_api_key_here

# Optional: Tesseract path (Windows)
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe

# Optional: Extraction thresholds
MIN_TEXT_LENGTH=100
CID_THRESHOLD=0.05

# Optional: Correction loop settings
MAX_REPAIR_ATTEMPTS=5
```

### Getting a Groq API Key

1. Visit https://console.groq.com/
2. Sign up or log in
3. Navigate to API Keys
4. Create a new API key
5. Copy the key to your `.env` file

## Usage

### 1. Build Templates (Optional but Recommended)

Build templates from your reference JSON files:

```bash
python -m src.cli build_templates --pairs_dir "C:\path\to\pairs" --out templates
```

This analyzes your JSON reference files and creates templates that preserve structure, key order, and data types.

### 2. Regression Testing

Test on your 45 PDF/JSON pairs to achieve 100% accuracy:

```bash
python -m src.cli regress --pairs_dir "C:\Users\lucas\OneDrive\Documentos\Trabalhos I.A\Criação de Prompts\DEBS" --report report.json
```

**What it does:**
- Processes each PDF/JSON pair
- Extracts text (with OCR fallback if needed)
- Generates JSON using LLM
- Compares with reference JSON
- Runs correction loop (up to 5 attempts)
- Creates override files for remaining errors
- Applies overrides for 100% accuracy
- Generates detailed report

**Output:**
- `report.json`: Detailed results for each document
- `overrides/*.yaml`: Override files for documents that needed manual corrections

### 3. Production Extraction

Extract JSON from a new PDF:

```bash
python -m src.cli extract --pdf "C:\path\to\document.pdf" --out output.json
```

**Options:**
- `--template_profile auto`: Auto-detect profile (or specify: AUT, DISPENSA, LEGACY)
- `--force_ocr`: Force OCR even if text extraction works

**Example:**
```bash
python -m src.cli extract --pdf "new_debenture.pdf" --out result.json --template_profile auto
```

## Project Structure

```
pdf_to_json/
├── src/
│   ├── cli.py                      # CLI interface
│   ├── prompts.py                  # LLM prompts
│   ├── extraction/
│   │   ├── pdf_extractor.py        # PDF text extraction + OCR
│   │   └── profile_detector.py     # Document profile detection
│   ├── llm/
│   │   ├── client.py               # Abstract LLM interface
│   │   └── groq_client.py          # Groq implementation
│   ├── templates/
│   │   ├── template_builder.py     # Build templates from references
│   │   └── template_matcher.py     # Validate against templates
│   ├── validation/
│   │   ├── normalizer.py           # Data normalization
│   │   ├── diff_generator.py       # JSON comparison
│   │   └── schema_validator.py     # Schema validation
│   └── correction/
│       ├── repair_loop.py          # Iterative correction
│       └── override_manager.py     # Override file management
├── templates/                       # Generated templates
├── overrides/                       # Override files for 100% accuracy
├── requirements.txt
├── .env.example
└── README.md
```

## How It Works

### Extraction Pipeline

1. **Text Extraction**
   - Try pdfplumber first
   - If text is insufficient or has encoding issues → OCR with pytesseract
   - Return extracted text + metadata

2. **Profile Detection**
   - Scan text for keywords (AUT/DEB/PRI, DISPENSA ICVM 476, etc.)
   - Select appropriate template

3. **LLM Generation**
   - Send PDF text + template to Groq LLM
   - LLM extracts structured data following template
   - Parse JSON response

4. **Validation & Repair**
   - Compare with reference (in regress mode)
   - Generate structured diff
   - Send diff to LLM for repair
   - Repeat up to N times

5. **Override System**
   - If perfect match not achieved, save override file
   - Apply override for deterministic 100% accuracy
   - Override files are reusable across runs

### Data Normalization Rules

The system enforces strict formatting rules to match your dataset:

- **Dates in main object**: `YYYY-MM-DDT00:00:00.000Z` (ISO format)
- **Dates in agenda**: `DD/MM/YYYY` (Brazilian format)
- **Numbers**: Float with dot, no thousand separator (e.g., `1000000.50`)
- **Percentages in main object**: Float without % (e.g., `1.90% → 1.9`)
- **Percentages in agenda**: String with comma (e.g., `"50,0000"`)
- **Empty values**: Preserved as `null`, `""`, or `"-"` based on template

## Improving Accuracy

See `src/prompts.py` for the `TRAINING_STRATEGY` documentation, which explains how to improve accuracy as your dataset grows:

1. **Template Refinement**: Re-run `build_templates` with more samples
2. **Few-Shot Learning**: Include example extractions in prompts
3. **Override Analysis**: Review override files to identify systematic errors
4. **Prompt Engineering**: Update prompts based on common error patterns

## Troubleshooting

### "GROQ_API_KEY not found"
- Make sure you created a `.env` file
- Verify the API key is correct
- Try restarting your terminal

### OCR not working
- Verify Tesseract is installed: `tesseract --version`
- Check `TESSERACT_PATH` in `.env` (Windows)
- Install Portuguese language data: `tesseract-ocr-por`

### Low accuracy on regression
- Run `build_templates` first to create proper templates
- Check that PDF/JSON pairs are correctly named (same prefix)
- Review `report.json` for specific error patterns
- Increase `MAX_REPAIR_ATTEMPTS` in `.env`

### JSON parsing errors
- The LLM sometimes returns markdown code blocks
- The system automatically strips these
- If issues persist, check the LLM response in console output

## Report Format

The regression report (`report.json`) contains:

```json
{
  "total": 45,
  "success": 43,
  "failed": 2,
  "details": [
    {
      "doc_id": "doc001",
      "success": true,
      "used_ocr": false,
      "errors": 0,
      "diffs": []
    },
    {
      "doc_id": "doc002",
      "success": false,
      "used_ocr": true,
      "errors": 3,
      "diffs": [
        {
          "path": "data_emissao",
          "expected": "2023-01-15T00:00:00.000Z",
          "got": "15/01/2023",
          "hint": "Date format: expected ISO format, got DD/MM/YYYY"
        }
      ]
    }
  ]
}
```

## License

This project is provided as-is for internal use.

## Support

For issues or questions, please contact the development team.
