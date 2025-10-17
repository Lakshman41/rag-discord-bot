"""
FAQ Management API endpoints
"""
import os
import tempfile
from typing import Dict, Any, Optional
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
from src.utils.cloudinary_manager import get_cloudinary_manager
from src.config.settings import config

router = APIRouter(prefix="/api/faq", tags=["FAQ Management"])

class FAQManager:
    """Manages FAQ file operations"""
    
    def __init__(self):
        self.cloudinary_manager = get_cloudinary_manager()
        self.current_faq_id = config.rag.cloudinary_file_id
        self.default_faq_id = "faqs"  # Default FAQ file ID
    
    async def upload_faq_file(self, file: UploadFile, faq_id: str = None) -> Dict[str, Any]:
        """
        Upload a new FAQ file
        
        Args:
            file: Uploaded file
            faq_id: Custom ID for the FAQ file (optional)
            
        Returns:
            Upload result
        """
        if not self.cloudinary_manager:
            raise HTTPException(
                status_code=500, 
                detail="Cloudinary not configured. Please set CLOUDINARY_* environment variables."
            )
        
        # Validate file type
        if not file.filename.endswith('.txt'):
            raise HTTPException(
                status_code=400,
                detail="Only .txt files are supported for FAQ uploads"
            )
        
        # Generate FAQ ID if not provided
        if not faq_id:
            faq_id = f"faq_{file.filename.replace('.txt', '')}"
        
        try:
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as temp_file:
                content = await file.read()
                temp_file.write(content.decode('utf-8'))
                temp_file_path = temp_file.name
            
            # Upload to Cloudinary
            result = self.cloudinary_manager.upload_file(
                file_path=temp_file_path,
                public_id=faq_id,
                folder="rag-bot"
            )
            
            # Clean up temp file
            os.unlink(temp_file_path)
            
            return {
                "success": True,
                "faq_id": faq_id,
                "public_id": result['public_id'],
                "url": result['secure_url'],
                "size": result['bytes'],
                "message": f"FAQ file uploaded successfully with ID: {faq_id}"
            }
            
        except Exception as e:
            # Clean up temp file if it exists
            if 'temp_file_path' in locals() and os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
            
            raise HTTPException(
                status_code=500,
                detail=f"Failed to upload FAQ file: {str(e)}"
            )
    
    async def switch_faq_file(self, faq_id: str) -> Dict[str, Any]:
        """
        Switch to a different FAQ file
        
        Args:
            faq_id: ID of the FAQ file to switch to
            
        Returns:
            Switch result
        """
        if not self.cloudinary_manager:
            raise HTTPException(
                status_code=500,
                detail="Cloudinary not configured"
            )
        
        try:
            # Check if FAQ file exists
            files = self.cloudinary_manager.list_files("rag-bot")
            faq_exists = any(f['public_id'] == f"rag-bot/{faq_id}" for f in files)
            
            if not faq_exists:
                raise HTTPException(
                    status_code=404,
                    detail=f"FAQ file with ID '{faq_id}' not found"
                )
            
            # Update current FAQ ID
            self.current_faq_id = faq_id
            
            return {
                "success": True,
                "faq_id": faq_id,
                "message": f"Switched to FAQ file: {faq_id}",
                "note": "Bot needs to be restarted to use the new FAQ file"
            }
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to switch FAQ file: {str(e)}"
            )
    
    async def list_faq_files(self) -> Dict[str, Any]:
        """
        List all available FAQ files
        
        Returns:
            List of FAQ files
        """
        if not self.cloudinary_manager:
            raise HTTPException(
                status_code=500,
                detail="Cloudinary not configured"
            )
        
        try:
            files = self.cloudinary_manager.list_files("rag-bot")
            faq_files = []
            
            for file in files:
                if file['resource_type'] == 'raw':  # Only raw text files
                    faq_id = file['public_id'].replace('rag-bot/', '')
                    faq_files.append({
                        "faq_id": faq_id,
                        "public_id": file['public_id'],
                        "url": file['secure_url'],
                        "size": file['bytes'],
                        "created_at": file['created_at'],
                        "is_current": faq_id == self.current_faq_id
                    })
            
            return {
                "success": True,
                "files": faq_files,
                "current_faq_id": self.current_faq_id,
                "default_faq_id": self.default_faq_id
            }
            
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to list FAQ files: {str(e)}"
            )
    
    async def delete_faq_file(self, faq_id: str) -> Dict[str, Any]:
        """
        Delete a FAQ file
        
        Args:
            faq_id: ID of the FAQ file to delete
            
        Returns:
            Delete result
        """
        if not self.cloudinary_manager:
            raise HTTPException(
                status_code=500,
                detail="Cloudinary not configured"
            )
        
        # Prevent deletion of default FAQ
        if faq_id == self.default_faq_id:
            raise HTTPException(
                status_code=400,
                detail="Cannot delete the default FAQ file"
            )
        
        try:
            success = self.cloudinary_manager.delete_file(faq_id, "rag-bot")
            
            if success:
                return {
                    "success": True,
                    "faq_id": faq_id,
                    "message": f"FAQ file '{faq_id}' deleted successfully"
                }
            else:
                raise HTTPException(
                    status_code=500,
                    detail="Failed to delete FAQ file"
                )
                
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to delete FAQ file: {str(e)}"
            )
    
    async def reset_to_default(self) -> Dict[str, Any]:
        """
        Reset to default FAQ file
        
        Returns:
            Reset result
        """
        self.current_faq_id = self.default_faq_id
        
        return {
            "success": True,
            "faq_id": self.default_faq_id,
            "message": "Reset to default FAQ file",
            "note": "Bot needs to be restarted to use the default FAQ file"
        }

# Global FAQ manager instance
faq_manager = FAQManager()

@router.post("/upload")
async def upload_faq(
    file: UploadFile = File(...),
    faq_id: Optional[str] = Form(None)
):
    """Upload a new FAQ file"""
    return await faq_manager.upload_faq_file(file, faq_id)

@router.post("/switch/{faq_id}")
async def switch_faq(faq_id: str):
    """Switch to a different FAQ file"""
    return await faq_manager.switch_faq_file(faq_id)

@router.get("/list")
async def list_faqs():
    """List all available FAQ files"""
    return await faq_manager.list_faq_files()

@router.delete("/delete/{faq_id}")
async def delete_faq(faq_id: str):
    """Delete a FAQ file"""
    return await faq_manager.delete_faq_file(faq_id)

@router.post("/reset")
async def reset_to_default():
    """Reset to default FAQ file"""
    return await faq_manager.reset_to_default()

@router.get("/current")
async def get_current_faq():
    """Get current FAQ file information"""
    return {
        "success": True,
        "current_faq_id": faq_manager.current_faq_id,
        "default_faq_id": faq_manager.default_faq_id,
        "cloudinary_configured": faq_manager.cloudinary_manager is not None
    }
