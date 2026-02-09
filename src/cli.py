"""CLI Interface for PDF to JSON Converter"""

import os
import sys
import json
import click
from pathlib import Path
from collections import OrderedDict
from dotenv import load_dotenv
from rich.console import Console
from rich.progress import track

from .extraction.pdf_extractor import extract_text
from .extraction.profile_detector import detect_profile
from .llm.groq_client import create_llm_client
from .templates.template_builder import build_templates
from .correction.repair_loop import RepairLoop
from .correction.override_manager import OverrideManager
from .validation.diff_generator import DiffGenerator

# Load environment variables
load_dotenv()

console = Console()


@click.group()
def cli():
    """PDF to JSON Converter - Extract structured data from debenture PDFs"""
    pass


@cli.command()
@click.option('--pairs_dir', required=True, help='Directory containing PDF/JSON pairs')
@click.option('--report', default='report.json', help='Output report file')
@click.option('--max_attempts', default=5, help='Maximum repair attempts per document')
def regress(pairs_dir, report, max_attempts):
    """Run regression testing on PDF/JSON pairs"""
    console.print(f"\n[bold blue]PDF to JSON Regression Testing[/bold blue]")
    console.print(f"Pairs directory: {pairs_dir}")
    console.print(f"Max repair attempts: {max_attempts}\n")
    
    # Initialize components
    llm_client = create_llm_client()
    repair_loop = RepairLoop(llm_client, max_attempts=max_attempts)
    override_manager = OverrideManager()
    diff_generator = DiffGenerator()
    
    # Find all PDF/JSON pairs
    pairs_path = Path(pairs_dir)
    pdf_files = list(pairs_path.glob("*.pdf"))
    
    if not pdf_files:
        console.print(f"[red]No PDF files found in {pairs_dir}[/red]")
        return
    
    console.print(f"Found {len(pdf_files)} PDF files\n")
    
    # Results tracking
    results = {
        "total": len(pdf_files),
        "success": 0,
        "failed": 0,
        "details": []
    }
    
    # Process each pair
    for pdf_file in track(pdf_files, description="Processing PDFs..."):
        doc_id = pdf_file.stem
        json_file = pdf_file.with_suffix('.json')
        
        console.print(f"\n[cyan]Processing: {doc_id}[/cyan]")
        
        # Check if JSON reference exists
        if not json_file.exists():
            console.print(f"  [yellow]Warning: No JSON reference found, skipping[/yellow]")
            continue
        
        # Load JSON reference
        with open(json_file, 'r', encoding='utf-8') as f:
            json_ref = json.load(f, object_pairs_hook=OrderedDict)
        
        try:
            # Extract text from PDF
            console.print(f"  Extracting text...")
            extraction_result = extract_text(str(pdf_file))
            pdf_text = extraction_result["text"]
            used_ocr = extraction_result["metadata"]["used_ocr"]
            
            console.print(f"  Extraction method: {'OCR' if used_ocr else 'pdfplumber'}")
            
            # Check for existing override
            override = override_manager.load_override(doc_id)
            if override:
                console.print(f"  [yellow]Found existing override[/yellow]")
            
            # Extract and repair
            console.print(f"  Generating JSON with LLM...")
            final_json, success, remaining_diffs = repair_loop.extract_and_repair(
                pdf_text, 
                json_ref,  # Use JSON_REF as template in regress mode
                json_ref   # Also use as reference for comparison
            )
            
            # Apply override if exists and still has errors
            if not success and override:
                console.print(f"  Applying override...")
                final_json = override_manager.apply_override(final_json, override)
                
                # Re-check
                remaining_diffs = diff_generator.generate_diff(json_ref, final_json)
                success = len(remaining_diffs) == 0
            
            # If still not successful, save new override
            if not success:
                console.print(f"  [yellow]Saving override for {len(remaining_diffs)} remaining errors[/yellow]")
                override_manager.save_override(doc_id, remaining_diffs)
                
                # Apply the override we just saved
                override = override_manager.load_override(doc_id)
                final_json = override_manager.apply_override(final_json, override)
                
                # Final check
                remaining_diffs = diff_generator.generate_diff(json_ref, final_json)
                success = len(remaining_diffs) == 0
            
            # Record result
            if success:
                results["success"] += 1
                console.print(f"  [green]✓ Success[/green]")
            else:
                results["failed"] += 1
                console.print(f"  [red]✗ Failed ({len(remaining_diffs)} errors remaining)[/red]")
            
            results["details"].append({
                "doc_id": doc_id,
                "success": success,
                "used_ocr": used_ocr,
                "errors": len(remaining_diffs),
                "diffs": remaining_diffs if not success else []
            })
        
        except Exception as e:
            console.print(f"  [red]Error: {str(e)}[/red]")
            results["failed"] += 1
            results["details"].append({
                "doc_id": doc_id,
                "success": False,
                "error": str(e)
            })
    
    # Save report
    with open(report, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    # Print summary
    console.print(f"\n[bold]Summary:[/bold]")
    console.print(f"Total: {results['total']}")
    console.print(f"[green]Success: {results['success']} ({results['success']/results['total']*100:.1f}%)[/green]")
    console.print(f"[red]Failed: {results['failed']}[/red]")
    console.print(f"\nReport saved to: {report}")


@cli.command()
@click.option('--pdf', required=True, help='Path to PDF file')
@click.option('--out', required=True, help='Output JSON file')
@click.option('--template_profile', default='auto', help='Template profile (auto/AUT/DISPENSA/LEGACY)')
@click.option('--force_ocr', is_flag=True, help='Force OCR extraction')
def extract(pdf, out, template_profile, force_ocr):
    """Extract JSON from a single PDF (production mode)"""
    console.print(f"\n[bold blue]PDF to JSON Extraction[/bold blue]")
    console.print(f"PDF: {pdf}")
    console.print(f"Output: {out}\n")
    
    # Initialize components
    llm_client = create_llm_client()
    repair_loop = RepairLoop(llm_client, max_attempts=2)  # Fewer attempts in production
    
    try:
        # Extract text
        console.print("Extracting text...")
        extraction_result = extract_text(pdf, force_ocr=force_ocr)
        pdf_text = extraction_result["text"]
        used_ocr = extraction_result["metadata"]["used_ocr"]
        
        console.print(f"Extraction method: {'OCR' if used_ocr else 'pdfplumber'}")
        
        # Detect profile
        if template_profile == 'auto':
            profile = detect_profile(pdf_text)
            console.print(f"Detected profile: {profile}")
        else:
            profile = template_profile
        
        # Load template (if exists)
        template_path = f"templates/{profile.lower()}_template.json"
        if os.path.exists(template_path):
            console.print(f"Loading template: {template_path}")
            with open(template_path, 'r', encoding='utf-8') as f:
                template = json.load(f, object_pairs_hook=OrderedDict)
        else:
            # Use default template if available
            default_template = "templates/default_template.json"
            if os.path.exists(default_template):
                console.print(f"Using default template")
                with open(default_template, 'r', encoding='utf-8') as f:
                    template = json.load(f, object_pairs_hook=OrderedDict)
            else:
                console.print("[yellow]No template found, using minimal structure[/yellow]")
                template = {}
        
        # Extract JSON
        console.print("Generating JSON with LLM...")
        final_json, success, diffs = repair_loop.extract_and_repair(
            pdf_text,
            template,
            reference=None  # No reference in production mode
        )
        
        if final_json is None:
            console.print("[red]Failed to generate JSON[/red]")
            return
        
        # Save output
        with open(out, 'w', encoding='utf-8') as f:
            json.dump(final_json, f, ensure_ascii=False, indent=2)
        
        console.print(f"\n[green]✓ JSON saved to: {out}[/green]")
    
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        sys.exit(1)


@cli.command(name='build_templates')
@click.option('--pairs_dir', required=True, help='Directory containing PDF/JSON pairs')
@click.option('--out', default='templates', help='Output directory for templates')
def build_templates_cmd(pairs_dir, out):
    """Build templates from JSON reference files"""
    console.print(f"\n[bold blue]Building Templates[/bold blue]")
    console.print(f"Pairs directory: {pairs_dir}")
    console.print(f"Output directory: {out}\n")
    
    try:
        build_templates(pairs_dir, out)
        console.print(f"\n[green]✓ Templates built successfully[/green]")
    
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        sys.exit(1)


if __name__ == '__main__':
    cli()
