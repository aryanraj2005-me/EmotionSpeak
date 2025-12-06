"""
Keystroke Feature Extractor
Converts raw keystroke data into ML features
"""
import numpy as np
from typing import List, Dict


class KeystrokeFeatureExtractor:
    """Extract features from keystroke timing data"""
    
    def extract_features(self, keystrokes: List[Dict]) -> Dict[str, float]:
        """
        Extract typing pattern features from keystroke data
        
        Features:
        - typing_speed: characters per minute
        - avg_key_hold_time: average time key is held down (ms)
        - pause_duration: average time between keystrokes (ms)
        - backspace_count: number of backspaces
        - burst_typing_rate: ratio of fast typing bursts
        - hold_time_variance: variance in key hold times
        - inter_key_variance: variance in inter-key intervals
        """
        if len(keystrokes) < 2:
            return self._default_features()
        
        features = {}
        
        # Calculate key hold times (keyup - keydown)
        hold_times = []
        inter_key_intervals = []
        backspace_count = 0
        
        for i, ks in enumerate(keystrokes):
            hold_time = ks['keyupTime'] - ks['keydownTime']
            hold_times.append(hold_time)
            
            if ks.get('isBackspace', False):
                backspace_count += 1
            
            # Inter-key interval (time between key presses)
            if i > 0:
                interval = ks['keydownTime'] - keystrokes[i-1]['keydownTime']
                inter_key_intervals.append(interval)
        
        # Feature 1: Typing speed (chars per minute)
        total_time = keystrokes[-1]['keyupTime'] - keystrokes[0]['keydownTime']
        typing_speed = (len(keystrokes) / total_time) * 60000 if total_time > 0 else 0
        features['typing_speed'] = typing_speed
        
        # Feature 2: Average key hold time (ms)
        features['avg_key_hold_time'] = np.mean(hold_times) if hold_times else 0
        
        # Feature 3: Average pause duration (ms)
        features['pause_duration'] = np.mean(inter_key_intervals) if inter_key_intervals else 0
        
        # Feature 4: Backspace count
        features['backspace_count'] = backspace_count
        
        # Feature 5: Burst typing rate (% of intervals < 100ms)
        burst_count = sum(1 for i in inter_key_intervals if i < 100)
        features['burst_typing_rate'] = burst_count / len(inter_key_intervals) if inter_key_intervals else 0
        
        # Feature 6: Hold time variance
        features['hold_time_variance'] = np.var(hold_times) if len(hold_times) > 1 else 0
        
        # Feature 7: Inter-key interval variance
        features['inter_key_variance'] = np.var(inter_key_intervals) if len(inter_key_intervals) > 1 else 0
        
        return features
    
    def _default_features(self) -> Dict[str, float]:
        """Return default neutral features"""
        return {
            'typing_speed': 200.0,
            'avg_key_hold_time': 80.0,
            'pause_duration': 150.0,
            'backspace_count': 0,
            'burst_typing_rate': 0.3,
            'hold_time_variance': 100.0,
            'inter_key_variance': 200.0
        }
    
    def features_to_array(self, features: Dict[str, float]) -> np.ndarray:
        """Convert feature dict to array for ML model"""
        feature_order = [
            'typing_speed',
            'avg_key_hold_time',
            'pause_duration',
            'backspace_count',
            'burst_typing_rate',
            'hold_time_variance',
            'inter_key_variance'
        ]
        return np.array([features[f] for f in feature_order]).reshape(1, -1)
