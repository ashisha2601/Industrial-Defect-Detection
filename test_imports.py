#!/usr/bin/env python3
"""


Test script to verify all imports work correctly
"""

def test_imports():
    """Test all required imports"""
    try:
        print("🧪 Testing imports...")
        
        # Core FastAPI
        import fastapi
        print("✅ FastAPI imported")
        
        import uvicorn
        print("✅ Uvicorn imported")
        
        # Database
        import motor
        print("✅ Motor (MongoDB async driver) imported")
        
        import pymongo
        print("✅ PyMongo imported")
        
        # Authentication
        import passlib
        print("✅ Passlib imported")
        
        from passlib.context import CryptContext
        print("✅ Passlib CryptContext imported")
        
        import jwt
        print("✅ PyJWT imported")
        
        # Data validation
        import pydantic
        print("✅ Pydantic imported")
        
        from pydantic_settings import BaseSettings
        print("✅ Pydantic Settings imported")
        
        # File handling
        import aiofiles
        print("✅ Aiofiles imported")
        
        from PIL import Image
        print("✅ Pillow (PIL) imported")
        
        import cv2
        print("✅ OpenCV imported")
        
        import numpy
        print("✅ NumPy imported")
        
        # HTTP
        import httpx
        print("✅ HTTPX imported")
        
        # Utilities
        import dotenv
        print("✅ Python-dotenv imported")
        
        print("\n🎉 All imports successful! The backend is ready to run.")
        return True
        
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    test_imports() 