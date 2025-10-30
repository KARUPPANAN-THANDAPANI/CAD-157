import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import re

class SecurityManager:
    def __init__(self):
        self.secret_key = "sih-2025-radiology-secret-key"
        self.api_keys = {
            "sih-2025-radiology-demo": {"user": "demo_user", "permissions": ["read", "write"]}
        }
        
    def create_simple_token(self, data: dict) -> str:
        """Create a simple token without JWT dependency"""
        import base64
        import json
        
        token_data = {
            **data,
            "created": datetime.now().isoformat(),
            "expires": (datetime.now() + timedelta(hours=24)).isoformat()
        }
        
        token_json = json.dumps(token_data)
        token_bytes = token_json.encode('utf-8')
        return base64.b64encode(token_bytes).decode('utf-8')
    
    def verify_simple_token(self, token: str) -> Optional[dict]:
        """Verify simple token"""
        try:
            import base64
            import json
            
            token_bytes = base64.b64decode(token)
            token_data = json.loads(token_bytes.decode('utf-8'))
            
            # Check expiration
            expires = datetime.fromisoformat(token_data.get('expires', ''))
            if datetime.now() > expires:
                return None
                
            return token_data
        except Exception:
            return None
    
    def hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password against hash"""
        return self.hash_password(plain_password) == hashed_password
    
    def generate_api_key(self) -> str:
        """Generate secure API key"""
        return f"rad_{secrets.token_urlsafe(32)}"
    
    def validate_api_key(self, api_key: str) -> bool:
        """Validate API key"""
        return api_key in self.api_keys
    
    def get_api_key_info(self, api_key: str) -> Optional[dict]:
        """Get API key information"""
        return self.api_keys.get(api_key)
    
    def validate_input(self, text: str, max_length: int = 1000) -> bool:
        """Validate user input for security"""
        if len(text) > max_length:
            return False
        
        # Check for potential SQL injection patterns
        sql_injection_patterns = [
            r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|UNION|EXEC)\b)",
            r"(\b(OR|AND)\b\s*\d+\s*=\s*\d+)",
            r"(--|\/\*|\*\/|;)"
        ]
        
        for pattern in sql_injection_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return False
        
        # Check for XSS patterns
        xss_patterns = [
            r"<script.*?>.*?</script>",
            r"javascript:",
            r"onerror\s*=",
            r"onload\s*="
        ]
        
        for pattern in xss_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return False
        
        return True

class RateLimiter:
    def __init__(self, requests_per_minute: int = 60):
        self.requests_per_minute = requests_per_minute
        self.requests = {}
    
    def is_rate_limited(self, identifier: str) -> bool:
        """Check if request should be rate limited"""
        now = datetime.now()
        minute_key = now.strftime("%Y-%m-%d %H:%M")
        key = f"{identifier}_{minute_key}"
        
        if key not in self.requests:
            self.requests[key] = 0
        
        self.requests[key] += 1
        
        # Cleanup old entries (older than 2 minutes)
        cleanup_time = now - timedelta(minutes=2)
        cleanup_key = cleanup_time.strftime("%Y-%m-%d %H:%M")
        keys_to_remove = [k for k in self.requests.keys() if k.endswith(cleanup_key)]
        for k in keys_to_remove:
            del self.requests[k]
        
        return self.requests[key] > self.requests_per_minute

class SecurityHeaders:
    """Middleware to add security headers"""
    
    @staticmethod
    def get_headers() -> Dict[str, str]:
        return {
            "X-Frame-Options": "DENY",
            "X-Content-Type-Options": "nosniff",
            "X-XSS-Protection": "1; mode=block",
            "Content-Security-Policy": "default-src 'self'",
            "Referrer-Policy": "strict-origin-when-cross-origin"
        }

class AuditLogger:
    """Security audit logging"""
    
    @staticmethod
    def log_security_event(event_type: str, details: Dict[str, Any], user: Optional[str] = None):
        """Log security-related events"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "user": user,
            "details": details,
            "ip_address": "127.0.0.1"
        }
        
        print(f"SECURITY AUDIT: {log_entry}")

# Security endpoints
def get_security_endpoints():
    """Return security-related endpoint handlers"""
    from fastapi import APIRouter, HTTPException, status
    from pydantic import BaseModel
    
    router = APIRouter(prefix="/security", tags=["security"])
    security_manager = SecurityManager()
    rate_limiter = RateLimiter()
    
    class LoginRequest(BaseModel):
        username: str
        password: str
    
    class TokenResponse(BaseModel):
        access_token: str
        token_type: str
        expires_in: int
    
    @router.post("/login", response_model=TokenResponse)
    async def login(login_data: LoginRequest):
        # Check rate limiting
        if rate_limiter.is_rate_limited(f"login_{login_data.username}"):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many login attempts"
            )
        
        # Simplified authentication
        valid_users = {
            "radiologist": security_manager.hash_password("securepassword123"),
            "doctor": security_manager.hash_password("medical456")
        }
        
        if (login_data.username in valid_users and 
            security_manager.verify_password(login_data.password, valid_users[login_data.username])):
            
            token = security_manager.create_simple_token(
                {"sub": login_data.username, "role": "medical_staff"}
            )
            
            AuditLogger.log_security_event(
                "user_login_success",
                {"username": login_data.username},
                login_data.username
            )
            
            return TokenResponse(
                access_token=token,
                token_type="bearer",
                expires_in=24 * 3600  # 24 hours
            )
        else:
            AuditLogger.log_security_event(
                "user_login_failed",
                {"username": login_data.username, "reason": "invalid_credentials"},
                login_data.username
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
    
    @router.post("/validate-token")
    async def validate_token(token: str):
        payload = security_manager.verify_simple_token(token)
        if payload:
            return {"valid": True, "user": payload.get("sub"), "role": payload.get("role")}
        else:
            return {"valid": False}
    
    @router.get("/generate-api-key")
    async def generate_api_key():
        """Generate new API key"""
        api_key = security_manager.generate_api_key()
        
        AuditLogger.log_security_event(
            "api_key_generated",
            {"api_key_prefix": api_key[:10]},
            "system"
        )
        
        return {"api_key": api_key, "message": "Store this key securely"}
    
    @router.post("/validate-input")
    async def validate_input_safety(text: str):
        """Validate input for security threats"""
        is_safe = security_manager.validate_input(text)
        return {
            "is_safe": is_safe,
            "length": len(text),
            "checked_at": datetime.now().isoformat()
        }
    
    @router.get("/api-keys/validate")
    async def validate_api_key(api_key: str):
        """Validate an API key"""
        is_valid = security_manager.validate_api_key(api_key)
        key_info = security_manager.get_api_key_info(api_key) if is_valid else None
        
        return {
            "valid": is_valid,
            "key_info": key_info
        }
    
    return router

# Global security instances
security_manager = SecurityManager()
rate_limiter = RateLimiter()