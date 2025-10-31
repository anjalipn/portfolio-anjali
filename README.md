---
title: Portfolio Anjali
app_file: app.py
sdk: gradio
sdk_version: 5.42.0
---

# AI Anjali - Personal AI Assistant

An intelligent AI-powered portfolio system that generates both a static resume website and an interactive chatbot, all automatically from your LinkedIn PDF.

## 🚀 Features

### AI-Powered Static Website
- **Auto-Generated**: Beautiful HTML from your LinkedIn PDF
- **Modern Design**: Professional, responsive layout
- **Zero Configuration**: Just update the PDF!
- **Hosted on GitHub Pages**: Free hosting

### AI-Powered Chatbot
- **PDF-Based**: Reads directly from LinkedIn PDF resume
- **GPT-4 Powered**: Intelligent, contextual responses
- **Tool-Based Architecture**: Function calling for enhanced capabilities
- **User Interaction Tracking**: Records engagements and unanswered questions
- **Real-time Notifications**: Pushover integration for alerts

### Professional Interface
- **Beautiful Gradio UI**: Modern, responsive web interface
- **Custom Theme**: Professional seafoam design
- **Avatar Support**: Personalized avatars
- **Real-time Chat**: Streams responses for better UX

## 📁 Project Structure

```
portfolio-anjali/
├── ai-agent/
│   ├── app.py                    # Main Gradio application
│   ├── theme.py                  # Custom Gradio theme
│   ├── generate_static_site.py   # AI-powered HTML generator
│   └── avatar/                   # Avatar images
├── data/
│   ├── linkedin.pdf              # LinkedIn resume PDF
│   └── summary.txt               # Personal bio
├── static-site/
│   └── dist/                     # Generated static site (auto)
├── .github/
│   └── workflows/
│       ├── deploy-pages.yml      # GitHub Pages deployment
│       └── deploy-hf.yml         # Hugging Face deployment
├── app.py                        # Hugging Face entry point
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## 🛠️ Setup

### Prerequisites

- Python 3.8 or higher
- Hugging Face account
- OpenAI API key

### Installation

1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd portfolio-anjali
   ```

2. **Create virtual environment** (optional but recommended):
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   Create a `.env` file in the project root:
   ```bash
   OPENAI_API_KEY=your_openai_api_key_here
   PUSHOVER_APP_TOKEN=your_pushover_app_token
   PUSHOVER_USER_KEY=your_pushover_user_key
   ```

5. **Add your resume PDF**:
   Place your LinkedIn profile PDF in `data/linkedin.pdf`

6. **Test locally**:
   ```bash
   # Generate static site
   python ai-agent/generate_static_site.py
   
   # Run AI chatbot
   python app.py
   ```
   
   Static site: `static-site/dist/index.html`  
   Chatbot: http://localhost:7860

## 🌐 Deployment

### GitHub Pages (Static Website)

The static website automatically deploys on every push to `main` branch through GitHub Actions.

**Manual deployment**:
```bash
# Generate static site
python ai-agent/generate_static_site.py
```

The site is generated in `static-site/dist/` and GitHub Actions deploys it automatically.

### Hugging Face Spaces (Chatbot)

The AI chatbot automatically deploys to Hugging Face Spaces on every push to `main` branch.

**Option 1: Automated (Recommended)**
Automated via GitHub Actions workflow.

**Option 2: Manual**
1. Create a new Space on [Hugging Face Spaces](https://huggingface.co/spaces)
2. Choose "Gradio" as the SDK
3. Push this repository to the Space
4. Set environment variables in Space settings

**Important**: Set these secrets:
- **GitHub Secrets**: `OPENAI_API_KEY`, `HF_TOKEN`, `HF_SPACE_ID`
- **Hugging Face Secrets**: `OPENAI_API_KEY`, `PUSHOVER_APP_TOKEN`, `PUSHOVER_USER_KEY`

## 🔄 CI/CD Pipeline

The project uses GitHub Actions for automated deployment:

### Workflow: `deploy-pages.yml`
- **Trigger**: Push to `main` branch
- **Steps**:
  1. Checkout code
  2. Setup Python
  3. Install dependencies
  4. Generate static site with AI
  5. Deploy to GitHub Pages

### Workflow: `deploy-hf.yml`
- **Trigger**: Push to `main` branch
- **Steps**:
  1. Checkout code
  2. Setup Python and HF CLI
  3. Push to Hugging Face Space
  4. Trigger Space rebuild

## 📝 Customization

### Update Your Resume

Simply replace `data/linkedin.pdf` with your updated resume:
```bash
cp new_resume.pdf data/linkedin.pdf
git add data/linkedin.pdf
git commit -m "Update resume"
git push origin main
```

Both the static website and chatbot will automatically update!
- 🌐 Static site regenerated with AI
- 🤖 Chatbot reads new PDF

### Update Personal Bio

Edit `data/summary.txt` with your personal bio information.

### Configure the AI Agent

The agent configuration is in `ai-agent/app.py`. You can customize:
- AI model (default: gpt-4o-mini)
- System instructions
- Tool functions
- UI elements

## 🔐 Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | ✅ Yes | OpenAI API key for the AI agent |
| `PUSHOVER_APP_TOKEN` | ❌ No | Pushover app token for notifications |
| `PUSHOVER_USER_KEY` | ❌ No | Pushover user key for notifications |

## 🐛 Troubleshooting

### AI Agent Issues

1. **"ModuleNotFoundError: No module named 'openai'"**
   - Solution: Ensure `requirements.txt` is in the Space root
   - Check Space logs for installation errors
   - Restart the Space after updating requirements

2. **API Key Errors**
   - Solution: Verify `OPENAI_API_KEY` is set in Space secrets
   - Check the key is valid and has credits

3. **PDF Reading Errors**
   - Solution: Ensure `data/linkedin.pdf` exists
   - Check PDF is not password-protected
   - Verify PDF contains readable text

## 📊 Monitoring

The AI agent automatically tracks:
- User interactions and contact information
- Unanswered questions for continuous improvement
- Tool usage patterns

Check console output and Pushover notifications for monitoring.

## 🔒 Security

- **Never commit** `.env` file (already in `.gitignore`)
- Store API keys in GitHub Secrets and HF Secrets
- Use environment variables for all sensitive data
- Regularly rotate API keys

## 📄 License

This project is private and not licensed for public use.

## 👤 Author

**Anjali Nair**
- GitHub: [@anjalipn](https://github.com/anjalipn)
- LinkedIn: [Anjali Nair](https://www.linkedin.com/in/anjali-nair-34a28335/)

## 🙏 Acknowledgments

- OpenAI for GPT models
- Hugging Face for Spaces hosting
- Gradio for the web framework
- GitHub Actions for CI/CD
