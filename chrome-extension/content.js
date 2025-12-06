
const API_CONFIG = {
    model1: {
        name: 'Model 1',
        baseUrl: 'https://drastically-nongelatinizing-mozell.ngrok-free.dev',
        enabled: true
    },
    model2: {
        name: 'Model 2',
        baseUrl: 'http://localhost:8000', // second API URL
        enabled: true
    },
    model3: {
        name: 'Model 3',
        baseUrl: '', // third API URL
        enabled: false
    }
};

async function getAPIBase() {
    if (!isExtensionContextValid()) {
        console.warn('⚠️ EmotionSpeak: Extension context invalidated. Using default API from config.');
        const enabledAPIs = Object.values(API_CONFIG).filter(api => api.enabled && api.baseUrl);
        return enabledAPIs.length > 0 ? enabledAPIs[0].baseUrl : 'http://localhost:8001';
    }
    
    try {
        const result = await chrome.storage.local.get(['selectedAPI']);
        if (result && result.selectedAPI) {
            return result.selectedAPI;
        }
    } catch (error) {
        const errorMsg = error.message || error.toString() || '';
        if (errorMsg.includes('Extension context invalidated') || 
            errorMsg.includes('context invalidated')) {
            console.warn('⚠️ EmotionSpeak: Extension context invalidated when getting API base');
        }
    }
    
    const enabledAPIs = Object.values(API_CONFIG).filter(api => api.enabled && api.baseUrl);
    return enabledAPIs.length > 0 ? enabledAPIs[0].baseUrl : 'http://localhost:8001';
}

let API_BASE = 'https://drastically-nongelatinizing-mozell.ngrok-free.dev';
getAPIBase().then(url => {
    API_BASE = url;
    console.log('🎭 EmotionSpeak: Using API:', API_BASE);
}).catch(error => {
    if (error.message && !error.message.includes('Extension context invalidated')) {
        console.error('Error initializing API base:', error);
    }
});

let keystrokes = [];
let currentText = '';
let isTracking = false;
let activeElement = null;
let analysisTimeout = null;

console.log('🎭 EmotionSpeak: Content script loaded');

function attachListeners() {
    const inputElements = document.querySelectorAll('input[type="text"], input[type="email"], textarea, [contenteditable="true"]');
    
    inputElements.forEach(element => {
        if (!element.dataset.emotionspeakAttached) {
            element.addEventListener('focus', handleFocus);
            element.addEventListener('blur', handleBlur);
            element.addEventListener('keydown', handleKeyDown);
            element.addEventListener('keyup', handleKeyUp);
            element.dataset.emotionspeakAttached = 'true';
        }
    });
}

function handleFocus(event) {
    isTracking = true;
    activeElement = event.target;
    keystrokes = [];
    currentText = '';
    console.log('🎯 EmotionSpeak: Started tracking');
}

function handleBlur(event) {
    if (keystrokes.length > 0) {
        analyzeKeystrokes();
    }
}

function handleKeyDown(event) {
    if (!isTracking) return;
    
    const keystroke = {
        key: event.key,
        keydownTime: Date.now(),
        keyupTime: null,
        isBackspace: event.key === 'Backspace'
    };
    
    keystrokes.push(keystroke);
    
    clearTimeout(analysisTimeout);
    analysisTimeout = setTimeout(() => {
        if (keystrokes.length >= 5) {
            analyzeKeystrokes();
        }
    }, 2000);
}

function handleKeyUp(event) {
    if (!isTracking || keystrokes.length === 0) return;
    
    const lastKeystroke = keystrokes[keystrokes.length - 1];
    if (lastKeystroke && lastKeystroke.key === event.key && !lastKeystroke.keyupTime) {
        lastKeystroke.keyupTime = Date.now();
    }
    
    if (activeElement) {
        currentText = activeElement.value || activeElement.innerText || '';
    }
}

function isExtensionContextValid() {
    try {
        if (typeof chrome === 'undefined' || typeof chrome.runtime === 'undefined') {
            return false;
        }
        const id = chrome.runtime.id;
        return id !== undefined && id !== null;
    } catch (error) {
        return false;
    }
}

function isInvalidatedContextError(error) {
    if (!error) return false;
    const errorStr = error.toString() + ' ' + (error.message || '');
    return errorStr.includes('Extension context invalidated') ||
           errorStr.includes('context invalidated') ||
           errorStr.includes('ExtensionContextInvalidatedError');
}

async function analyzeKeystrokes() {
    try {
        if (!isExtensionContextValid()) {
            return; // Silently return if context is invalid
        }
        
        if (keystrokes.length < 2) {
            return;
        }
        
        const validKeystrokes = keystrokes.filter(ks => ks.keyupTime !== null);
        
        if (validKeystrokes.length < 2) {
            return;
        }
        
        console.log(`📊 EmotionSpeak: Analyzing ${validKeystrokes.length} keystrokes`);
        
        try {
        if (!isExtensionContextValid()) {
            console.warn('⚠️ EmotionSpeak: Extension context invalidated before API call.');
            return;
        }
        
        const apiBase = await getAPIBase();
        
        const headers = {
            'Content-Type': 'application/json',
        };
        
        if (apiBase.includes('ngrok-free.dev') || apiBase.includes('ngrok.io')) {
            headers['ngrok-skip-browser-warning'] = 'true';
        }
        
        console.log(`🌐 EmotionSpeak: Calling API: ${apiBase}/analyze`);
        
        if (!isExtensionContextValid()) {
            console.warn('⚠️ EmotionSpeak: Extension context invalidated. Skipping API call.');
            return;
        }
        
        const requestData = {
            keystrokes: validKeystrokes,
            text: currentText
        };
        
        const response = await fetch(`${apiBase}/analyze`, {
            method: 'POST',
            headers: headers,
            body: JSON.stringify(requestData)
        });
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error(`❌ EmotionSpeak: API returned error ${response.status}:`, errorText);
            throw new Error(`API error: ${response.status} - ${errorText}`);
        }
        
        const data = await response.json();
        console.log('✅ EmotionSpeak: Mood detected:', data.mood, `(${data.confidence})`);
        
        if (!isExtensionContextValid()) {
            console.warn('⚠️ EmotionSpeak: Extension context invalidated after API call. Skipping storage.');

            showNotification(data.mood, data.confidence);
            return;
        }
        
        try {
            await chrome.storage.local.set({
                keystrokes: validKeystrokes,
                text: currentText,
                mood: data.mood,
                confidence: data.confidence,
                features: data.features,
                timestamp: Date.now()
            });
        } catch (storageError) {
            const errorMsg = storageError.message || storageError.toString() || '';
            if (errorMsg.includes('Extension context invalidated') || 
                errorMsg.includes('context invalidated') ||
                !isExtensionContextValid()) {
                console.warn('⚠️ EmotionSpeak: Extension context invalidated during storage.');
            } else {
                console.error('❌ EmotionSpeak: Storage error:', storageError);
            }
        }
        
        showNotification(data.mood, data.confidence);
        
        } catch (error) {
            if (isInvalidatedContextError(error) || !isExtensionContextValid()) {
                return;
            }
            
            console.error('❌ EmotionSpeak: Error analyzing keystrokes:', error);
            console.error('   Error details:', {
                name: error.name,
                message: error.message,
                stack: error.stack
            });
            
            if (isExtensionContextValid()) {
                showErrorNotification(error.message);
            }
        }
    } catch (outerError) {
        if (isInvalidatedContextError(outerError)) {
            return;
        }
        console.warn('⚠️ EmotionSpeak: Unexpected error:', outerError);
    }
}

function showNotification(mood, confidence) {
    const existing = document.getElementById('emotionspeak-notification');
    if (existing) {
        existing.remove();
    }
    
    const notification = document.createElement('div');
    notification.id = 'emotionspeak-notification';
    notification.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 12px 20px;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        z-index: 10000;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        font-size: 14px;
        animation: slideIn 0.3s ease-out;
    `;
    
    const moodEmojis = {
        'Angry': '😠',
        'Stressed': '😰',
        'Neutral': '😊'
    };
    
    notification.innerHTML = `
        <div style="display: flex; align-items: center; gap: 10px;">
            <span style="font-size: 20px;">${moodEmojis[mood] || '😐'}</span>
            <div>
                <div style="font-weight: 600;">Mood: ${mood}</div>
                <div style="font-size: 12px; opacity: 0.9;">Confidence: ${Math.round(confidence * 100)}%</div>
            </div>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideIn {
            from {
                transform: translateX(400px);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
    `;
    document.head.appendChild(style);
    
    setTimeout(() => {
        notification.style.animation = 'slideIn 0.3s ease-out reverse';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

function showErrorNotification(message) {
    const existing = document.getElementById('emotionspeak-notification');
    if (existing) {
        existing.remove();
    }
    
    const notification = document.createElement('div');
    notification.id = 'emotionspeak-notification';
    notification.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        color: white;
        padding: 12px 20px;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        z-index: 10000;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        font-size: 14px;
        animation: slideIn 0.3s ease-out;
        max-width: 300px;
    `;
    
    notification.innerHTML = `
        <div style="display: flex; align-items: center; gap: 10px;">
            <span style="font-size: 20px;">⚠️</span>
            <div>
                <div style="font-weight: 600;">API Error</div>
                <div style="font-size: 12px; opacity: 0.9;">${message.substring(0, 50)}...</div>
            </div>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideIn 0.3s ease-out reverse';
        setTimeout(() => notification.remove(), 300);
    }, 5000);
}

attachListeners();

const observer = new MutationObserver(() => {
    attachListeners();
});

observer.observe(document.body, {
    childList: true,
    subtree: true
});

try {
    chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
        try {
            if (request.action === 'getKeystrokes') {
                sendResponse({
                    keystrokes: keystrokes,
                    text: currentText
                });
            }
        } catch (error) {
            console.error('Error in message listener:', error);
        }
        return true;
    });
} catch (error) {
    if (!error.message || !error.message.includes('Extension context invalidated')) {
        console.error('Failed to set up message listener:', error);
    }
}
