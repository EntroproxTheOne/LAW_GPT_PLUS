# Quick Start Guide

## Your chatbot is already running on port 5000!

### Access the Application

Open your browser and go to:
```
http://localhost:5000
```

### Login Credentials

- **Username**: `admin`
- **Password**: `lawai123`

### Example Questions to Try

Once logged in, ask the chatbot:

1. **"What is the punishment for theft?"**
   - Will retrieve IPC Sections 378 & 379

2. **"Tell me about Section 420"**
   - Explains cheating and fraud laws

3. **"Is theft a bailable offense?"**
   - Retrieves bail provisions from CrPC

4. **"What is the punishment for murder?"**
   - Shows IPC Section 302

5. **"Explain domestic violence laws"**
   - Shows IPC Section 498A

6. **"What is rape punishment?"**
   - Shows IPC Section 376

### How It Works

1. You type a question about Indian law
2. The system searches the law database using keywords
3. Top 3 relevant sections are retrieved
4. Gemini API generates a comprehensive answer
5. You get the answer with source citations (Act + Section numbers)

### Stopping the Server

Press `Ctrl+C` in the terminal where the server is running

### Restarting the Server

```bash
python main.py
```

Or double-click `start.bat`

### Configuration

Your Gemini API key is already configured in `.env`

If you need to change it:
1. Open `.env` file
2. Update `GEMINI_API_KEY=your_new_key_here`
3. Restart the server

### Adding More Laws

Edit `main.py` and add to the `LAW_DATABASE` list:

```python
{
    "id": "ipc_XXX",
    "text": "Section XXX IPC - Title: Full legal text here...",
    "metadata": {"section": "XXX", "act": "IPC", "topic": "Your Topic"},
    "keywords": ["keyword1", "keyword2", "XXX"]
}
```

Restart the server to see changes.

### UI Features

- **Newspaper theme**: Clean, minimal, professional
- **Real-time chat**: Instant responses
- **Source citations**: See which sections were used
- **Message history**: Scrollable conversation
- **Mobile responsive**: Works on all devices

### Troubleshooting

**Server not starting?**
- Check if port 5000 is already in use
- Make sure all dependencies are installed: `pip install -r requirements.txt`

**No responses?**
- Verify your Gemini API key is correct in `.env`
- Check the terminal for error messages

**Login not working?**
- Default credentials are `admin` / `lawai123`
- Check `.env` file for custom credentials

---

## You're all set!

Open **http://localhost:5000** and start chatting with your Indian Law AI assistant!

