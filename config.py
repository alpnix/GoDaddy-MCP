import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    GODADDY_API_KEY = os.getenv('GODADDY_API_KEY')
    GODADDY_API_SECRET = os.getenv('GODADDY_API_SECRET')
    GODADDY_BASE_URL = os.getenv('GODADDY_BASE_URL', 'https://api.godaddy.com/v1')
    GODADDY_OTE_URL = os.getenv('GODADDY_OTE_URL', 'https://api.ote-godaddy.com/v1')
    ENVIRONMENT = os.getenv('ENVIRONMENT', 'OTE')
    
    @property
    def base_url(self):
        return self.GODADDY_OTE_URL if self.ENVIRONMENT == 'OTE' else self.GODADDY_BASE_URL
    
    @property
    def auth_header(self):
        return f"sso-key {self.GODADDY_API_KEY}:{self.GODADDY_API_SECRET}"