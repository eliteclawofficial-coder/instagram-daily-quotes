#!/usr/bin/env python3
"""
Duplicate the AI Masterclass presentation for daily quote automation
Preserves the original "OG slides"
"""

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SERVICE_ACCOUNT_FILE = '/data/.openclaw/workspace/google-service-account.json'
ORIGINAL_PRESENTATION_ID = '1_QVZ10syW5wwr-WeUUUjtq5jpajMdkmh7DeGc7aEP-k'
SCOPES = [
    'https://www.googleapis.com/auth/presentations',
    'https://www.googleapis.com/auth/drive'
]

def get_services():
    """Get both Slides and Drive services"""
    creds = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    slides_service = build('slides', 'v1', credentials=creds)
    drive_service = build('drive', 'v3', credentials=creds)
    return slides_service, drive_service

def duplicate_presentation(drive_service, original_id, new_name):
    """Duplicate a Google Slides presentation"""
    try:
        # Copy the file
        copied_file = drive_service.files().copy(
            fileId=original_id,
            body={'name': new_name}
        ).execute()
        
        print(f"✅ Duplicated presentation!")
        print(f"📎 Original: https://docs.google.com/presentation/d/{original_id}/edit")
        print(f"📎 New Copy: https://docs.google.com/presentation/d/{copied_file['id']}/edit")
        print(f"🆔 New Presentation ID: {copied_file['id']}")
        
        return copied_file['id']
        
    except HttpError as error:
        print(f"❌ Error duplicating presentation: {error}")
        return None

def main():
    print("🦞 Duplicating AI Masterclass for Daily Quote Automation\n")
    print("="*60)
    
    slides_service, drive_service = get_services()
    
    # Get original presentation details
    presentation = slides_service.presentations().get(
        presentationId=ORIGINAL_PRESENTATION_ID
    ).execute()
    
    print(f"📊 Original: {presentation.get('title')}")
    print(f"📊 Slides: {len(presentation.get('slides', []))}\n")
    
    # Duplicate it
    new_name = "Daily Quote Posts - Elite Systems AI"
    new_id = duplicate_presentation(drive_service, ORIGINAL_PRESENTATION_ID, new_name)
    
    if new_id:
        print("\n" + "="*60)
        print("🎉 Success! New presentation ready for quote automation")
        print("\n💡 Next step: I'll create Python scripts to:")
        print("   1. Generate daily quote slides")
        print("   2. Export as 1080x1350px images")
        print("   3. Create Instagram captions")

if __name__ == '__main__':
    main()
