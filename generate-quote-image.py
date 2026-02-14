#!/usr/bin/env python3
"""
Generate daily quote images for Instagram using Pillow
- Black color theme (matching masterclass refinement)
- 1080x1350px format (4:5 portrait)
- Outputs image + caption
"""

from PIL import Image, ImageDraw, ImageFont
import json
import random
import datetime
import textwrap
from pathlib import Path

QUOTES_FILE = '/data/.openclaw/workspace/daily-quotes-system/quotes-database.json'
OUTPUT_DIR = '/data/.openclaw/workspace/daily-quotes-system/output'

# Instagram dimensions
WIDTH = 1080
HEIGHT = 1350

# Black theme colors (matching masterclass refinement)
COLORS = {
    'background': (0, 0, 0),  # Pure black
    'text': (255, 255, 255),  # White
    'accent': (255, 167, 0),  # Orange/gold accent
    'gray': (128, 128, 128)  # Subtle gray for accents
}

def load_quotes():
    """Load quotes from database"""
    with open(QUOTES_FILE, 'r') as f:
        return json.load(f)

def get_todays_quote(quotes):
    """Get a quote for today (deterministic based on date)"""
    today = datetime.date.today()
    # Use date as seed for deterministic selection
    random.seed(today.toordinal())
    quote = random.choice(quotes)
    random.seed()  # Reset seed
    return quote

def get_font(size, bold=False):
    """Get font (try multiple paths)"""
    font_paths = [
        # Try different system font locations
        f"/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        f"/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf" if bold else "/usr/share/fonts/truetype/ubuntu/Ubuntu-R.ttf",
    ]
    
    for path in font_paths:
        try:
            return ImageFont.truetype(path, size)
        except:
            continue
    
    # Fallback to default
    return ImageFont.load_default()

def wrap_text(text, font, max_width, draw):
    """Wrap text to fit within max_width"""
    lines = []
    words = text.split(' ')
    current_line = []
    
    for word in words:
        test_line = ' '.join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        width = bbox[2] - bbox[0]
        
        if width <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
    
    if current_line:
        lines.append(' '.join(current_line))
    
    return lines

def create_quote_image(quote_data, output_path):
    """Create quote image with black theme"""
    
    # Create image
    img = Image.new('RGB', (WIDTH, HEIGHT), COLORS['background'])
    draw = ImageDraw.Draw(img)
    
    # Load fonts
    quote_font = get_font(56, bold=True)  # Large, bold for quote
    author_font = get_font(32, bold=False)  # Medium for author
    logo_font = get_font(24, bold=False)  # Small for logo
    
    # Wrap quote text
    max_text_width = WIDTH - 120  # 60px margin on each side
    quote_text = f'"{quote_data["quote"]}"'
    quote_lines = wrap_text(quote_text, quote_font, max_text_width, draw)
    
    # Calculate total quote height
    line_height = 70  # Spacing between lines
    total_quote_height = len(quote_lines) * line_height
    
    # Calculate starting Y position (center the quote block)
    start_y = (HEIGHT - total_quote_height - 150) // 2  # 150px reserved for author
    
    # Draw quote lines
    y_position = start_y
    for line in quote_lines:
        bbox = draw.textbbox((0, 0), line, font=quote_font)
        text_width = bbox[2] - bbox[0]
        x_position = (WIDTH - text_width) // 2  # Center horizontally
        
        draw.text(
            (x_position, y_position),
            line,
            font=quote_font,
            fill=COLORS['text']
        )
        y_position += line_height
    
    # Draw author (below quote, accent color)
    author_text = f"— {quote_data['author']}"
    bbox = draw.textbbox((0, 0), author_text, font=author_font)
    author_width = bbox[2] - bbox[0]
    author_x = (WIDTH - author_width) // 2
    author_y = y_position + 40
    
    draw.text(
        (author_x, author_y),
        author_text,
        font=author_font,
        fill=COLORS['accent']
    )
    
    # Draw subtle logo/branding at bottom
    logo_text = "@elite.systemsai"
    bbox = draw.textbbox((0, 0), logo_text, font=logo_font)
    logo_width = bbox[2] - bbox[0]
    logo_x = (WIDTH - logo_width) // 2
    logo_y = HEIGHT - 60
    
    draw.text(
        (logo_x, logo_y),
        logo_text,
        font=logo_font,
        fill=COLORS['gray']
    )
    
    # Optional: Add subtle top accent line
    draw.rectangle(
        [(WIDTH//2 - 150, 100), (WIDTH//2 + 150, 105)],
        fill=COLORS['accent']
    )
    
    # Save image
    img.save(output_path, 'PNG', quality=95)
    print(f"✅ Quote image created: {output_path}")

def main():
    print("🦞 Daily Quote Post Generator\n")
    print("="*60)
    
    # Create output directory
    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    
    # Load quotes and get today's
    quotes = load_quotes()
    quote = get_todays_quote(quotes)
    
    today = datetime.date.today().strftime('%Y-%m-%d')
    
    print(f"📅 Date: {today}")
    print(f"💬 Quote: \"{quote['quote'][:60]}...\"")
    print(f"🎨 Theme: {quote['theme']}\n")
    
    # Generate file paths
    image_path = f"{OUTPUT_DIR}/quote_{today}.png"
    caption_path = f"{OUTPUT_DIR}/quote_{today}_caption.txt"
    
    # Create quote image
    print("🎨 Generating quote image...")
    create_quote_image(quote, image_path)
    
    # Save caption
    with open(caption_path, 'w') as f:
        f.write(quote['caption'])
    print(f"✅ Caption saved: {caption_path}")
    
    print("\n" + "="*60)
    print("🎉 Daily quote post ready!")
    print(f"📸 Image: {image_path}")
    print(f"📝 Caption: {caption_path}")
    print(f"\n💡 Full quote: {quote['quote']}")
    print(f"🎯 Theme: {quote['theme']}")
    
    # Display caption preview
    print("\n📝 Caption preview:")
    print("-" * 60)
    print(quote['caption'])
    print("-" * 60)
    
    return image_path, caption_path

if __name__ == '__main__':
    main()
