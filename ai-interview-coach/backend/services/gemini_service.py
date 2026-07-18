import google.generativeai as genai
from database.connection import settings

class GeminiService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None

    def generate_content(self, prompt: str) -> str:
        """
        Sends generation queries to Google Gemini. Falls back to mock values if API key is not configured.
        """
        if not self.model:
            # Simulated model fallback content
            return "{\"mock_response\": true}"
            
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            raise Exception(f"Gemini API failure: {str(e)}")
