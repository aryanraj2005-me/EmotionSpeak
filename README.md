# EmotionSpeak MVP

A system that detects user mood from typing style and rewrites messages in a calm/professional tone.

## Features
- Keystroke logging (keydown/keyup time, pauses, backspaces)
- Real-time mood detection (Angry / Stressed / Neutral)
- LLM-powered tone rewriting
- Chrome extension UI

## Project Structure
```
EmotionSpeak/
├── backend/                 # FastAPI backend
│   ├── app.py              # Main API server
│   ├── feature_extractor.py # Keystroke feature extraction
│   ├── mood_predictor.py   # ML mood prediction
│   ├── tone_rewriter.py    # LLM tone rewriting
│   ├── train_model.py      # Model training script
│   └── requirements.txt    # Python dependencies
├── chrome-extension/       # Chrome extension
│   ├── manifest.json       # Extension manifest
│   ├── popup.html          # Extension UI
│   ├── popup.js            # UI logic
│   ├── content.js          # Keystroke logger
│   └── styles.css          # Styling
├── models/                 # ML model files
│   └── mood_model.pkl      # Trained model (generated)
└── README.md               # This file
```

## Setup Instructions (Windows)

### 1. Install Python 3.8+
Download from https://www.python.org/downloads/

### 2. Set up Backend
```bash
cd EmotionSpeak/backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure API Key
Create a `.env` file in the `backend` folder:
```
OPENAI_API_KEY=your_openai_api_key_here
```

### 4. Train the Model (Optional - pre-trained model included)
```bash
python train_model.py
```

### 5. Run Backend Server
```bash
python app.py
```
Server runs at http://localhost:8000

### 6. Install Chrome Extension
1. Open Chrome and go to `chrome://extensions/`
2. Enable "Developer mode" (top right)
3. Click "Load unpacked"
4. Select the `EmotionSpeak/chrome-extension` folder
5. Pin the extension to toolbar

## Usage
1. Ensure backend is running
2. Click the EmotionSpeak extension icon
3. Type in any text field on a webpage
4. View your mood score in the extension popup
5. Click "Calm Rewrite" to get a professional version of your message

## API Endpoints
- `POST /analyze` - Analyze keystroke data and predict mood
- `POST /rewrite` - Rewrite text in calm/professional tone

## Tech Stack
- **Backend**: FastAPI, scikit-learn, OpenAI API
- **Frontend**: Vanilla JS (Chrome Extension)
- **ML**: RandomForest Classifier
- **LLM**: OpenAI GPT (for tone rewriting)
