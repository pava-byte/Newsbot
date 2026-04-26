import os
from dotenv import load_dotenv

load_dotenv()

DISCORD_TOKEN = os.getenv('DISCORD_TOKEN') or os.getenv('DISCORD_TOKEN', '')
NEWS_API_KEY = os.getenv('NEWS_API_KEY')

# Fallback to hardcoded values if env not set (FOR REPLIT SECRETS ONLY)
# These will be used as fallback if environment variables are not set
_DISCORD_TOKEN_FALLBACK = ''
_NEWS_API_KEY_FALLBACK = ''

if not DISCORD_TOKEN:
    DISCORD_TOKEN = _DISCORD_TOKEN_FALLBACK or None
if not NEWS_API_KEY:
    NEWS_API_KEY = _NEWS_API_KEY_FALLBACK or None

CATEGORIES = {
    'general': 'general',
    'technology': 'technology',
    'business': 'business',
    'entertainment': 'entertainment',
    'health': 'health',
    'science': 'science',
    'sports': 'sports'
}

SOURCES = {
    'bbc': 'bbc-news',
    'cnn': 'cnn',
    'reuters': 'reuters',
    'techcrunch': 'techcrunch',
    'the-verge': 'the-verge',
    'ars-technica': 'ars-technica',
    'bbc-tech': 'bbc-news',
    'wsj': 'wall-street-journal',
    'nbc-news': 'nbc-news',
    'abc-news': 'abc-news'
}

AVAILABLE_SOURCES = [
    {'id': 'bbc-news', 'name': 'BBC News', 'category': 'general', 'language': 'en', 'country': 'gb'},
    {'id': 'cnn', 'name': 'CNN', 'category': 'general', 'language': 'en', 'country': 'us'},
    {'id': 'reuters', 'name': 'Reuters', 'category': 'general', 'language': 'en', 'country': 'us'},
    {'id': 'techcrunch', 'name': 'TechCrunch', 'category': 'technology', 'language': 'en', 'country': 'us'},
    {'id': 'the-verge', 'name': 'The Verge', 'category': 'technology', 'language': 'en', 'country': 'us'},
    {'id': 'ars-technica', 'name': 'Ars Technica', 'category': 'technology', 'language': 'en', 'country': 'us'},
    {'id': 'wall-street-journal', 'name': 'Wall Street Journal', 'category': 'business', 'language': 'en', 'country': 'us'},
    {'id': 'nbc-news', 'name': 'NBC News', 'category': 'general', 'language': 'en', 'country': 'us'},
    {'id': 'abc-news', 'name': 'ABC News', 'category': 'general', 'language': 'en', 'country': 'us'},
    {'id': 'bbc-news', 'name': 'BBC News (Tech)', 'category': 'technology', 'language': 'en', 'country': 'gb'}
]

NEWS_EMBED_COLOR = 0x5865F2
ERROR_EMBED_COLOR = 0xED4245
SUCCESS_EMBED_COLOR = 0x57F287

MAX_ARTICLES_PER_PAGE = 5
DEFAULT_ARTICLE_COUNT = 5
MAX_SEARCH_RESULTS = 10

BOT_PREFIX = '!'