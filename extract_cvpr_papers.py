#!/usr/bin/env python3
"""
Extract CVPR 2024 paper data and generate CSV/JSON files.

This script:
1. Extracts paper titles, authors, and PDF links from CVPR 2024 Open Access Repository
2. Extracts abstracts from individual paper detail pages
3. Categorizes papers based on abstract content
4. Saves results to JSON and CSV files

The CSV file can then be used with generate_pdf.py to create a formatted PDF document.
"""

import requests
from bs4 import BeautifulSoup
import json
import csv
import re
import time
from typing import List, Dict, Optional

def extract_papers_from_listing(soup: BeautifulSoup) -> List[Dict]:
    """
    Extract basic paper information from CVPR 2024 listing page.
    
    Args:
        soup: BeautifulSoup object of the CVPR 2024 papers page
        
    Returns:
        List of dictionaries containing paper information (title, authors, links)
    """
    papers = []
    
    # Find all links to paper detail pages
    content_area = soup.find('div', {'id': 'content'}) or soup.find('body')
    
    if not content_area:
        return papers
    
    paper_detail_links = content_area.find_all('a', href=re.compile(r'/content/CVPR2024/html/.*\.html'))
    
    for detail_link in paper_detail_links:
        paper_info = {}
        
        # Get title
        title = detail_link.get_text(strip=True)
        if not title:
            continue
            
        paper_info['title'] = title
        
        # Get link path (relative path)
        link_path = detail_link.get('href')
        paper_info['link_path'] = link_path
        
        # Get detail URL (full URL)
        detail_url = link_path
        if detail_url and not detail_url.startswith('http'):
            detail_url = 'https://openaccess.thecvf.com' + detail_url
        paper_info['detail_url'] = detail_url
        
        # Find the parent <dt> tag
        dt_tag = detail_link.find_parent('dt')
        
        if dt_tag:
            # Get the next <dd> sibling which contains authors
            authors_dd = dt_tag.find_next_sibling('dd')
            
            authors = []
            if authors_dd:
                # Extract authors from <a> tags with href="#"
                author_links = authors_dd.find_all('a', href='#')
                for author_link in author_links:
                    author_name = author_link.get_text(strip=True)
                    if author_name:
                        authors.append(author_name)
            
            paper_info['authors'] = authors
            paper_info['authors_text'] = ', '.join(authors) if authors else ''
            
            # Get the next <dd> after authors which contains PDF links
            pdf_dd = authors_dd.find_next_sibling('dd') if authors_dd else None
            
            pdf_link = None
            pdf_path = None
            
            if pdf_dd:
                # Find PDF link - look for link with href ending in .pdf
                pdf_links = pdf_dd.find_all('a', href=re.compile(r'\.pdf$'))
                if pdf_links:
                    pdf_path = pdf_links[0].get('href')
                    pdf_link = pdf_path
                    if pdf_link and not pdf_link.startswith('http'):
                        pdf_link = 'https://openaccess.thecvf.com' + pdf_link
            
            paper_info['pdf_link'] = pdf_link
            paper_info['pdf_path'] = pdf_path
        
        papers.append(paper_info)
    
    return papers


def extract_summary_3_sentences(text: str) -> str:
    """
    Extract the 3 most important sentences from abstract using extractive summarization.
    If text has 3 or fewer sentences, returns all sentences.
    If text has more than 3 sentences, returns the 3 most important ones.
    
    Args:
        text: Full text to extract summary from
        
    Returns:
        3 most important sentences as a string (or fewer if not available)
    """
    if not text or not text.strip():
        return ''
    
    from collections import Counter
    
    # Split into sentences - handle both with and without trailing spaces
    # First, try splitting by punctuation followed by space or end of string
    sentences = re.split(r'([.!?]+(?:\s+|$))', text)
    
    # Reconstruct sentences
    sentence_list = []
    current = ''
    for i in range(len(sentences)):
        if i % 2 == 0:
            # This is sentence content
            current += sentences[i]
        else:
            # This is punctuation + space/end
            current += sentences[i]
            sentence = current.strip()
            if sentence:
                sentence_list.append(sentence)
            current = ''
    
    # Handle any remaining content
    if current.strip():
        sentence_list.append(current.strip())
    
    # If we have 3 or fewer sentences, return as is
    if len(sentence_list) <= 3:
        return ' '.join(sentence_list)
    
    # Score sentences based on word frequency (TF-IDF-like approach)
    # Get all words (lowercase, no punctuation, at least 3 chars)
    all_words = []
    for sent in sentence_list:
        words = re.findall(r'\b[a-zA-Z]{3,}\b', sent.lower())
        all_words.extend(words)
    
    # Calculate word frequencies
    word_freq = Counter(all_words)
    
    # Score each sentence
    sentence_scores = []
    for idx, sent in enumerate(sentence_list):
        words = re.findall(r'\b[a-zA-Z]{3,}\b', sent.lower())
        # Score = sum of word frequencies
        score = sum(word_freq[word] for word in words)
        # Bonus for first sentence (usually contains main topic)
        if idx == 0:
            score *= 1.2
        # Bonus for last sentence (often contains conclusions)
        if idx == len(sentence_list) - 1:
            score *= 1.1
        sentence_scores.append((score, idx, sent))
    
    # Sort by score and take top 3
    sentence_scores.sort(reverse=True, key=lambda x: x[0])
    top_3_indices = sorted({idx for _, idx, _ in sentence_scores[:3]})  # Sort to maintain order
    
    # Return in original order
    result = [sentence_list[idx] for idx in top_3_indices]
    return ' '.join(result)

def extract_abstract(detail_url: str) -> Optional[str]:
    """
    Extract abstract from a paper's detail page and summarize to 3 most important sentences.
    
    Args:
        detail_url: URL to the paper's detail page
        
    Returns:
        3 most important sentences of abstract text or None if not found
    """
    try:
        response = requests.get(detail_url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find the abstract section - it's usually after "Abstract" heading
        # Look for bold text "Abstract" followed by the abstract content
        abstract_text = None
        
        # Method 1: Look for <b>Abstract</b> or <strong>Abstract</strong>
        abstract_heading = soup.find(['b', 'strong'], string=re.compile(r'Abstract', re.I))
        if abstract_heading:
            # Get the next sibling or parent's next sibling
            next_elem = abstract_heading.find_next_sibling()
            if next_elem:
                abstract_text = next_elem.get_text(strip=True)
            else:
                # Try getting text from parent's next siblings
                parent = abstract_heading.parent
                if parent:
                    # Get all text after the heading
                    full_text = parent.get_text()
                    abstract_pos = full_text.find('Abstract')
                    if abstract_pos != -1:
                        abstract_text = full_text[abstract_pos + len('Abstract'):].strip()
                        # Remove "Related Material" or other sections
                        if 'Related Material' in abstract_text:
                            abstract_text = abstract_text.split('Related Material')[0].strip()
        
        # Method 2: Look for text pattern "Abstract" followed by content
        if not abstract_text:
            body_text = soup.get_text()
            abstract_match = re.search(r'Abstract\s+(.+?)(?:Related Material|bibtex|$)', body_text, re.DOTALL | re.IGNORECASE)
            if abstract_match:
                abstract_text = abstract_match.group(1).strip()
        
        # Extract summary (3 most important sentences)
        if abstract_text:
            return extract_summary_3_sentences(abstract_text)
        
        return None
        
    except Exception as e:
        print(f"Error extracting abstract from {detail_url}: {e}")
        return None

def categorize_abstract(abstract: str, title: str = "") -> str:
    """
    Categorize a paper based on its abstract and title using keyword matching.
    
    Args:
        abstract: Paper abstract text
        title: Paper title (optional, for additional context)
        
    Returns:
        Category name
    """
    if not abstract:
        return "Uncategorized"
    
    text = (abstract + " " + title).lower()
    
    # Define category keywords (order matters - more specific first)
    categories = {
        "Diffusion Models": ["diffusion", "denoising diffusion", "ddpm", "ddim", "score-based"],
        "3D Vision & Reconstruction": ["3d", "point cloud", "mesh", "voxel", "neural radiance field", "nerf", "gaussian splatting", "3d reconstruction", "depth estimation"],
        "Object Detection & Recognition": ["object detection", "object recognition", "yolo", "faster r-cnn", "retinanet", "detection"],
        "Image Generation & GANs": ["generative adversarial network", "gan", "image generation", "text-to-image", "image synthesis", "stylegan"],
        "Segmentation": ["segmentation", "semantic segmentation", "instance segmentation", "panoptic segmentation"],
        "Video Analysis": ["video", "temporal", "action recognition", "video understanding", "video generation"],
        "Neural Rendering": ["neural rendering", "view synthesis", "novel view", "rendering"],
        "Transformer & Attention": ["transformer", "attention mechanism", "self-attention", "vision transformer", "vit"],
        "Self-Supervised Learning": ["self-supervised", "contrastive learning", "pretext task"],
        "Few-Shot & Zero-Shot Learning": ["few-shot", "zero-shot", "meta-learning", "few shot"],
        "Adversarial & Robustness": ["adversarial", "robustness", "adversarial training", "adversarial attack"],
        "Medical & Healthcare": ["medical", "healthcare", "diagnosis", "radiology", "pathology"],
        "Autonomous Driving": ["autonomous", "driving", "autonomous vehicle", "self-driving", "lane detection"],
        "Face & Person": ["face recognition", "face detection", "person re-identification", "facial"],
        "Multimodal Learning": ["multimodal", "vision-language", "text-image", "cross-modal"],
        "Image Restoration": ["denoising", "deblurring", "super-resolution", "inpainting", "restoration"],
        "Tracking": ["tracking", "object tracking", "multi-object tracking"],
        "Pose Estimation": ["pose estimation", "human pose", "keypoint"],
        "Scene Understanding": ["scene understanding", "scene graph", "indoor scene"],
        "Hyperspectral & Remote Sensing": ["hyperspectral", "remote sensing", "satellite"],
    }
    
    # Score each category
    scores = {}
    for category, keywords in categories.items():
        score = sum(1 for keyword in keywords if keyword in text)
        if score > 0:
            scores[category] = score
    
    # Return the category with highest score, or "Computer Vision" as default
    if scores:
        return max(scores.items(), key=lambda x: x[1])[0]
    
    return "Computer Vision"

def extract_abstracts_and_categorize(papers: List[Dict], start_index: int = 0, batch_size: int = None) -> List[Dict]:
    """
    Extract abstracts and categorize papers.
    
    Args:
        papers: List of paper dictionaries
        start_index: Index to start from (for resuming)
        batch_size: Number of papers to process (None for all)
        
    Returns:
        Updated list of papers with abstracts and categories
    """
    total = len(papers)
    end_index = start_index + batch_size if batch_size else total
    
    print(f"\nExtracting abstracts and categorizing papers ({start_index + 1}-{min(end_index, total)} of {total})...")
    print("=" * 70)
    
    for i in range(start_index, min(end_index, total)):
        paper = papers[i]
        
        if i % 10 == 0:
            print(f"Processing paper {i + 1}/{total}...")
        
        # Skip if abstract already exists
        if 'abstract' in paper and paper['abstract']:
            if 'category' not in paper or not paper['category']:
                paper['category'] = categorize_abstract(paper['abstract'], paper.get('title', ''))
            continue
        
        detail_url = paper.get('detail_url')
        if detail_url:
            abstract = extract_abstract(detail_url)
            paper['abstract'] = abstract if abstract else ""
            paper['category'] = categorize_abstract(abstract or "", paper.get('title', ''))
        else:
            paper['abstract'] = ""
            paper['category'] = "Uncategorized"
        
        # Be polite - add a small delay to avoid overwhelming the server
        time.sleep(0.1)
    
    print(f"\nCompleted extracting abstracts and categorizing!")
    return papers

def main():
    url = "https://openaccess.thecvf.com/CVPR2024?day=all"
    
    print("Extracting papers from CVPR 2024 Open Access Repository...")
    print("=" * 70)
    
    # Fetch and parse
    print(f"Fetching content from {url}...")
    response = requests.get(url)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Extract basic paper information
    papers = extract_papers_from_listing(soup)
    
    print(f"\nFound {len(papers)} papers\n")
    
    # Try to load existing JSON to resume abstract extraction
    json_output_file = 'cvpr2024_papers.json'
    try:
        with open(json_output_file, 'r', encoding='utf-8') as f:
            existing_papers = json.load(f)
            # Merge existing abstracts/categories if available
            if existing_papers and len(existing_papers) == len(papers):
                for i, existing_paper in enumerate(existing_papers):
                    if 'abstract' in existing_paper:
                        papers[i]['abstract'] = existing_paper.get('abstract', '')
                    if 'category' in existing_paper:
                        papers[i]['category'] = existing_paper.get('category', '')
                print("Loaded existing abstracts and categories from JSON file.")
    except FileNotFoundError:
        pass
    
    # Extract abstracts and categorize
    papers = extract_abstracts_and_categorize(papers)
    
    # Display sample results
    print("\nSample papers:")
    for i, paper in enumerate(papers[:3], 1):
        print(f"\nPaper {i}:")
        print(f"  Title: {paper.get('title', 'N/A')}")
        print(f"  Category: {paper.get('category', 'N/A')}")
        print(f"  Authors: {', '.join(paper.get('authors', [])) if paper.get('authors') else 'N/A'}")
        abstract_preview = paper.get('abstract', '')[:100] + '...' if paper.get('abstract') else 'N/A'
        print(f"  Abstract: {abstract_preview}")
    
    # Save to JSON file
    with open(json_output_file, 'w', encoding='utf-8') as f:
        json.dump(papers, f, indent=2, ensure_ascii=False)
    
    print(f"\n\nResults saved to {json_output_file}")
    
    # Save to CSV file
    csv_output_file = 'cvpr_2024_paper_details.csv'
    with open(csv_output_file, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        # Write header
        writer.writerow(['title', 'authors', 'pdf_link', 'detail_url', 'abstract'])
        
        # Write data rows
        for paper in papers:
            authors_text = paper.get('authors_text', '') or ', '.join(paper.get('authors', []))
            writer.writerow([
                paper.get('title', ''),
                authors_text,
                paper.get('pdf_link', ''),
                paper.get('detail_url', ''),
                paper.get('abstract', '')
            ])
    
    print(f"\nResults also saved to {csv_output_file}")
    print("\nNext step: Generate PDF using:")
    print("  python generate_pdf.py")

if __name__ == "__main__":
    main()
