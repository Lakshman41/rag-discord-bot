"""
Cloudinary file manager for storing and retrieving Q&A files
"""
import cloudinary
import cloudinary.uploader
import cloudinary.api
import requests
import os
from typing import Optional, Dict, Any
from src.config.settings import config

class CloudinaryManager:
    """
    Manages file operations with Cloudinary
    """
    
    def __init__(self):
        self.cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME")
        self.api_key = os.getenv("CLOUDINARY_API_KEY")
        self.api_secret = os.getenv("CLOUDINARY_API_SECRET")
        
        if not all([self.cloud_name, self.api_key, self.api_secret]):
            raise ValueError("Cloudinary credentials not found in environment variables")
        
        # Configure Cloudinary
        cloudinary.config(
            cloud_name=self.cloud_name,
            api_key=self.api_key,
            api_secret=self.api_secret
        )
    
    def upload_file(self, file_path: str, public_id: str = None, folder: str = "rag-bot") -> Dict[str, Any]:
        """
        Upload a file to Cloudinary
        
        Args:
            file_path: Local path to the file
            public_id: Custom public ID for the file
            folder: Cloudinary folder to store the file
            
        Returns:
            Upload result dictionary
        """
        try:
            result = cloudinary.uploader.upload(
                file_path,
                public_id=public_id,
                folder=folder,
                resource_type="raw"
            )
            print(f"✅ File uploaded successfully: {result['secure_url']}")
            return result
        except Exception as e:
            print(f"❌ Error uploading file: {e}")
            raise
    
    def get_file_url(self, public_id: str, folder: str = "rag-bot") -> str:
        """
        Get the URL for a file stored in Cloudinary
        
        Args:
            public_id: Public ID of the file
            folder: Cloudinary folder
            
        Returns:
            File URL
        """
        try:
            # Construct the URL
            url = f"https://res.cloudinary.com/{self.cloud_name}/raw/upload/v1/{folder}/{public_id}"
            return url
        except Exception as e:
            print(f"❌ Error getting file URL: {e}")
            raise
    
    def download_file(self, public_id: str, folder: str = "rag-bot", local_path: str = None) -> str:
        """
        Download a file from Cloudinary
        
        Args:
            public_id: Public ID of the file
            folder: Cloudinary folder
            local_path: Local path to save the file
            
        Returns:
            Local file path
        """
        try:
            url = self.get_file_url(public_id, folder)
            
            # Download the file
            response = requests.get(url)
            response.raise_for_status()
            
            # Save to local path
            if not local_path:
                local_path = f"data/{public_id}.txt"
            
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            
            with open(local_path, 'w', encoding='utf-8') as f:
                f.write(response.text)
            
            print(f"✅ File downloaded successfully: {local_path}")
            return local_path
            
        except Exception as e:
            print(f"❌ Error downloading file: {e}")
            raise
    
    def list_files(self, folder: str = "rag-bot") -> list:
        """
        List all files in a Cloudinary folder
        
        Args:
            folder: Cloudinary folder
            
        Returns:
            List of file information
        """
        try:
            result = cloudinary.api.resources(
                type="upload",
                prefix=f"{folder}/",
                resource_type="raw"
            )
            return result.get('resources', [])
        except Exception as e:
            print(f"❌ Error listing files: {e}")
            return []
    
    def delete_file(self, public_id: str, folder: str = "rag-bot") -> bool:
        """
        Delete a file from Cloudinary
        
        Args:
            public_id: Public ID of the file
            folder: Cloudinary folder
            
        Returns:
            True if successful
        """
        try:
            full_public_id = f"{folder}/{public_id}"
            result = cloudinary.uploader.destroy(full_public_id, resource_type="raw")
            print(f"✅ File deleted successfully: {full_public_id}")
            return result.get('result') == 'ok'
        except Exception as e:
            print(f"❌ Error deleting file: {e}")
            return False
    
    def update_qa_file(self, file_path: str, public_id: str = "faqs") -> str:
        """
        Update the Q&A file in Cloudinary
        
        Args:
            file_path: Local path to the Q&A file
            public_id: Public ID for the file (default: faqs)
            
        Returns:
            URL of the updated file
        """
        try:
            # Upload the file
            result = self.upload_file(file_path, public_id, "rag-bot")
            return result['secure_url']
        except Exception as e:
            print(f"❌ Error updating Q&A file: {e}")
            raise

def get_cloudinary_manager() -> Optional[CloudinaryManager]:
    """
    Get Cloudinary manager instance if credentials are available
    
    Returns:
        CloudinaryManager instance or None
    """
    try:
        return CloudinaryManager()
    except ValueError:
        print("⚠️ Cloudinary credentials not found, using local files")
        return None
