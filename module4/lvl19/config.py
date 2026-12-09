from decouple import config

API_ID = config('TG_API_ID', cast=int)
API_HASH = config('TG_API_HASH')
SESSION_NAME = config('SESSION_NAME')