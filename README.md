# Discord News Bot

A Discord bot that delivers major news from around the world with multiple categories and news sources.

## Features

- Fetch latest news headlines from various categories
- Search for specific news articles
- Get news from specific news sources
- Support for multiple news categories: General, Technology, Business, Entertainment, Health, Science, Sports
- Slash commands support (/) and prefix commands (!)
- Discord embed formatted news articles

## Commands

### Slash Commands (/)
| Command | Description |
|---------|-------------|
| `/news` | Get latest headlines (optional: category) |
| `/news search <query>` | Search for specific news |
| `/news source <source_id>` | Get news from a specific source |
| `/news sources` | List all available sources |
| `/news categories` | List all categories |
| `/news help` | Show help message |

### Prefix Commands (!)
| Command | Description |
|---------|-------------|
| `!news` | Get latest headlines |
| `!news <category>` | Get specific category news |
| `!search <query>` | Search for news |
| `!sources` | List all sources |
| `!news-help` | Show help |

Categories: `general`, `technology`, `business`, `entertainment`, `health`, `science`, `sports`

## Setup

### Prerequisites

- Python 3.9 or higher
- Discord account
- News API account

### 1. Clone or Download the Project

```bash
cd discord-news-bot
```

### 2. Create a Virtual Environment (Recommended)

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

1. Copy the example environment file:

```bash
copy .env.example .env  # On Windows
# Or: cp .env.example .env (On Mac/Linux)
```

2. Edit `.env` file and add your tokens:

```
DISCORD_TOKEN=your_discord_bot_token_here
NEWS_API_KEY=your_news_api_key_here
```

### 5. Get Discord Bot Token

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application" and give it a name
3. Go to "Bot" section in the left sidebar
4. Click "Reset Token" to reveal your bot token
5. Copy the token and add it to `.env`
6. Enable MESSAGE CONTENT INTENT in the Bot section
7. Go to "OAuth2" > "URL Generator"
8. Select `bot` scope and permissions:
   - Send Messages
   - Read Messages
   - Use Slash Commands
9. Copy the generated URL and invite the bot to your server

### 6. Get News API Key

1. Go to [News API](https://newsapi.org/register)
2. Sign up for a free account
3. Copy your API key from the dashboard
4. Add it to `.env`

### 7. Run the Bot

```bash
python bot.py
```

The bot should come online in your Discord server!

## Available News Sources

- BBC News (bbc-news) - General/Technology
- CNN (cnn) - General
- Reuters (reuters) - General/Business
- TechCrunch (techcrunch) - Technology
- The Verge (the-verge) - Technology
- Ars Technica (ars-technica) - Technology
- Wall Street Journal (wall-street-journal) - Business
- NBC News (nbc-news) - General
- ABC News (abc-news) - General

## Examples

### Get General News
```
/news
# or
!news
```

### Get Technology News
```
/news technology
# or
!news tech
```

### Search for Specific News
```
/news search artificial intelligence
# or
!search AI
```

### Get News from Specific Source
```
/news source bbc-news
```

## Troubleshooting

### Bot is Offline
- Make sure your `.env` file is properly configured
- Check that Discord bot token is correct
- Verify bot was invited with correct permissions

### No News Articles
- Check that News API key is valid
- Some categories might not have articles at certain times
- Try a different category or source

### Rate Limiting
- The bot has built-in rate limiting (5 second cooldown)
- If you see rate limit errors, wait a moment and try again

### Permission Errors
- Make sure bot has Send Messages permission
- Ensure Message Content Intent is enabled
- Bot needs permissions to read and send messages

## License

MIT License - Feel free to use and modify as needed!

## Credits

- [discord.py](https://discordpy.readthedocs.io/) - Discord API wrapper
- [News API](https://newsapi.org/) - News data provider