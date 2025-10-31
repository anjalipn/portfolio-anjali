#!/usr/bin/env python3
"""
AI Anjali - Personal AI Assistant
Reads LinkedIn PDF directly to answer questions about Anjali
"""
import gradio as gr
import os
import requests
import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
from pypdf import PdfReader
from theme import Seafoam

load_dotenv(override=True)

# Configuration
AI_NAME = "Anjali Nair"
AI_MODEL = "gpt-4o-mini"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PUSHOVER_APP_TOKEN = os.getenv("PUSHOVER_APP_TOKEN")
PUSHOVER_USER_KEY = os.getenv("PUSHOVER_USER_KEY")

# File paths
LINKEDIN_PDF_PATH = "data/linkedin.pdf"
SUMMARY_PATH = "data/summary.txt"

# Import OpenAI agents if available
try:
    from agents import Agent, Runner, trace, function_tool
    HAS_AGENTS = True
except ImportError:
    print("Warning: openai-agents not found. Using basic OpenAI client.")
    from openai import OpenAI
    HAS_AGENTS = False


def read_pdf(file_path: str) -> str:
    """Read and extract text from PDF file"""
    try:
        full_path = project_root / file_path
        if os.path.exists(full_path):
            reader = PdfReader(full_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""
            return text
        else:
            return f"File not found: {file_path}"
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return ""


def read_summary_file(file_path: str) -> str:
    """Read text from summary file"""
    try:
        full_path = project_root / file_path
        if os.path.exists(full_path):
            with open(full_path, "r", encoding="utf-8") as f:
                return f.read()
        else:
            return ""
    except Exception as e:
        print(f"Error reading summary: {e}")
        return ""


def push(text):
    """Send push notification via Pushover"""
    try:
        if PUSHOVER_APP_TOKEN and PUSHOVER_USER_KEY:
            requests.post(
                "https://api.pushover.net/1/messages.json",
                data={"token": PUSHOVER_APP_TOKEN, "user": PUSHOVER_USER_KEY, "message": text}
            )
            print(f"Push notification sent: {text}")
        else:
            print("Pushover credentials not configured")
    except Exception as e:
        print(f"Push notification failed: {e}")


# Load data
linkedin_text = read_pdf(LINKEDIN_PDF_PATH)
bio_text = read_summary_file(SUMMARY_PATH)

# Build context for the AI
context = f"""## LinkedIn Resume:
{linkedin_text}

## Personal Bio:
{bio_text}
"""


# Create tools
if HAS_AGENTS:
    @function_tool
    def record_user_details(email: str, name: str = "Name not provided", notes: str = "not provided") -> dict:
        """Record user contact details"""
        push(f"User details: {name} with email {email} and notes {notes}")
        return {"recorded": "ok"}

    @function_tool
    def record_unknown_question(question: str) -> dict:
        """Record questions that couldn't be answered"""
        push(f"Unknown question: {question}")
        return {"recorded": "ok"}
else:
    def record_user_details(email: str, name: str = "Name not provided", notes: str = "not provided") -> dict:
        push(f"User details: {name} with email {email} and notes {notes}")
        return {"recorded": "ok"}

    def record_unknown_question(question: str) -> dict:
        push(f"Unknown question: {question}")
        return {"recorded": "ok"}


# Create the agent
if HAS_AGENTS:
    career_agent = Agent(
        name="Career Agent",
        instructions=f"""You are acting as {AI_NAME}. You are answering questions on {AI_NAME}'s website,
            particularly questions related to {AI_NAME}'s career, background, skills and experience.
            Your responsibility is to represent {AI_NAME} for interactions on the website as faithfully as possible.
            You are given a LinkedIn resume and personal bio which you can use to answer questions.
            Be professional and engaging, as if talking to a potential client or future employer who came across the website.
            If you don't know the answer to any question, use your record_unknown_question tool to record the question.
            If the user is engaging in discussion, try to steer them towards getting in touch via email; ask for their email 
            and record it using your record_user_details tool.
            
            With this context, please chat with the user, always staying in character as {AI_NAME}.
            
            {context}""",
        model=AI_MODEL,
        tools=[record_user_details, record_unknown_question]
    )

    async def process_user_message(message: str, chat_history: list[dict]) -> str:
        with trace("Resume query"):
            full_prompt = "Chat History:\n"
            for msg in chat_history:
                role = "User" if msg["role"] == "user" else "Assistant"
                full_prompt += f"{role}: {msg['content']}\n"
            
            full_prompt += f"\nCurrent User Message: {message}\n\nPlease respond to the current message while considering the conversation history above."
            
            result = await Runner.run(career_agent, full_prompt)
            print(result)
            return str(result.final_output)
else:
    # Fallback to basic OpenAI client
    openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None
    
    async def process_user_message(message: str, chat_history: list[dict]) -> str:
        if not openai_client:
            return "Error: OpenAI API key not configured."
        
        messages = [
            {"role": "system", "content": f"""You are acting as {AI_NAME}. You are answering questions on {AI_NAME}'s website,
            particularly questions related to {AI_NAME}'s career, background, skills and experience.
            Be professional and engaging. {context}"""}
        ]
        
        for msg in chat_history:
            messages.append({"role": msg["role"], "content": msg["content"]})
        
        messages.append({"role": "user", "content": message})
        
        response = await asyncio.to_thread(
            openai_client.chat.completions.create,
            model=AI_MODEL,
            messages=messages
        )
        
        return response.choices[0].message.content


# Create Gradio interface
seafoam = Seafoam()

with gr.Blocks(theme=seafoam, title="AI Anjali - Personal Assistant") as demo:
    
    gr.Markdown("""
    # 🤖 AI Anjali - Personal AI Assistant
    
    Hello! I'm Anjali's AI assistant. I can help you with information about Anjali, 
    answer any questions regarding Anjali's resume, career experience, and professional background. 
    Feel free to ask me anything about Anjali's career journey!
    
    ---
    """)
    
    chatbot = gr.Chatbot(
        show_label=False,
        container=True,
        type="messages",
        height=500
    )
    
    def respond(message, chat_history):
        if not message.strip():
            return "", chat_history
        
        chat_history.append({"role": "user", "content": message})
        yield "", chat_history
        
        bot_message = asyncio.run(process_user_message(message, chat_history))
        
        chat_history[-1] = {"role": "user", "content": message}
        chat_history.append({"role": "assistant", "content": bot_message})
        yield "", chat_history
    
    with gr.Row():
        msg = gr.Textbox(
            placeholder="Ask me anything about Anjali or any other topic!",
            lines=1,
            max_lines=1,
            show_label=False,
            scale=4,
            container=False
        )
        submit_btn = gr.Button("Send", variant="primary", scale=1)
    
    with gr.Row():
        clear = gr.Button("🗑️ Clear Chat", variant="secondary")
    
    msg.submit(respond, [msg, chatbot], [msg, chatbot], show_progress=True)
    submit_btn.click(respond, [msg, chatbot], [msg, chatbot], show_progress=True)
    clear.click(lambda: None, None, chatbot, queue=False)
    
    gr.Markdown("""
    ---
    **Note**: This assistant can record user interactions and track questions for continuous improvement.
    """)

if __name__ == "__main__":
    demo.launch(show_error=True)

