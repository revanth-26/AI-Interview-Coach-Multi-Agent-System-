import boto3
from database.connection import settings

class S3Service:
    def __init__(self):
        # Initialized with settings values
        self.bucket_name = settings.AWS_S3_BUCKET
        # We will initialize the client when AWS keys are provided, else fallback to mock mode
        self.client = None
        if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
            self.client = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
            )

    def upload_file(self, file_bytes: bytes, filename: str, content_type: str) -> str:
        """
        Uploads file to AWS S3 bucket and returns the object access URL.
        """
        if not self.client:
            # Mock mode url
            return f"https://s3.amazonaws.com/{self.bucket_name}/mock_resumes/{filename}"
            
        try:
            self.client.put_object(
                Bucket=self.bucket_name,
                Key=filename,
                Body=file_bytes,
                ContentType=content_type
            )
            return f"https://{self.bucket_name}.s3.amazonaws.com/{filename}"
        except Exception as e:
            # Fallback to raising exception
            raise Exception(f"S3 Upload failed: {str(e)}")
