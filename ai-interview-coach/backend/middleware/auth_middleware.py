from fastapi import Request, HTTPException, status
from services.firebase_service import FirebaseService

firebase_service = FirebaseService()

def verify_firebase_token(request: Request) -> dict:
    """
    FastAPI dependency to verify Firebase Auth ID token from request headers.
    Returns decoded user payload containing 'uid' and 'email'.
    """
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header. Expected 'Bearer <token>'."
        )
        
    token = auth_header.split(" ")[1]
    return firebase_service.verify_auth_token(token)

