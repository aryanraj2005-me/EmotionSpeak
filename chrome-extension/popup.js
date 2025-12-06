/**
 * EmotionSpeak Chrome Extension - Popup Script
 * Handles UI updates and communication with backend
 */

const API_CONFIG = {
    model1: {
        name: 'Model 1',
        baseUrl: 'https://drastically-nongelatinizing-mozell.ngrok-free.dev',
        enabled: true
    },
    model2: {
        name: 'Model 2',
        baseUrl: 'http://localhost:8000', // TODO: Add your second API URL
        enabled: true
    },
    model3: {
        name: 'Model 3',
        baseUrl: '', // TODO: Add your third API URL
        enabled: false
    }
};

async function getAPIBase() {
    const result = await chrome.storage.local.get(['selectedAPI']);
    if (result.selectedAPI) {
        return result.selectedAPI;
    }
    
    const enabledAPIs = Object.values(API_CONFIG).filter(api => api.enabled && api.baseUrl);
    return enabledAPIs.length > 0 ? enabledAPIs[0].baseUrl : 'http://localhost:8001';
}

const MOOD_CONFIG = {
    'Angry': { emoji: '😠', color: '#ef4444' },
    'Stressed': { emoji: '😰', color: '#f59e0b' },
    'Neutral': { emoji: '😐', color: '#10b981' }
};

const statusDot = document.getElementById('statusDot');
const statusText = document.getElementById('statusText');
const moodEmoji = document.getElementById('moodEmoji');
const moodLabel = document.getElementById('moodLabel');
const confidenceFill = document.getElementById('confidenceFill');
const confidenceText = document.getElementById('confidenceText');
const typingSpeed = document.getElementById('typingSpeed');
const backspaceCount = document.getElementById('backspaceCount');
const charCount = document.getElementById('charCount');
const rewriteBtn = document.getElementById('rewriteBtn');
const clearBtn = document.getElementById('clearBtn');
const rewriteSection = document.getElementById('rewriteSection');
const rewrittenMessage = document.getElementById('rewrittenMessage');
const copyBtn = document.getElementById('copyBtn');

let currentMood = 'Neutral';
let currentText = '';

async function checkConnection() {
    try {
        const apiBase = await getAPIBase();
        
        const headers = {};
        if (apiBase.includes('ngrok-free.dev') || apiBase.includes('ngrok.io')) {
            headers['ngrok-skip-browser-warning'] = 'true';
        }
        
        const response = await fetch(`${apiBase}/health`, { headers });
        if (response.ok) {
            statusDot.className = 'status-dot connected';
            const apiName = Object.values(API_CONFIG).find(api => api.baseUrl === apiBase)?.name || 'API';
            statusText.textContent = `Connected (${apiName})`;
            return true;
        }
    } catch (error) {
        statusDot.className = 'status-dot disconnected';
        statusText.textContent = 'Backend offline';
        return false;
    }
}

async function loadStoredData() {
    try {
        const result = await chrome.storage.local.get([
            'keystrokes', 'text', 'mood', 'confidence', 'features'
        ]);
        
        if (result.keystrokes && result.keystrokes.length > 0) {
            currentText = result.text || '';
            updateMoodDisplay(result.mood || 'Neutral', result.confidence || 0.5);
            updateStats(result.features || {}, currentText);
            
            if (currentText.trim().length > 0) {
                rewriteBtn.disabled = false;
            }
        } else {
            updateMoodDisplay('Neutral', 0.5);
        }
    } catch (error) {
        console.error('Error loading data:', error);
    }
}

function updateMoodDisplay(mood, confidence) {
    currentMood = mood;
    const config = MOOD_CONFIG[mood] || MOOD_CONFIG['Neutral'];
    
    moodEmoji.textContent = config.emoji;
    moodLabel.textContent = mood;
    moodLabel.style.color = config.color;
    
    const confidencePercent = Math.round(confidence * 100);
    confidenceFill.style.width = `${confidencePercent}%`;
    confidenceFill.style.backgroundColor = config.color;
    confidenceText.textContent = `${confidencePercent}% confidence`;
}

function updateStats(features, text) {
    if (features.typing_speed) {
        typingSpeed.textContent = `${Math.round(features.typing_speed)} cpm`;
    }
    
    if (features.backspace_count !== undefined) {
        backspaceCount.textContent = features.backspace_count;
    }
    
    charCount.textContent = text.length;
}

async function rewriteText() {
    if (!currentText.trim()) {
        alert('No text to rewrite');
        return;
    }
    
    rewriteBtn.disabled = true;
    rewriteBtn.textContent = '⏳ Rewriting...';
    
    try {
        const apiBase = await getAPIBase();
        
        const headers = { 'Content-Type': 'application/json' };
        if (apiBase.includes('ngrok-free.dev') || apiBase.includes('ngrok.io')) {
            headers['ngrok-skip-browser-warning'] = 'true';
        }
        
        const response = await fetch(`${apiBase}/rewrite`, {
            method: 'POST',
            headers: headers,
            body: JSON.stringify({
                text: currentText,
                mood: currentMood
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            rewrittenMessage.textContent = data.rewritten;
            rewriteSection.style.display = 'block';
        } else {
            alert('Error rewriting text. Please try again.');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to connect to backend. Is it running?');
    } finally {
        rewriteBtn.disabled = false;
        rewriteBtn.textContent = '✨ Calm Rewrite';
    }
}

function copyRewrittenText() {
    navigator.clipboard.writeText(rewrittenMessage.textContent).then(() => {
        copyBtn.textContent = '✅ Copied!';
        setTimeout(() => {
            copyBtn.textContent = '📋 Copy';
        }, 2000);
    });
}

async function clearData() {
    await chrome.storage.local.clear();
    currentText = '';
    currentMood = 'Neutral';
    
    updateMoodDisplay('Neutral', 0.5);
    typingSpeed.textContent = '--';
    backspaceCount.textContent = '--';
    charCount.textContent = '--';
    rewriteSection.style.display = 'none';
    rewriteBtn.disabled = true;
}

chrome.storage.onChanged.addListener((changes, namespace) => {
    if (namespace === 'local') {
        loadStoredData();
    }
});

rewriteBtn.addEventListener('click', rewriteText);
clearBtn.addEventListener('click', clearData);
copyBtn.addEventListener('click', copyRewrittenText);

checkConnection();
loadStoredData();

setInterval(checkConnection, 5000);
