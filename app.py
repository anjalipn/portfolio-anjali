"""
Main entry point for Hugging Face Spaces deployment.
This file imports and launches the AI agent Gradio app.
"""
import sys
import os
from pathlib import Path

# Add project directories to path
project_root = Path(__file__).parent
ai_agent_path = project_root / "ai-agent"
sys.path.insert(0, str(ai_agent_path))
sys.path.insert(0, str(project_root))

# Change to ai-agent directory for imports
os.chdir(ai_agent_path)

# Import and run the AI agent app
from app import demo

if __name__ == "__main__":
    demo.launch(show_error=True)

