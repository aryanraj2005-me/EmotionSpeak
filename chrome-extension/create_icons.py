"""
Simple icon generator for EmotionSpeak Chrome Extension
Creates placeholder icons if you don't have image editing software
"""
from PIL import Image, ImageDraw, ImageFont
import os

def create_icon(size, filename):
    """Create a simple icon with EmotionSpeak branding"""
    img = Image.new('RGB', (size, size), color='#667eea')
    draw = ImageDraw.Draw(img)
    
    for y in range(size):
        color_val = int(102 + (118 - 102) * (y / size))
        draw.line([(0, y), (size, y)], fill=(color_val, 126, 234))
    
    try:
        font_size = size // 3
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            font = ImageFont.load_default()
        
        text = "ES"
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        position = ((size - text_width) // 2, (size - text_height) // 2 - size // 10)
        
        shadow_offset = max(1, size // 32)
        draw.text((position[0] + shadow_offset, position[1] + shadow_offset), text, 
                 fill=(0, 0, 0, 128), font=font)
        draw.text(position, text, fill='white', font=font)
    except Exception as e:
        print(f"Note: Could not add text to icon: {e}")
    
    img.save(filename, 'PNG')
    print(f"✅ Created {filename}")

if __name__ == "__main__":
    print("🎨 Creating EmotionSpeak icons...")
    
    create_icon(16, "icon16.png")
    create_icon(48, "icon48.png")
    create_icon(128, "icon128.png")
    
    print("\n✨ All icons created successfully!")
    print("You can now load the Chrome extension.")
