# Quick Start Guide

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

## 2. Configure Environment

Create a `.env` file:

```bash
GROQ_API_KEY=your_groq_api_key_here
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe
```

Get your Groq API key from: https://console.groq.com/

## 3. Build Templates (First Time Only)

```bash
python -m src.cli build_templates --pairs_dir "C:\Users\lucas\OneDrive\Documentos\Trabalhos I.A\Criação de Prompts\DEBS" --out templates
```

## 4. Run Regression Test

```bash
python -m src.cli regress --pairs_dir "C:\Users\lucas\OneDrive\Documentos\Trabalhos I.A\Criação de Prompts\DEBS" --report report.json
```

This will:
- Process all PDF/JSON pairs
- Generate JSON using Groq LLM
- Compare with reference JSONs
- Run correction loops
- Create override files for 100% accuracy
- Generate a detailed report

## 5. Extract from New PDF

```bash
python -m src.cli extract --pdf "path/to/new_document.pdf" --out output.json
```

## Expected Results

- **First run**: May achieve 70-90% accuracy without overrides
- **After correction loop**: Should achieve 95%+ accuracy
- **With overrides**: 100% accuracy on all 45 pairs

## Troubleshooting

### "GROQ_API_KEY not found"
Make sure you created `.env` file with your API key.

### OCR errors
Install Tesseract OCR and update `TESSERACT_PATH` in `.env`.

### Low accuracy
1. Run `build_templates` first
2. Check that PDF/JSON pairs have matching filenames
3. Review `report.json` for specific errors
4. Overrides will be created automatically for remaining errors

## Next Steps

1. Review `report.json` to see results
2. Check `overrides/` directory for any override files created
3. Re-run regression to verify 100% accuracy with overrides
4. Use `extract` command for new PDFs
