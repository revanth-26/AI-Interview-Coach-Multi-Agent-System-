import os
import logging
import firebase_admin
from firebase_admin import credentials, auth
from fastapi import HTTPException, status

logger = logging.getLogger(__name__)

# Track initialization status
firebase_initialized = False

try:
    if not firebase_admin._apps:
        # Check for FIREBASE_CREDENTIALS environment variable
        cred_path = os.getenv("FIREBASE_CREDENTIALS")
        if cred_path and os.path.exists(cred_path):
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
            firebase_initialized = True
            logger.info("Firebase Admin SDK initialized successfully via credentials JSON path.")
        else:
            # Check for local service account JSON file in backend directory
            local_json = os.path.join(os.path.dirname(os.path.dirname(__file__)), "firebase-service-account.json")
            if os.path.exists(local_json):
                cred = credentials.Certificate(local_json)
                firebase_admin.initialize_app(cred)
                firebase_initialized = True
                logger.info("Firebase Admin SDK initialized successfully via local service account JSON.")
            else:
                # Try to initialize using default credentials (ADC)
                try:
                    firebase_admin.initialize_app()
                    firebase_initialized = True
                    logger.info("Firebase Admin SDK initialized with Application Default Credentials.")
                except Exception:
                    logger.warning("Firebase Admin SDK could not be initialized (missing config/credentials). Falling back to DEV MOCK auth validation mode.")
except Exception as e:
    logger.error(f"Error during Firebase Admin SDK initialization: {e}")

class FirebaseService:
    def __init__(self):
        pass

    def verify_auth_token(self, token: str) -> dict:
        """
        Validates token signatures with Firebase Admin Auth SDK.
        Supports fallback mock token validation for local development.
        """
        if token == "mock_token":
            logger.info("Bypassing validation using mock_token.")
            return {"uid": "guest_usr", "email": "guest@example.com"}

        if not firebase_initialized:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Firebase Admin SDK is not initialized. Please configure FIREBASE_CREDENTIALS or use 'mock_token' in development."
            )

        try:
            decoded_token = auth.verify_id_token(token)
            if not decoded_token or "uid" not in decoded_token:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid Firebase authentication token."
                )
            return {
                "uid": decoded_token.get("uid"),
                "email": decoded_token.get("email")
            }
        except Exception as e:
            logger.error(f"Firebase token verification failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid Firebase authentication token: {str(e)}"
            )

