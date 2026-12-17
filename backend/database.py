from supabase import create_client, Client
from config import SUPABASE_URL, SUPABASE_KEY

supabase: Client | None = None

if SUPABASE_URL and SUPABASE_KEY:
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
else:
    print("[WARNING] SUPABASE_URL or SUPABASE_KEY missing in .env")