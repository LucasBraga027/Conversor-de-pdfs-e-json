"""LLM Prompts for PDF to JSON Extraction"""

PROMPT_BASE = """You are a specialized data extraction system for debenture documents (escrituras/aditamentos).

Your task is to extract structured information from the PDF text below and return it as JSON following the EXACT template structure provided.

CRITICAL RULES:
1. Return ONLY valid JSON - no explanations, no markdown, no code blocks
2. Preserve the EXACT key order from the template
3. Use the EXACT empty values from the template (null, "", or "-" as shown)
4. Do NOT add, remove, or reorder any keys
5. Follow these normalization rules strictly:

NORMALIZATION RULES:
- Dates in main object: "YYYY-MM-DDT00:00:00.000Z" (ISO format with timezone)
- Dates in fi_analytics_agenda.value: "DD/MM/YYYY" (Brazilian format, string)
- Numbers in main object: float with dot, no thousand separator (e.g., 1000000.50)
- Percentages in main object: float without % symbol (e.g., 1.90% → 1.9)
- Percentages in agenda: string with comma, preserve decimal places (e.g., "50,0000")
- Empty values: use exactly what the template shows (null/""/"-")

TEMPLATE:
{template}

PDF TEXT:
{pdf_text}

Return ONLY the JSON object with extracted data:"""

PROMPT_REPAIR = """The JSON you generated has errors. Please fix ONLY the fields listed below while keeping everything else IDENTICAL.

ORIGINAL JSON:
{original_json}

ERRORS TO FIX:
{diff}

CORRECTION INSTRUCTIONS:
- Fix ONLY the fields mentioned in the errors
- Keep all other fields exactly as they were
- Maintain the exact key order
- Follow the normalization rules from before

Return the CORRECTED JSON (complete object, not just the changed fields):"""

TRAINING_STRATEGY = """
# Strategy for Improving Accuracy with Sample Growth

## Overview
As you collect more PDF/JSON pairs, the system can learn better patterns and improve accuracy through:

1. **Template Refinement**
   - Re-run `build_templates` periodically with new samples
   - Templates will capture more edge cases and variations
   - Better detection of profile-specific patterns

2. **Few-Shot Learning**
   - Include 2-3 example extractions in the prompt for similar documents
   - Select examples from the same profile (AUT/DEB/PRI vs DISPENSA vs LEGACY)
   - Examples should show the LLM the expected output format and field mappings

3. **Fine-Tuning (Advanced)**
   - With 100+ high-quality pairs, consider fine-tuning the LLM
   - Create training data: (PDF_TEXT, JSON_OUTPUT) pairs
   - Fine-tune on Groq-supported models (if available)
   - This can significantly reduce the need for correction loops

4. **Override Analysis**
   - Periodically review override files to identify systematic errors
   - Common patterns in overrides indicate areas for prompt improvement
   - Update PROMPT_BASE with specific instructions for problematic fields

5. **Incremental Prompt Engineering**
   - Track which fields have highest error rates
   - Add specific extraction hints to PROMPT_BASE for those fields
   - Example: "The emission date is typically found in the first paragraph after 'EMISSÃO'"

6. **Profile-Specific Prompts**
   - Create specialized prompts for each profile (AUT, DISPENSA, LEGACY)
   - Each profile may have different document structures
   - Tailor instructions to profile-specific quirks

## Implementation Steps

### Phase 1: Initial Dataset (45 samples)
- Use current approach with correction loops
- Build initial templates
- Collect overrides and analyze patterns

### Phase 2: Growth to 100+ samples
- Re-build templates with expanded dataset
- Implement few-shot learning (add 2-3 examples to prompt)
- Update prompts based on override analysis

### Phase 3: Scale to 500+ samples
- Consider fine-tuning if Groq supports it
- Implement profile-specific prompts
- Reduce max_repair_attempts as accuracy improves

## Metrics to Track
- Success rate on first attempt (before correction loop)
- Average number of repair iterations needed
- Most common error types (by field path)
- Override file frequency by profile
"""
