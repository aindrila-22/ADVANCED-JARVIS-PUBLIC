
# ADVANCED JARVIS – AI-Powered Desktop Voice Assistant

ADVANCED JARVIS is a Python-based desktop assistant designed to make everyday computer interaction easier through voice commands, speech recognition, artificial intelligence, and desktop automation.

The project integrates the Groq API to provide intelligent conversational responses.

## Features

- AI-powered conversations using the Groq API.
- Speech recognition for voice-based interaction.
- Text-to-speech responses.
- Desktop assistant interface.
- Basic computer automation.
- Conversation memory.
- Python-based architecture.

## Technologies Used

- Python
- Groq API
- SpeechRecognition
- pyttsx3
- PyAudio
- PyAutoGUI
- Tkinter
- Requests

## Project Structure

```text
ADVANCED-JARVIS/
│
├── ADVANCEDJARVIS.py
├── README.md
├── requirements.txt
└── .gitignore
```

## Installation

### 1. Install Python

Download and install Python from:

https://www.python.org/downloads/

### 2. Download the Project

Clone the repository:

```bash
git clone https://github.com/aindrila-22/ADVANCED-JARVIS-PUBLIC.git
```

Alternatively, download the ZIP file from the GitHub repository.

### 3. Install Dependencies

Open Command Prompt inside the project folder and run:

```bash
pip install -r requirements.txt
```

### 4. Configure the Groq API Key

Create your own API key from:

https://console.groq.com/

Set it as a Windows environment variable:

```cmd
setx GROQ_API_KEY "YOUR_API_KEY"
```

Replace YOUR_API_KEY with your own Groq API key.

Restart Command Prompt or Python IDLE after setting the variable.

Never share your API key publicly.

### 5. Run JARVIS

Execute the following command:

```bash
python ADVANCEDJARVIS.py
```

## System Requirements

- Windows computer
- Python installed
- Internet connection for AI responses
- Microphone for voice input
- Speakers or headphones for voice output
- Personal Groq API key

## Security

- API keys are stored using environment variables.
- Private credentials should never be uploaded to GitHub.
- Personal memory files should not be shared publicly.

## Developer

Created as a personal Python and AI development project.

## Future Improvements

- Improved voice interaction.
- More desktop automation features.
- Enhanced conversational memory.
- Additional AI-powered capabilities.

## Repository

GitHub: https://github.com/aindrila-22/ADVANCED-JARVIS-PUBLIC
