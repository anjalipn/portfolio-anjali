#!/usr/bin/env python3
"""
Generate static HTML website from PDF using AI
"""
import json
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
from pypdf import PdfReader

# Import OpenAI
try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

load_dotenv(override=True)


def extract_pdf_text(pdf_path: str) -> str:
    """Extract text from PDF file"""
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return ""


def generate_html_with_ai(pdf_text: str, openai_client, summary_text: str = "") -> str:
    """Use OpenAI to generate beautiful HTML from PDF text"""
    
    prompt = f"""You are a web developer. Create a beautiful, modern HTML portfolio website from this resume data.
The website should match the style of anjalipn.github.io/portfolio (you can reference this for design cues).

Resume Data:
{pdf_text[:10000]}

{f'Personal Bio: {summary_text}' if summary_text else ''}

Generate a complete, standalone HTML file that:
1. Uses embedded CSS (no external files)
2. Has a modern, professional design
3. Includes profile image support (assets/portfolio.jpg)
4. Has a download resume button
5. Shows all sections: Summary, Skills, Experience, Certifications, Education
6. Includes social links (GitHub, LinkedIn)
7. Is fully responsive
8. Has smooth animations and hover effects
9. Looks professional and polished

Style requirements:
- Beautiful gradient background
- Clean typography
- Card-based layout for sections
- Hover effects on interactive elements
- Professional color scheme
- Modern spacing and layout

Return ONLY the complete HTML code, nothing else."""

    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are an expert web developer who creates beautiful, professional portfolio websites."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        html = response.choices[0].message.content
        
        # Remove markdown code blocks if present
        if html.startswith("```"):
            html = html.split("```")[1]
            if html.startswith("html"):
                html = html[4:]
        
        return html.strip()
    
    except Exception as e:
        print(f"Error generating HTML with AI: {e}")
        return ""


def generate_assets_dir(output_dir: Path):
    """Generate assets directory with placeholder"""
    assets_dir = output_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    print(f"✅ Created assets directory at {assets_dir}")


def generate_static_site():
    """Generate static website from PDF"""
    
    if not HAS_OPENAI:
        print("❌ OpenAI not available. Cannot generate static site.")
        return None
    
    openai_key = os.getenv("OPENAI_API_KEY")
    if not openai_key:
        print("❌ OPENAI_API_KEY not configured.")
        return None
    
    openai_client = OpenAI(api_key=openai_key)
    
    # Paths
    pdf_path = project_root / "data" / "linkedin.pdf"
    summary_path = project_root / "data" / "summary.txt"
    output_dir = project_root / "static-site" / "dist"
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Read files
    print("📖 Reading PDF...")
    pdf_text = extract_pdf_text(str(pdf_path))
    
    summary_text = ""
    if summary_path.exists():
        with open(summary_path, 'r', encoding='utf-8') as f:
            summary_text = f.read()
    
    # Generate HTML with AI
    print("🤖 Generating HTML with AI...")
    html = generate_html_with_ai(pdf_text, openai_client, summary_text)
    
    if not html:
        print("❌ Failed to generate HTML")
        return None
    
    # Write HTML file
    output_path = output_dir / "index.html"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    # Create assets directory
    generate_assets_dir(output_dir)
    
    # Copy assets if they exist
    assets_src = project_root / "ai-agent" / "avatar"
    assets_dst = output_dir / "assets"
    if assets_src.exists():
        import shutil
        for file in assets_src.glob("*.jpg"):
            shutil.copy2(file, assets_dst / file.name)
            print(f"✅ Copied {file.name}")
    
    print(f"✅ Static site generated successfully at {output_path}")
    return output_path


if __name__ == "__main__":
    generate_static_site()

