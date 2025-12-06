"""
Train ML Model for Mood Prediction
Generates synthetic training data and trains RandomForest classifier
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import joblib
import os


def generate_synthetic_data(n_samples: int = 1000) -> pd.DataFrame:
    """
    Generate synthetic keystroke data for training
    
    Features based on mood patterns:
    - Angry: Fast, erratic, many backspaces
    - Stressed: Fast, inconsistent, moderate backspaces
    - Neutral: Moderate speed, consistent, few backspaces
    """
    np.random.seed(42)
    
    data = []
    
    # Generate Angry samples (33%)
    for _ in range(n_samples // 3):
        typing_speed = np.random.normal(380, 40)  # Very fast
        avg_key_hold_time = np.random.normal(60, 15)  # Short holds
        pause_duration = np.random.normal(100, 30)  # Short pauses
        backspace_count = np.random.randint(5, 15)  # Many backspaces
        burst_typing_rate = np.random.uniform(0.6, 0.9)  # High burst rate
        hold_time_variance = np.random.normal(600, 150)  # High variance
        inter_key_variance = np.random.normal(1200, 300)  # High variance
        
        data.append([
            typing_speed, avg_key_hold_time, pause_duration,
            backspace_count, burst_typing_rate, hold_time_variance,
            inter_key_variance, "Angry"
        ])
    
    # Generate Stressed samples (33%)
    for _ in range(n_samples // 3):
        typing_speed = np.random.normal(320, 35)  # Fast
        avg_key_hold_time = np.random.normal(75, 20)  # Moderate holds
        pause_duration = np.random.normal(130, 40)  # Variable pauses
        backspace_count = np.random.randint(2, 8)  # Moderate backspaces
        burst_typing_rate = np.random.uniform(0.5, 0.75)  # Moderate bursts
        hold_time_variance = np.random.normal(400, 100)  # Moderate variance
        inter_key_variance = np.random.normal(700, 200)  # Moderate variance
        
        data.append([
            typing_speed, avg_key_hold_time, pause_duration,
            backspace_count, burst_typing_rate, hold_time_variance,
            inter_key_variance, "Stressed"
        ])
    
    # Generate Neutral samples (33%)
    for _ in range(n_samples // 3):
        typing_speed = np.random.normal(240, 30)  # Moderate speed
        avg_key_hold_time = np.random.normal(90, 15)  # Normal holds
        pause_duration = np.random.normal(160, 30)  # Normal pauses
        backspace_count = np.random.randint(0, 4)  # Few backspaces
        burst_typing_rate = np.random.uniform(0.2, 0.45)  # Low bursts
        hold_time_variance = np.random.normal(200, 50)  # Low variance
        inter_key_variance = np.random.normal(350, 100)  # Low variance
        
        data.append([
            typing_speed, avg_key_hold_time, pause_duration,
            backspace_count, burst_typing_rate, hold_time_variance,
            inter_key_variance, "Neutral"
        ])
    
    columns = [
        'typing_speed', 'avg_key_hold_time', 'pause_duration',
        'backspace_count', 'burst_typing_rate', 'hold_time_variance',
        'inter_key_variance', 'mood'
    ]
    
    df = pd.DataFrame(data, columns=columns)
    return df.sample(frac=1).reset_index(drop=True)  # Shuffle


def train_model():
    """Train RandomForest classifier on synthetic data"""
    print("🔨 Generating synthetic training data...")
    df = generate_synthetic_data(n_samples=1200)
    
    print(f"📊 Dataset shape: {df.shape}")
    print(f"📈 Class distribution:\n{df['mood'].value_counts()}")
    
    # Split features and labels
    X = df.drop('mood', axis=1)
    y = df['mood']
    
    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\n🎯 Training RandomForest classifier...")
    
    # Train model
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        random_state=42,
        class_weight='balanced'
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\n✅ Model trained successfully!")
    print(f"🎯 Accuracy: {accuracy:.2%}")
    print(f"\n📋 Classification Report:")
    print(classification_report(y_test, y_pred))
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': X.columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print(f"\n🔍 Feature Importance:")
    print(feature_importance)
    
    # Save model
    model_dir = "../models"
    os.makedirs(model_dir, exist_ok=True)
    model_path = os.path.join(model_dir, "mood_model.pkl")
    
    joblib.dump(model, model_path)
    print(f"\n💾 Model saved to {model_path}")
    
    return model


if __name__ == "__main__":
    print("=" * 60)
    print("EmotionSpeak - Mood Prediction Model Training")
    print("=" * 60)
    train_model()
    print("\n✨ Training complete!")
