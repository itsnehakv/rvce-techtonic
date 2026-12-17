import os
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SupaBaseURL", "")
SUPABASE_KEY = os.getenv("SupaBaseKey", "")
