"""
FastAPI Backend for EmotionSpeak
Handles keystroke analysis, mood prediction, and tone rewriting
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
import logging

from feature_extractor import KeystrokeFeatureExtractor
from mood_predictor import MoodPredictor
from tone_rewriter import ToneRewriter

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="EmotionSpeak API")

# Enable CORS for Chrome extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
feature_extractor = KeystrokeFeatureExtractor()
mood_predictor = MoodPredictor()
tone_rewriter = ToneRewriter()


class Keystroke(BaseModel):
    key: str
    keydownTime: float
    keyupTime: float
    isBackspace: bool


class AnalyzeRequest(BaseModel):
    keystrokes: List[Keystroke]
    text: str


class RewriteRequest(BaseModel):
    text: str
    mood: str


@app.get("/")
async def root():
    return {
        "message": "EmotionSpeak API",
        "version": "1.0.0",
        "endpoints": ["/analyze", "/rewrite"]
    }


@app.post("/analyze")
async def analyze_keystrokes(request: AnalyzeRequest):
    """
    Analyze keystroke data and predict user mood
    Returns mood and confidence score
    """
    try:
        if not request.keystrokes or len(request.keystrokes) < 2:
            return {
                "mood": "Neutral",
                "confidence": 0.5,
                "features": {},
                "message": "Not enough data"
            }
        
        # Extract features from keystroke data
        keystrokes_dict = [k.model_dump() for k in request.keystrokes]
        features = feature_extractor.extract_features(keystrokes_dict)
        
        # Predict mood
        mood, confidence = mood_predictor.predict(features)
        
        logger.info(f"Predicted mood: {mood} (confidence: {confidence:.2f})")
        
        return {
            "mood": mood,
            "confidence": round(confidence, 2),
            "features": features,
            "text_length": len(request.text)
        }
    
    except Exception as e:
        logger.error(f"Error in analyze: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/rewrite")
async def rewrite_text(request: RewriteRequest):
    """
    Rewrite text in calm/professional tone using LLM
    """
    try:
        if not request.text.strip():
            return {
                "original": request.text,
                "rewritten": request.text,
                "message": "Empty text"
            }
        
        # Rewrite text based on mood
        rewritten_text = await tone_rewriter.rewrite(
            request.text, 
            request.mood
        )
        
        logger.info(f"Rewrote text from mood: {request.mood}")
        
        return {
            "original": request.text,
            "rewritten": rewritten_text,
            "mood": request.mood
        }
    
    except Exception as e:
        logger.error(f"Error in rewrite: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": mood_predictor.is_loaded(),
        "llm_configured": tone_rewriter.is_configured()
    }


if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting EmotionSpeak API server...")
    print("📍 Server running at http://localhost:8001")
    print("📖 API docs at http://localhost:8001/docs")
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
