'''
Local Settings for a adjective_noun_bot.
'''

# Mastodon configuration
DO_MASTODON = True
CLIENT_KEY = '0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef'
CLIENT_SECRET = '0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef'
ACCESS_TOKEN = '0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef'

# SerpApi configuration
SERP_API_KEY = "12345"

# Upcoming-images folder (path inside the container; see compose.yaml)
UPCOMING_DIR = '/data/upcoming'

# App configuration
ODDS = 1     # How often do you want this to run? 1/3 times?
DEBUG = True # Set this to False to start Tweeting live

