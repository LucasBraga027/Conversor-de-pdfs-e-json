from setuptools import setup, find_packages

setup(
    name="pdf-to-json-converter",
    version="1.0.0",
    description="Convert debenture PDFs to structured JSON with LLM",
    author="Your Name",
    python_requires=">=3.11",
    packages=find_packages(),
    install_requires=[
        "pdfplumber>=0.10.0",
        "pdf2image>=1.16.0",
        "pytesseract>=0.3.10",
        "groq>=0.4.0",
        "python-dotenv>=1.0.0",
        "pyyaml>=6.0",
        "rich>=13.0.0",
        "rapidfuzz>=3.0.0",
        "click>=8.1.0",
    ],
    entry_points={
        "console_scripts": [
            "pdf2json=src.cli:cli",
        ],
    },
)
