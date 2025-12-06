"""
Mood Predictor using ML model
Predicts user mood from keystroke features
"""
import os
import joblib
import numpy as np
from typing import Tuple, Dict
from sklearn.ensemble import RandomForestClassifier
from feature_extractor import KeystrokeFeatureExtractor


class MoodPredictor:
    """Predict mood (Angry/Stressed/Neutral) from keystroke features"""
    
    def __init__(self, model_path: str = "../models/mood_model.pkl"):
        self.model_path = model_path
        self.model = None
        self.feature_extractor = KeystrokeFeatureExtractor()
        self.load_model()
    
    def load_model(self):
        """Load trained model from disk"""
        if os.path.exists(self.model_path):
            try:
                self.model = joblib.load(self.model_path)
                print(f"✅ Loaded mood model from {self.model_path}")
            except Exception as e:
                print(f"⚠️  Error loading model: {e}")
                self._create_default_model()
        else:
            print(f"⚠️  Model not found at {self.model_path}, using default model")
            self._create_default_model()
    
    def _create_default_model(self):
        """Create a simple rule-based model if no trained model exists"""
        # This will be replaced by training script
        self.model = None
        print("ℹ️  Using rule-based prediction")
    
    def predict(self, features: Dict[str, float]) -> Tuple[str, float]:
        """
        Predict mood from features
        Returns: (mood_label, confidence_score)
        """
        if self.model is not None:
            return self._predict_with_model(features)
        else:
            return self._predict_rule_based(features)
    
    def _predict_with_model(self, features: Dict[str, float]) -> Tuple[str, float]:
        """Predict using trained ML model"""
        feature_array = self.feature_extractor.features_to_array(features)
        
        # Get prediction and probability
        prediction = self.model.predict(feature_array)[0]
        probabilities = self.model.predict_proba(feature_array)[0]
        confidence = float(np.max(probabilities))
        
        return prediction, confidence
    
    def _predict_rule_based(self, features: Dict[str, float]) -> Tuple[str, float]:
        """
        Rule-based prediction as fallback
        
        Heuristics:
        - Angry: Fast typing + many backspaces + high variance
        - Stressed: Fast typing + high variance + moderate backspaces
        - Neutral: Moderate typing + low backspaces + low variance
        """
        typing_speed = features['typing_speed']
        backspace_count = features['backspace_count']
        hold_variance = features['hold_time_variance']
        inter_variance = features['inter_key_variance']
        
        # Calculate anger score
        anger_score = 0
        if typing_speed > 350:  # Very fast typing
            anger_score += 3
        if backspace_count > 5:  # Many corrections
            anger_score += 3
        if hold_variance > 500:  # Erratic timing
            anger_score += 2
        if inter_variance > 1000:  # Inconsistent pauses
            anger_score += 2
        
        # Calculate stress score
        stress_score = 0
        if typing_speed > 300:  # Fast typing
            stress_score += 2
        if backspace_count > 2:  # Some corrections
            stress_score += 2
        if hold_variance > 300:  # Moderate variance
            stress_score += 2
        if inter_variance > 500:
            stress_score += 2
        if features['burst_typing_rate'] > 0.6:  # Lots of bursts
            stress_score += 2
        
        # Determine mood
        if anger_score >= 6:
            return "Angry", min(anger_score / 10, 0.95)
        elif stress_score >= 5:
            return "Stressed", min(stress_score / 10, 0.85)
        else:
            # Neutral is default
            confidence = 0.7 if (typing_speed < 300 and backspace_count < 3) else 0.6
            return "Neutral", confidence
    
    def is_loaded(self) -> bool:
        """Check if model is loaded"""
        return self.model is not None
