# 🚀 BizElevate - AI Marketing Intelligence

> Powered by LangGraph, Groq AI & ElevenLabs

BizElevate is an AI-powered marketing plan generator specifically designed for Kenyan businesses. It provides comprehensive 90-day marketing strategies with voice summaries and an interactive chat assistant.

## ✨ Features

- 🤖 **AI-Powered Marketing Plans**: Generate detailed 90-day marketing strategies
- 💬 **Chat Assistant**: Get instant marketing advice in real-time
- 🎤 **Voice Integration**:
  - Voice input for questions (Groq Whisper)
  - Voice summaries of marketing plans (ElevenLabs)
- 🌍 **Multi-Language Support**: English, Swahili, Kikuyu, Luhya, Luo, Kamba
- 📊 **Comprehensive Analysis**: Budget allocation, channel strategy, KPIs
- 📥 **Downloadable Plans**: Export as text or audio files

## 🛠️ Installation

### Prerequisites

- Python 3.8 or higher
- Groq API key (required)
- ElevenLabs API key (optional, for voice output)

### Setup Steps

1. **Clone the repository**

```bash
git clone https://github.com/YOUR_USERNAME/BizElevate.git
cd BizElevate
```

2. **Create virtual environment** (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Set up environment variables**

```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your API keys
# For Windows PowerShell:
notepad .env
```

Add your keys to the `.env` file: 5. **Run the application**

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 🔑 Getting API Keys

### Groq AI (Required)

1. Visit https://console.groq.com/keys
2. Sign up or log in
3. Create a new API key
4. Copy and add to your `.env` file

**Free Tier**: Generous free tier available

### ElevenLabs (Optional)

1. Visit https://elevenlabs.io/api
2. Sign up or log in
3. Get your API key from the profile section
4. Copy and add to your `.env` file

**Free Tier**: 10,000 characters/month

## 📖 Usage

### Marketing Plan Generator

1. Click on the sidebar
2. Fill in your business details:
   - Business name
   - Products/Services
   - Target customers
   - Marketing goals
   - Budget (KES)
   - Preferred channels
3. Click "🚀 Generate Marketing Plan"
4. View your comprehensive 90-day plan
5. Generate voice summary (optional)
6. Download plan and audio

### Chat Assistant

1. Click "💬 Chat Assistant" button
2. Select your preferred language
3. Choose input method:
   - **Text**: Type your question
   - **Voice**: Record your question
4. Get instant marketing advice

## 🎯 Use Cases

- Small business owners in Kenya
- Entrepreneurs launching new products
- Marketing professionals seeking strategy templates
- Businesses with limited marketing budgets
- Multi-channel marketing planning

## 🏗️ Project Structure

BizElevate/
├── app.py # Main Streamlit application
├── requirements.txt # Python dependencies
├── .env.example # Environment variables template
├── README.md # This file
├── agents/ # Optional: LangGraph agents
└── tools/ # Optional: Custom tools

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Team - Singularity Squad

- Millicent Morara
- Christabel Young

## 🇰🇪 Made in Kenya

Optimized for the Kenyan market with local business context, pricing in KES, and support for Kenyan languages.

## 🐛 Known Issues

- Voice recording requires `streamlit-audiorec` package
- ElevenLabs voice output is optional (app works without it)

## 📞 Support

For issues, questions, or suggestions, please open an issue on GitHub.

## 🙏 Acknowledgments

- Powered by [Groq AI](https://groq.com/)
- Voice by [ElevenLabs](https://elevenlabs.io/)
- Built with [Streamlit](https://streamlit.io/)
- Agent framework: [LangGraph](https://langchain.com/)

---

**⭐ Star this repo if you find it helpful!**
