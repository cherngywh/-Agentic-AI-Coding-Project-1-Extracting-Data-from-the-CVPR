# Project 1: Extracting Data from the CVPR

This project extracts paper information from the CVPR 2024 Open Access Repository and generates a formatted PDF document.

**Built with Cursor** - This project was developed using [Cursor](https://cursor.sh), an AI-powered code editor that accelerates development through intelligent code completion, refactoring, and documentation generation.

## Overview

The workflow consists of two main steps:
1. **Extract data** - Scrape paper information (titles, authors, abstracts, categories) from CVPR 2024 website
2. **Generate PDF** - Create a nicely formatted PDF document from the extracted data

## Tools & Technologies

This project leverages the following important tools and technologies:

### Development Tools
- **Cursor** - AI-powered code editor used for development, refactoring, and code generation
- **Python 3** - Programming language for all scripts
- **Git** - Version control (optional, for tracking changes)

### Python Libraries
- **requests** - HTTP library for fetching web content from CVPR repository
- **beautifulsoup4** - HTML parsing library for extracting structured data from web pages
- **reportlab** - PDF generation library for creating formatted documents

### Key Features
- **Web Scraping** - Automated extraction of paper metadata from HTML pages
- **Text Processing** - Abstract summarization and keyword-based categorization
- **PDF Generation** - Professional document formatting with numbered entries, links, and styling
- **Resume Capability** - Scripts can be interrupted and resumed without losing progress

## Files

### Scripts
- `extract_cvpr_papers.py` - Main script to extract paper data from CVPR 2024 website
- `generate_pdf.py` - Script to generate a formatted PDF from the CSV data

### Data Files (generated)
- `cvpr2024_papers.json` - JSON file containing all paper data
- `cvpr_2024_paper_details.csv` - CSV file with paper information (used for PDF generation)
- `cvpr_2024_papers.pdf` - Final formatted PDF document

## Setup

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

This will install:
- `requests` - For HTTP requests
- `beautifulsoup4` - For HTML parsing
- `reportlab` - For PDF generation

## Usage

### Step 1: Extract Paper Data

Run the extraction script:
```bash
python extract_cvpr_papers.py
```

This script will:
- Fetch papers from the CVPR 2024 Open Access Repository
- Extract titles, authors, and PDF links from the listing page
- Visit each paper's detail page to extract abstracts
- Automatically categorize papers based on abstract content
- Save results to `cvpr2024_papers.json` and `cvpr_2024_paper_details.csv`

**Note:** Abstract extraction requires visiting each paper's detail page individually, so this process may take 30-60 minutes depending on the number of papers. The script includes a small delay (0.1s) between requests to be respectful to the server.

**Resuming:** If the script is interrupted, you can run it again and it will resume from where it left off by loading existing abstracts from the JSON file.

### Step 2: Generate PDF

After extraction is complete, generate the PDF:
```bash
python generate_pdf.py
```

This will:
- Read the CSV file (`cvpr_2024_paper_details.csv`)
- Create a formatted PDF with numbered papers
- Include titles, authors, abstracts, and links
- Save to `cvpr_2024_papers.pdf`

**Custom input/output:**
```bash
python generate_pdf.py [csv_file] [output_pdf]
```

Example:
```bash
python generate_pdf.py cvpr_2024_paper_details.csv my_output.pdf
```

## Output Format

### CSV File Structure
The `cvpr_2024_paper_details.csv` file contains the following columns:
- `title` - Paper title
- `authors` - Comma-separated list of authors
- `pdf_link` - Direct link to the paper PDF
- `detail_url` - Link to the paper's detail page
- `abstract` - 3-sentence summary of the abstract

### PDF Format
The generated PDF includes:
- Title page with total paper count
- Numbered list of papers
- Each paper entry includes:
  - Number and title
  - Authors (italicized)
  - Abstract summary
  - Links to PDF and detail page

### Categories
Papers are automatically categorized based on abstract keywords into topics such as:
- Diffusion Models
- 3D Vision & Reconstruction
- Object Detection & Recognition
- Image Generation & GANs
- Segmentation
- Video Analysis
- Neural Rendering
- Transformer & Attention
- And more...

## Workflow Summary

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Extract data (may take 30-60 minutes)
python extract_cvpr_papers.py

# 3. Generate PDF
python generate_pdf.py
```

## Notes

- The extraction process can be stopped and resumed - it will skip papers that already have abstracts
- Abstract extraction includes automatic summarization to the 3 most important sentences
- Categories are assigned automatically based on keyword matching in abstracts
- The PDF generation requires the CSV file to be present
