#!/usr/bin/env python3
"""
Generate daily quote post for Instagram
- Black color theme (matching masterclass refinement)
- 1080x1350px format (4:5 portrait)
- Outputs image + caption
"""

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import json
import random
import datetime
import os
from pathlib import Path

SERVICE_ACCOUNT_FILE = '/data/.openclaw/workspace/google-service-account.json'
QUOTES_FILE = '/data/.openclaw/workspace/daily-quotes-system/quotes-database.json'
OUTPUT_DIR = '/data/.openclaw/workspace/daily-quotes-system/output'
SCOPES = [
    'https://www.googleapis.com/auth/presentations',
    'https://www.googleapis.com/auth/drive'
]

# Black theme colors (matching masterclass refinement)
COLORS = {
    'background': {'red': 0.0, 'green': 0.0, 'blue': 0.0},  # Pure black
    'text': {'red': 1.0, 'green': 1.0, 'blue': 1.0},  # White
    'accent': {'red': 1.0, 'green': 0.655, 'blue': 0.0}  # Orange/gold accent
}

def get_services():
    """Initialize Google API services"""
    creds = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    slides_service = build('slides', 'v1', credentials=creds)
    drive_service = build('drive', 'v3', credentials=creds)
    return slides_service, drive_service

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

def create_presentation(slides_service, title):
    """Create a new presentation"""
    presentation = slides_service.presentations().create(
        body={'title': title}
    ).execute()
    return presentation['presentationId']

def create_quote_slide(slides_service, presentation_id, quote_data):
    """Create a single quote slide with black theme"""
    
    # Get the first (blank) slide ID
    presentation = slides_service.presentations().get(
        presentationId=presentation_id
    ).execute()
    
    slide_id = presentation['slides'][0]['objectId']
    
    requests = []
    
    # Set slide background to black
    requests.append({
        'updatePageProperties': {
            'objectId': slide_id,
            'fields': 'pageBackgroundFill',
            'pageProperties': {
                'pageBackgroundFill': {
                    'solidFill': {
                        'color': COLORS['background']
                    }
                }
            }
        }
    })
    
    # Create quote text box (centered, large)
    quote_box_id = f'quote_text_{slide_id}'
    requests.append({
        'createShape': {
            'objectId': quote_box_id,
            'shapeType': 'TEXT_BOX',
            'elementProperties': {
                'pageObjectId': slide_id,
                'size': {
                    'width': {'magnitude': 540, 'unit': 'PT'},  # ~720px at 96dpi
                    'height': {'magnitude': 405, 'unit': 'PT'}  # ~540px
                },
                'transform': {
                    'scaleX': 1,
                    'scaleY': 1,
                    'translateX': 90,  # Center horizontally
                    'translateY': 150,  # Center vertically
                    'unit': 'PT'
                }
            }
        }
    })
    
    # Insert quote text
    requests.append({
        'insertText': {
            'objectId': quote_box_id,
            'text': f'"{quote_data["quote"]}"'
        }
    })
    
    # Style quote text (white, centered, large font)
    requests.append({
        'updateTextStyle': {
            'objectId': quote_box_id,
            'fields': 'foregroundColor,fontSize,bold,fontFamily',
            'style': {
                'foregroundColor': {
                    'opaqueColor': COLORS['text']
                },
                'fontSize': {'magnitude': 36, 'unit': 'PT'},
                'bold': True,
                'fontFamily': 'Montserrat'
            },
            'textRange': {'type': 'ALL'}
        }
    })
    
    # Center align quote
    requests.append({
        'updateParagraphStyle': {
            'objectId': quote_box_id,
            'fields': 'alignment',
            'style': {
                'alignment': 'CENTER'
            },
            'textRange': {'type': 'ALL'}
        }
    })
    
    # Create author text box (bottom center, accent color)
    author_box_id = f'author_text_{slide_id}'
    requests.append({
        'createShape': {
            'objectId': author_box_id,
            'shapeType': 'TEXT_BOX',
            'elementProperties': {
                'pageObjectId': slide_id,
                'size': {
                    'width': {'magnitude': 540, 'unit': 'PT'},
                    'height': {'magnitude': 60, 'unit': 'PT'}
                },
                'transform': {
                    'scaleX': 1,
                    'scaleY': 1,
                    'translateX': 90,
                    'translateY': 450,
                    'unit': 'PT'
                }
            }
        }
    })
    
    # Insert author
    requests.append({
        'insertText': {
            'objectId': author_box_id,
            'text': f'— {quote_data["author"]}'
        }
    })
    
    # Style author (accent color, centered)
    requests.append({
        'updateTextStyle': {
            'objectId': author_box_id,
            'fields': 'foregroundColor,fontSize,fontFamily',
            'style': {
                'foregroundColor': {
                    'opaqueColor': COLORS['accent']
                },
                'fontSize': {'magnitude': 18, 'unit': 'PT'},
                'fontFamily': 'Montserrat'
            },
            'textRange': {'type': 'ALL'}
        }
    })
    
    # Center align author
    requests.append({
        'updateParagraphStyle': {
            'objectId': author_box_id,
            'fields': 'alignment',
            'style': {
                'alignment': 'CENTER'
            },
            'textRange': {'type': 'ALL'}
        }
    })
    
    # Execute all requests
    slides_service.presentations().batchUpdate(
        presentationId=presentation_id,
        body={'requests': requests}
    ).execute()
    
    print(f"✅ Quote slide created")

def export_as_png(drive_service, presentation_id, slide_id, output_path):
    """Export slide as PNG (1080x1350px)"""
    # Note: Google Slides export doesn't support custom dimensions directly
    # We'll export and then resize using ImageMagick
    
    export_url = f'https://docs.google.com/presentation/d/{presentation_id}/export/png?id={presentation_id}&pageid={slide_id}'
    
    # Download the PNG
    import requests
    from google.auth.transport.requests import Request
    
    creds = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    
    auth_req = Request()
    creds.refresh(auth_req)
    
    headers = {'Authorization': f'Bearer {creds.token}'}
    response = requests.get(export_url, headers=headers)
    
    if response.status_code == 200:
        with open(output_path, 'wb') as f:
            f.write(response.content)
        print(f"✅ Exported to: {output_path}")
        return True
    else:
        print(f"❌ Export failed: {response.status_code}")
        return False

def resize_to_instagram(input_path, output_path):
    """Resize image to 1080x1350px for Instagram"""
    import subprocess
    result = subprocess.run([
        'convert', input_path,
        '-resize', '1080x1350^',
        '-gravity', 'center',
        '-extent', '1080x1350',
        '-quality', '95',
        output_path
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"✅ Resized to 1080x1350px: {output_path}")
        return True
    else:
        print(f"❌ Resize failed: {result.stderr}")
        return False

def delete_presentation(drive_service, presentation_id):
    """Clean up temporary presentation"""
    try:
        drive_service.files().delete(fileId=presentation_id).execute()
        print(f"✅ Cleaned up temporary presentation")
    except HttpError as e:
        print(f"⚠️  Couldn't delete presentation: {e}")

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
    print(f"💬 Quote: \"{quote['quote'][:50]}...\"")
    print(f"🎨 Theme: {quote['theme']}\n")
    
    # Initialize Google services
    slides_service, drive_service = get_services()
    
    # Create temporary presentation
    print("📄 Creating temporary presentation...")
    presentation_id = create_presentation(
        slides_service,
        f"Quote - {today}"
    )
    print(f"📎 Presentation: https://docs.google.com/presentation/d/{presentation_id}/edit\n")
    
    # Create quote slide
    print("🎨 Generating quote slide...")
    create_quote_slide(slides_service, presentation_id, quote)
    
    # Get slide ID
    presentation = slides_service.presentations().get(
        presentationId=presentation_id
    ).execute()
    slide_id = presentation['slides'][0]['objectId']
    
    # Export as PNG
    print("\n📸 Exporting as PNG...")
    temp_path = f"{OUTPUT_DIR}/quote_{today}_raw.png"
    final_path = f"{OUTPUT_DIR}/quote_{today}.png"
    caption_path = f"{OUTPUT_DIR}/quote_{today}_caption.txt"
    
    if export_as_png(drive_service, presentation_id, slide_id, temp_path):
        # Resize to Instagram dimensions
        if resize_to_instagram(temp_path, final_path):
            # Save caption
            with open(caption_path, 'w') as f:
                f.write(quote['caption'])
            print(f"✅ Caption saved: {caption_path}")
            
            # Clean up temp file
            os.remove(temp_path)
            
            print("\n" + "="*60)
            print("🎉 Daily quote post ready!")
            print(f"📸 Image: {final_path}")
            print(f"📝 Caption: {caption_path}")
            print(f"\n💡 Quote: {quote['quote']}")
            print(f"🎯 Theme: {quote['theme']}")
            
            # Clean up presentation
            delete_presentation(drive_service, presentation_id)
            
            return final_path, caption_path
    
    print("\n❌ Quote generation failed")
    return None, None

if __name__ == '__main__':
    main()
