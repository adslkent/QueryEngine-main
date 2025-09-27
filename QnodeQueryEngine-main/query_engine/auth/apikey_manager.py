"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
import base64
import hmac
import hashlib
import json
import time
import secrets
import string
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Tuple


class QnodeApiKeyManager:
    def __init__(self, server_secret: str = None):
        """Initialize the API key manager.
        
        Args:
            server_secret: Secret key used to sign API keys. If not provided, a random one is generated.
        """
        self.server_secret = server_secret or secrets.token_hex(32)
    
    def generate_api_key(self,
                         user_id: str,
                         expires_in_days: int = 90,
                         never_expires: bool = False) -> str:
        """Generate a structured API key starting with 'qnode_'.
        
        Args:
            user_id: Identifier for the user/client
            expires_in_days: Number of days until the key expires
            never_expires: If True, the key never expires
            
        Returns:
            A structured API key string
        """
        # Create metadata with timestamps
        created_at = int(time.time())
        
        # Set expires_at to 0 for non-expiring keys, otherwise calculate based on days
        expires_at = 0 if never_expires else created_at + (expires_in_days * 86400)  # 86400 seconds in a day
        
        # Create the payload
        payload = {
            "uid": user_id,
            "cat": created_at,
            "eat": expires_at,
            "jti": self._generate_random_id(8)  # Unique key identifier
        }
        
        # Encode the payload
        payload_json = json.dumps(payload)
        payload_bytes = payload_json.encode('utf-8')
        encoded_payload = base64.urlsafe_b64encode(payload_bytes).decode('utf-8').rstrip('=')
        
        # Generate signature
        signature = self._generate_signature(encoded_payload)
        
        # Combine to form the complete API key
        return f"qnode_{encoded_payload}_{signature}"
    
    def decode_api_key(self, api_key: str) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """Decode and verify an API key.
        
        Args:
            api_key: The API key to decode and verify
            
        Returns:
            Tuple of (is_valid, payload_dict)
        """
        if not api_key.startswith("qnode_"):
            return False, None
        
        try:
            # Split the key into parts
            parts = api_key.split('_', 2)
            if len(parts) != 3:
                return False, None
            
            _, encoded_payload, provided_signature = parts
            
            # Verify signature
            expected_signature = self._generate_signature(encoded_payload)
            if not hmac.compare_digest(provided_signature, expected_signature):
                return False, None
            
            # Decode payload
            padding = '=' * (4 - len(encoded_payload) % 4)
            payload_bytes = base64.urlsafe_b64decode(encoded_payload + padding)
            payload = json.loads(payload_bytes.decode('utf-8'))
            
            # Check expiration (0 means never expires)
            current_time = int(time.time())
            if payload["eat"] != 0 and current_time > payload["eat"]:
                return False, {"error": "expired", "payload": payload}
                
            # Convert epoch timestamps to ISO format for readability
            readable_payload = payload.copy()
            readable_payload["created_at"] = datetime.fromtimestamp(payload["cat"]).isoformat()
            
            # For never-expiring keys, set a special value
            if payload["eat"] == 0:
                readable_payload["expires_at"] = "never"
            else:
                readable_payload["expires_at"] = datetime.fromtimestamp(payload["eat"]).isoformat()
            
            return True, readable_payload
            
        except Exception as e:
            return False, {"error": str(e)}
    
    def _generate_signature(self, payload: str) -> str:
        """Generate HMAC signature for the payload."""
        signature = hmac.new(
            self.server_secret.encode('utf-8'),
            payload.encode('utf-8'),
            hashlib.sha256
        ).digest()
        return base64.urlsafe_b64encode(signature).decode('utf-8').rstrip('=')
    
    def _generate_random_id(self, length: int = 8) -> str:
        """Generate a random ID for uniqueness."""
        alphabet = string.ascii_letters + string.digits
        return ''.join(secrets.choice(alphabet) for _ in range(length))

# if __name__ == "__main__":
#     manager = QnodeApiKeyManager(server_secret="your-server-secret-key")
#     api_key = manager.generate_api_key("curator", never_expires=True)
#     print(api_key)
#     is_valid, payload = manager.decode_api_key(api_key)
#     print(is_valid, payload)
