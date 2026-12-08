import os
import dotenv

dotenv.load_dotenv()

TOKEN = os.getenv("TOKEN")
API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
