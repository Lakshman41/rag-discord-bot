#!/usr/bin/env python3
"""
FAQ Management CLI Tool
"""
import os
import sys
import argparse
import requests
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.utils.cloudinary_manager import get_cloudinary_manager

class FAQManagerCLI:
    """CLI for managing FAQ files"""
    
    def __init__(self, api_base="http://localhost:8000"):
        self.api_base = api_base
        self.cloudinary_manager = get_cloudinary_manager()
    
    def upload_file(self, file_path: str, faq_id: str = None):
        """Upload a FAQ file"""
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            return
        
        if not file_path.endswith('.txt'):
            print("❌ Only .txt files are supported")
            return
        
        try:
            # Upload via API
            with open(file_path, 'rb') as f:
                files = {'file': f}
                data = {'faq_id': faq_id} if faq_id else {}
                
                response = requests.post(f"{self.api_base}/api/faq/upload", files=files, data=data)
                result = response.json()
                
                if result.get('success'):
                    print(f"✅ {result['message']}")
                    print(f"📁 FAQ ID: {result['faq_id']}")
                    print(f"🔗 URL: {result['url']}")
                else:
                    print(f"❌ Upload failed: {result.get('detail', 'Unknown error')}")
                    
        except requests.exceptions.ConnectionError:
            print("❌ Cannot connect to API. Make sure the bot is running.")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def list_files(self):
        """List all FAQ files"""
        try:
            response = requests.get(f"{self.api_base}/api/faq/list")
            result = response.json()
            
            if result.get('success'):
                files = result.get('files', [])
                if files:
                    print(f"📋 Available FAQ files (Current: {result['current_faq_id']}):")
                    for file in files:
                        status = " [CURRENT]" if file['is_current'] else ""
                        print(f"  • {file['faq_id']}{status}")
                        print(f"    Size: {(file['size']/1024):.1f} KB")
                        print(f"    Created: {file['created_at']}")
                        print()
                else:
                    print("📋 No FAQ files found")
            else:
                print(f"❌ Failed to list files: {result.get('detail', 'Unknown error')}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Cannot connect to API. Make sure the bot is running.")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def switch_file(self, faq_id: str):
        """Switch to a different FAQ file"""
        try:
            response = requests.post(f"{self.api_base}/api/faq/switch/{faq_id}")
            result = response.json()
            
            if result.get('success'):
                print(f"✅ {result['message']}")
                print(f"🔄 {result['note']}")
            else:
                print(f"❌ Switch failed: {result.get('detail', 'Unknown error')}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Cannot connect to API. Make sure the bot is running.")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def delete_file(self, faq_id: str):
        """Delete a FAQ file"""
        try:
            response = requests.delete(f"{self.api_base}/api/faq/delete/{faq_id}")
            result = response.json()
            
            if result.get('success'):
                print(f"✅ {result['message']}")
            else:
                print(f"❌ Delete failed: {result.get('detail', 'Unknown error')}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Cannot connect to API. Make sure the bot is running.")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def get_current(self):
        """Get current FAQ information"""
        try:
            response = requests.get(f"{self.api_base}/api/faq/current")
            result = response.json()
            
            if result.get('success'):
                print(f"📋 Current FAQ ID: {result['current_faq_id']}")
                print(f"📋 Default FAQ ID: {result['default_faq_id']}")
                print(f"🌐 Cloudinary: {'✅ Configured' if result['cloudinary_configured'] else '❌ Not Configured'}")
            else:
                print(f"❌ Failed to get current FAQ: {result.get('detail', 'Unknown error')}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Cannot connect to API. Make sure the bot is running.")
        except Exception as e:
            print(f"❌ Error: {e}")

def main():
    parser = argparse.ArgumentParser(description="RAG Discord Bot FAQ Management CLI")
    parser.add_argument("--api-base", default="http://localhost:8000", help="API base URL")
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Upload command
    upload_parser = subparsers.add_parser("upload", help="Upload a FAQ file")
    upload_parser.add_argument("file", help="Path to the FAQ file")
    upload_parser.add_argument("--id", help="Custom FAQ ID")
    
    # List command
    subparsers.add_parser("list", help="List all FAQ files")
    
    # Switch command
    switch_parser = subparsers.add_parser("switch", help="Switch to a different FAQ file")
    switch_parser.add_argument("faq_id", help="FAQ ID to switch to")
    
    # Delete command
    delete_parser = subparsers.add_parser("delete", help="Delete a FAQ file")
    delete_parser.add_argument("faq_id", help="FAQ ID to delete")
    
    # Current command
    subparsers.add_parser("current", help="Show current FAQ information")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    manager = FAQManagerCLI(args.api_base)
    
    if args.command == "upload":
        manager.upload_file(args.file, args.id)
    elif args.command == "list":
        manager.list_files()
    elif args.command == "switch":
        manager.switch_file(args.faq_id)
    elif args.command == "delete":
        manager.delete_file(args.faq_id)
    elif args.command == "current":
        manager.get_current()

if __name__ == "__main__":
    main()
