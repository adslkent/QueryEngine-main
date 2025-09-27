"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
from fastapi import Security, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from query_engine.auth.apikey_manager import QnodeApiKeyManager

# API Key security scheme using Authorization header   
security = HTTPBearer(auto_error=True)
manager = QnodeApiKeyManager(server_secret="your-server-secret-key")

async def verify_api_key(credentials: HTTPAuthorizationCredentials = Depends(security)):
    is_valid, payload = manager.decode_api_key(credentials.credentials)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or expired API key"
        )
    return payload