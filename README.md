<div align="center">

<!-- Add your lawgpt.png logo here -->
<img src="lawgpt.png" alt="Law GPT Logo" width="200"/>

# Indian Law AI Chatbot

**An intelligent RAG-based assistant for Indian legal research**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-009688.svg)](https://fastapi.tiangolo.com)

[Features](#features) • [Installation](#installation) • [Usage](#usage) • [Knowledge Base](#knowledge-base) • [API](#api-endpoints)

</div>

---

## Overview

A sophisticated Retrieval Augmented Generation (RAG) chatbot designed specifically for Indian legal research. The system combines keyword-based retrieval with Google's Gemini 2.0 Flash AI model to provide accurate, contextual answers about Indian laws with proper source citations.

Built with a clean, newspaper-inspired interface that emphasizes readability and professional presentation.

## Features

- **RAG Architecture**: Retrieves relevant law sections before generating responses
- **Comprehensive Database**: 52+ Indian law provisions covering Constitution, IPC, CrPC, and special acts
- **Smart Search**: Keyword-based retrieval system for fast, accurate results
- **Source Citations**: Every response includes references to specific legal sections
- **Secure Authentication**: JWT-based login system with bcrypt password hashing
- **Clean UI**: Newspaper-themed minimalist interface
- **Easy Deployment**: No complex dependencies or C++ compiler requirements
- **API Ready**: RESTful API endpoints for integration

## Prerequisites

- Python 3.8 or higher
- Gemini API Key (free from [Google AI Studio](https://makersuite.google.com/app/apikey))
- Modern web browser

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/LAW-AI.git
cd LAW-AI
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root (or copy from `.env.example`):

```env
GEMINI_API_KEY=your_gemini_api_key_here
JWT_SECRET=your_random_secret_key_here
DEMO_USERNAME=admin
DEMO_PASSWORD=lawai123
```

**Important**: Never commit your `.env` file to version control. It's already included in `.gitignore`.

### 4. Run the Application

**Windows:**
```bash
start.bat
```

**Linux/Mac:**
```bash
python main.py
```

The application will be available at `http://localhost:5000`

## Usage

### Login

Access the web interface and login with default credentials:
- **Username**: `admin`
- **Password**: `lawai123`

(Change these in `.env` for production use)

### Example Queries

The chatbot can answer questions about:

**Constitutional Law:**
- "What is Article 21?"
- "Tell me about fundamental rights"
- "Explain Article 32 - heart and soul of Constitution"
- "What are fundamental duties?"

**Criminal Law:**
- "What is the punishment for theft?"
- "Explain Section 420 IPC"
- "Is theft a bailable offense?"
- "Tell me about rape laws in India"

**Social Justice:**
- "Laws against caste discrimination"
- "What is the SC/ST Atrocities Act?"
- "Laws protecting women"
- "Constitutional provisions against slavery"

**Governance:**
- "What are the President's powers?"
- "Explain President's Rule"
- "What is the Election Commission?"
- "How to amend the Constitution?"

## Knowledge Base

The chatbot currently includes **52 comprehensive legal provisions**:

### Constitution of India (42 Articles)

**Part III - Fundamental Rights:**
- Articles 14-17: Equality, anti-discrimination, untouchability
- Article 19: Six fundamental freedoms
- Articles 21, 21A: Right to life, liberty, education
- Article 32: Constitutional remedies

**Part IV - Directive Principles:**
- Articles 39A, 40, 44, 50, 51: Social justice, legal aid, governance principles

**Part IVA - Fundamental Duties:**
- Article 51A: Eleven fundamental duties of citizens

**Part V - The Union:**
- Executive: Articles 52, 61, 72, 74, 76 (President, impeachment, pardons, ministers)
- Legislature: Articles 108, 110, 112, 123 (Parliament, budget, ordinances)
- Judiciary: Article 124 (Supreme Court)
- Independent Bodies: Articles 148, 324 (CAG, Election Commission)

**Part VI - The States:**
- Articles 153, 161, 213, 214, 226 (Governor, High Courts, writs)

**Part IX & IXA - Local Governance:**
- Articles 243B, 243P (Panchayats, Municipalities)

**Part XII - Finance:**
- Articles 265, 300A (Taxation, property rights)

**Part XIV - Services:**
- Article 312 (All-India Services: IAS, IPS, IFS)

**Part XVIII - Emergency Provisions:**
- Articles 352, 356, 360 (National emergency, President's Rule, Financial emergency)

**Part XX - Amendment:**
- Article 368 (Constitutional amendment procedure)

### Criminal & Special Laws (10 Sections)

**Indian Penal Code (IPC):**
- Sections 302, 370, 375-376, 378-379, 420, 498A

**Criminal Procedure Code (CrPC):**
- Section 436 (Bail provisions)

**Special Acts:**
- POCSO Act Section 4 (Child protection)
- SC/ST Act Section 3 (Prevention of atrocities)
- Dowry Prohibition Act Section 4

### Adding More Laws

Expand the knowledge base by editing `LAW_DATABASE` in `main.py`:

```python
{
    "id": "unique_identifier",
    "text": "Complete legal text of the provision",
    "metadata": {"section": "XXX", "act": "Act Name", "topic": "Topic"},
    "keywords": ["keyword1", "keyword2", "section_number"]
}
```

## Architecture

### RAG Pipeline

1. **Query Processing**: User submits a legal query
2. **Retrieval**: Keyword-based search identifies top 3 relevant law sections
3. **Context Augmentation**: Retrieved sections are formatted as context
4. **Generation**: Gemini 2.0 Flash generates accurate response with context
5. **Response**: User receives answer with source citations (Act + Section numbers)

### Tech Stack

**Backend:**
- FastAPI (Web framework)
- Python 3.8+
- JWT authentication
- Bcrypt password hashing

**AI/ML:**
- Google Gemini 2.0 Flash Experimental
- Keyword-based retrieval (no vector DB required)

**Frontend:**
- Vanilla HTML/CSS/JavaScript
- Newspaper-themed responsive design
- No build process required

**Deployment:**
- Uvicorn ASGI server
- Port 5000 (configurable)

## Project Structure

```
LAW-AI/
├── main.py                 # FastAPI application with RAG logic
├── templates/
│   └── index.html         # Web interface
├── static/                # Static assets (future use)
├── requirements.txt       # Python dependencies
├── .env                  # Environment variables (DO NOT COMMIT)
├── .env.example          # Environment template
├── .gitignore           # Git ignore rules
├── start.bat            # Windows launcher
├── stop.bat             # Windows stop script
├── README.md            # This file
├── QUICKSTART.md        # Quick reference guide
└── lawgpt.png          # Logo (add your logo here)
```

## API Endpoints

### Authentication

**POST** `/api/login`
```json
Request:
{
  "username": "admin",
  "password": "lawai123"
}

Response:
{
  "token": "jwt_token_here",
  "message": "Login successful"
}
```

### Chat

**POST** `/api/chat`
```json
Headers:
Authorization: Bearer <jwt_token>

Request:
{
  "message": "What is the punishment for theft?"
}

Response:
{
  "response": "According to Section 379 of the IPC...",
  "sources": [
    {"section": "378", "act": "IPC", "topic": "Theft"},
    {"section": "379", "act": "IPC", "topic": "Theft"}
  ]
}
```

### Health Check

**GET** `/api/health`
```json
Response:
{
  "status": "healthy",
  "gemini_configured": true,
  "laws_indexed": 52
}
```

### Web Interface

**GET** `/`

Returns the main web application interface.

## UI Design

The interface follows a traditional newspaper aesthetic:

**Color Palette:**
- Background: Beige (#f5f5dc)
- Text: Dark Gray (#2c2c2c)
- Accents: Brown (#8b7355)
- Headers: Black (#1a1a1a)

**Typography:**
- Serif fonts (Georgia, Times New Roman)
- Clear hierarchy and spacing
- Optimized for readability

## Security

### Production Deployment Checklist

- [ ] Change default username/password in `.env`
- [ ] Generate strong JWT_SECRET (32+ random characters)
- [ ] Enable HTTPS/SSL
- [ ] Implement rate limiting
- [ ] Set up proper logging
- [ ] Regular dependency updates
- [ ] Input validation and sanitization
- [ ] CORS configuration
- [ ] Secure headers (helmet, CSP)

### Environment Variables

Never commit `.env` to version control. The `.gitignore` file already excludes it.

## Development

### Running in Development Mode

```bash
python main.py
```

The server will reload automatically when you make changes to the code.

### Stopping the Server

**Windows:**
```bash
stop.bat
```

**Linux/Mac:**
```bash
# Press Ctrl+C in the terminal
```

## Contributing

Contributions are welcome! Here are ways you can help:

1. **Expand the knowledge base**: Add more Indian law provisions
2. **Improve search**: Enhance the keyword matching algorithm
3. **UI improvements**: Refine the interface design
4. **Documentation**: Add more examples and guides
5. **Testing**: Report bugs and edge cases

### Steps to Contribute

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Troubleshooting

### Common Issues

**Port 5000 already in use:**
```bash
# Use stop.bat or manually kill the process
stop.bat
```

**Gemini API errors:**
- Verify your API key is correct in `.env`
- Check your API quota at Google AI Studio
- Ensure internet connectivity

**Import errors:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

**Login not working:**
- Check credentials in `.env` file
- Clear browser cache and cookies

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Disclaimer

This chatbot is for educational and informational purposes only. It does not constitute legal advice. For actual legal matters, please consult a qualified legal professional.

## Acknowledgments

- Google Gemini AI for the language model
- FastAPI framework
- Indian Constitution and legal provisions

## Contact & Support

For questions, issues, or suggestions:
- Open an issue on GitHub
- Submit a pull request
- Contact: [your-email@example.com]

---

**Developed for Indian Legal Research** • Made with Python & FastAPI
