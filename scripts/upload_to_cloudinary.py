#!/usr/bin/env python3
"""
Upload Q&A file to Cloudinary
"""
import os
import sys
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.utils.cloudinary_manager import get_cloudinary_manager

def main():
    """Upload FAQs file to Cloudinary"""
    print("🌐 Uploading Q&A file to Cloudinary...")
    
    # Get Cloudinary manager
    cloudinary_manager = get_cloudinary_manager()
    if not cloudinary_manager:
        print("❌ Cloudinary not configured. Please set CLOUDINARY_* environment variables.")
        return
    
    # Check if FAQs file exists
    faqs_path = "data/FAQs.txt"
    if not os.path.exists(faqs_path):
        print(f"❌ FAQs file not found: {faqs_path}")
        return
    
    try:
        # Upload the file
        result = cloudinary_manager.upload_file(
            file_path=faqs_path,
            public_id="faqs",
            folder="rag-bot"
        )
        
        print(f"✅ File uploaded successfully!")
        print(f"📁 Public ID: {result['public_id']}")
        print(f"🔗 URL: {result['secure_url']}")
        print(f"📊 Size: {result['bytes']} bytes")
        
        print("\n📝 Add these to your .env file:")
        print(f"CLOUDINARY_FILE_ID=faqs")
        print(f"USE_CLOUDINARY=true")
        
    except Exception as e:
        print(f"❌ Error uploading file: {e}")

if __name__ == "__main__":
    main()
