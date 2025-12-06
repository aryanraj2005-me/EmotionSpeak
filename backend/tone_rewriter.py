"""
Tone Rewriter using LLM API
Rewrites text in calm/professional tone
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Try to import OpenAI - handle both old and new API versions
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
    NEW_API = True
except ImportError:
    try:
        import openai
        OPENAI_AVAILABLE = True
        NEW_API = False
    except ImportError:
        OPENAI_AVAILABLE = False
        NEW_API = False


class ToneRewriter:
    """Rewrite text using OpenAI API to calm/professional tone"""
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.client = None
        
        if self.api_key and OPENAI_AVAILABLE:
            try:
                if NEW_API:
                    self.client = OpenAI(api_key=self.api_key)
                else:
                    openai.api_key = self.api_key
                print("✅ OpenAI API configured")
            except Exception as e:
                print(f"⚠️  Error configuring OpenAI API: {e}")
                print("ℹ️  Tone rewriting will use fallback method")
        else:
            if not OPENAI_AVAILABLE:
                print("⚠️  OpenAI package not installed")
            else:
                print("⚠️  OPENAI_API_KEY not found in .env file")
            print("ℹ️  Tone rewriting will use fallback method")
    
    async def rewrite(self, text: str, mood: str) -> str:
        """
        Rewrite text in calm and professional tone
        Falls back to simple rewrite if API not configured
        """
        if not text.strip():
            return text
        
        if self.api_key:
            return await self._rewrite_with_llm(text, mood)
        else:
            return self._rewrite_fallback(text, mood)
    
    async def _rewrite_with_llm(self, text: str, mood: str) -> str:
        """Rewrite using OpenAI API"""
        try:
            # Create prompt based on mood
            if mood == "Angry":
                instruction = "Rewrite the following text in a calm, composed, and professional tone. Remove any aggressive or angry language while preserving the core message."
            elif mood == "Stressed":
                instruction = "Rewrite the following text in a calm, reassuring, and professional tone. Reduce urgency and anxiety while maintaining clarity."
            else:
                instruction = "Rewrite the following text in a polished and professional tone while keeping the original meaning."
            
            messages = [
                {"role": "system", "content": "You are a professional communication assistant that helps rewrite messages in a calm, professional tone."},
                {"role": "user", "content": f"{instruction}\n\nOriginal text: {text}"}
            ]
            
            # Call OpenAI API - handle both old and new API versions
            if NEW_API and self.client:
                response = self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=messages,
                    temperature=0.7,
                    max_tokens=500
                )
                rewritten = response.choices[0].message.content.strip()
            elif not NEW_API:
                import openai
                response = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=messages,
                    temperature=0.7,
                    max_tokens=500
                )
                rewritten = response.choices[0].message.content.strip()
            else:
                return self._rewrite_fallback(text, mood)
            
            return rewritten
        
        except Exception as e:
            print(f"Error calling OpenAI API: {e}")
            return self._rewrite_fallback(text, mood)
    
    def _rewrite_fallback(self, text: str, mood: str) -> str:
        """
        Simple rule-based rewriting as fallback
        Applies basic text transformations
        """
        rewritten = text
        
        # Remove excessive punctuation
        rewritten = rewritten.replace('!!!', '.').replace('!!', '.')
        rewritten = rewritten.replace('???', '?').replace('??', '?')
        
        # Replace aggressive words with calmer alternatives
        aggressive_words = {
            'ASAP': 'at your earliest convenience',
            'IMMEDIATELY': 'soon',
            'URGENT': 'important',
            'never': 'rarely',
            'always': 'often',
            'hate': 'dislike',
            'terrible': 'suboptimal',
            'awful': 'not ideal',
            'stupid': 'inefficient',
            'ridiculous': 'unusual',
            'insane': 'surprising',
        }
        
        for word, replacement in aggressive_words.items():
            rewritten = rewritten.replace(word, replacement)
            rewritten = rewritten.replace(word.lower(), replacement)
            rewritten = rewritten.replace(word.upper(), replacement.upper())
        
        # Convert to sentence case if all caps
        if rewritten.isupper() and len(rewritten) > 10:
            rewritten = rewritten.capitalize()
        
        # Add polite framing based on mood
        if mood == "Angry":
            if not rewritten.endswith('.') and not rewritten.endswith('?'):
                rewritten += '.'
            rewritten = f"I would like to address this: {rewritten}"
        elif mood == "Stressed":
            if not rewritten.endswith('.') and not rewritten.endswith('?'):
                rewritten += '.'
            rewritten = f"I wanted to mention: {rewritten}"
        
        return rewritten
    
    def is_configured(self) -> bool:
        """Check if LLM API is configured"""
        return self.api_key is not None and (self.client is not None or (not NEW_API and OPENAI_AVAILABLE))
