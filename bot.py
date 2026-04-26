import os
import asyncio
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
from typing import Optional

from config import (
    DISCORD_TOKEN,
    NEWS_API_KEY,
    CATEGORIES,
    AVAILABLE_SOURCES,
    NEWS_EMBED_COLOR,
    ERROR_EMBED_COLOR,
    SUCCESS_EMBED_COLOR,
    MAX_ARTICLES_PER_PAGE,
    DEFAULT_ARTICLE_COUNT,
    BOT_PREFIX
)
from news_client import NewsClient, get_news_client

load_dotenv()

intents = discord.Intents.default()
intents.guilds = True

bot = commands.Bot(command_prefix=BOT_PREFIX, intents=intents, help_command=None)

tree = bot.tree

news_client: Optional[NewsClient] = None


async def setup_news_client():
    global news_client
    if news_client is None:
        news_client = await get_news_client()


@bot.event
async def on_ready():
    await setup_news_client()
    await tree.sync()
    print(f'{bot.user} is online and ready to serve news!')
    print(f'Bot is in {len(bot.guilds)} server(s)')

    activity = discord.Activity(
        type=discord.ActivityType.listening,
        name="!news help"
    )
    await bot.change_presence(activity=activity)


@bot.event
async def on_command_error(ctx: commands.Context, error: commands.CommandError):
    if isinstance(error, commands.CommandNotFound):
        return

    embed = discord.Embed(
        title="⚠️ Error",
        description=str(error),
        color=ERROR_EMBED_COLOR
    )
    await ctx.send(embed=embed)


@tree.command(name="news", description="Get the latest news headlines")
async def news_command(interaction: discord.Interaction, category: Optional[str] = None):
    await interaction.response.defer()

    try:
        if not news_client:
            embed = discord.Embed(
                title="⚠️ Error",
                description="News client not initialized. Please try again later.",
                color=ERROR_EMBED_COLOR
            )
            await interaction.followup.send(embed=embed)
            return

        category = category.lower() if category else 'general'
        api_category = CATEGORIES.get(category, 'general')

        result = await news_client.get_top_headlines(
            category=api_category,
            country='us',
            page_size=DEFAULT_ARTICLE_COUNT
        )

        articles = result.get('articles', [])

        if not articles:
            embed = discord.Embed(
                title=f"📰 No {category.capitalize()} News Found",
                description="No news articles found at the moment. Please try again later.",
                color=NEWS_EMBED_COLOR
            )
            await interaction.followup.send(embed=embed)
            return

        embed = discord.Embed(
            title=f"🌍 Latest {category.capitalize()} News Headlines",
            description=f"Top news from around the world",
            color=NEWS_EMBED_COLOR
        )
        embed.set_footer(text="Powered by NewsAPI • Use /news search <query> for specific searches")

        for i, article in enumerate(articles[:MAX_ARTICLES_PER_PAGE], 1):
            formatted = news_client.format_article(article)
            embed.add_field(
                name=f"{i}. {article.get('source', {}).get('name', 'News')}",
                value=formatted[:1024],
                inline=False
            )

        await interaction.followup.send(embed=embed)

    except Exception as e:
        embed = discord.Embed(
            title="⚠️ Error Fetching News",
            description=str(e),
            color=ERROR_EMBED_COLOR
        )
        await interaction.followup.send(embed=embed)


@tree.command(name="news-search", description="Search for specific news articles")
@app_commands.describe(query="The search query", source="Filter by news source (optional)")
async def news_search_command(interaction: discord.Interaction, query: str, source: Optional[str] = None):
    await interaction.response.defer()

    try:
        if not news_client:
            embed = discord.Embed(
                title="⚠️ Error",
                description="News client not initialized. Please try again later.",
                color=ERROR_EMBED_COLOR
            )
            await interaction.followup.send(embed=embed)
            return

        sources_param = None
        if source:
            source_lower = source.lower()
            if source_lower in [s['id'] for s in AVAILABLE_SOURCES]:
                sources_param = source

        result = await news_client.search_news(
            query=query,
            sources=sources_param,
            page_size=DEFAULT_ARTICLE_COUNT
        )

        articles = result.get('articles', [])

        if not articles:
            embed = discord.Embed(
                title=f"📰 No Results for '{query}'",
                description="No articles found matching your search. Try different keywords.",
                color=NEWS_EMBED_COLOR
            )
            await interaction.followup.send(embed=embed)
            return

        embed = discord.Embed(
            title=f"🔍 Search Results: {query}",
            description=f"Found {len(articles)} articles",
            color=NEWS_EMBED_COLOR
        )
        embed.set_footer(text="Powered by NewsAPI")

        for i, article in enumerate(articles[:MAX_ARTICLES_PER_PAGE], 1):
            formatted = news_client.format_article(article)
            embed.add_field(
                name=f"{i}. {article.get('source', {}).get('name', 'News')}",
                value=formatted[:1024],
                inline=False
            )

        await interaction.followup.send(embed=embed)

    except Exception as e:
        embed = discord.Embed(
            title="⚠️ Error Searching News",
            description=str(e),
            color=ERROR_EMBED_COLOR
        )
        await interaction.followup.send(embed=embed)


@tree.command(name="news-source", description="Get news from a specific source")
@app_commands.describe(source="News source ID (e.g., bbc-news, cnn, techcrunch)")
async def news_source_command(interaction: discord.Interaction, source: str):
    await interaction.response.defer()

    try:
        if not news_client:
            embed = discord.Embed(
                title="⚠️ Error",
                description="News client not initialized. Please try again later.",
                color=ERROR_EMBED_COLOR
            )
            await interaction.followup.send(embed=embed)
            return

        result = await news_client.get_news_by_source(
            source=source,
            page_size=DEFAULT_ARTICLE_COUNT
        )

        articles = result.get('articles', [])

        if not articles:
            embed = discord.Embed(
                title=f"📰 No News from {source}",
                description="No articles found from this source.",
                color=NEWS_EMBED_COLOR
            )
            await interaction.followup.send(embed=embed)
            return

        source_name = articles[0].get('source', {}).get('name', source) if articles else source

        embed = discord.Embed(
            title=f"📡 Latest from {source_name}",
            description=f"News from {source}",
            color=NEWS_EMBED_COLOR
        )
        embed.set_footer(text="Powered by NewsAPI")

        for i, article in enumerate(articles[:MAX_ARTICLES_PER_PAGE], 1):
            formatted = news_client.format_article(article)
            embed.add_field(
                name=f"{i}. {article.get('source', {}).get('name', 'News')}",
                value=formatted[:1024],
                inline=False
            )

        await interaction.followup.send(embed=embed)

    except Exception as e:
        embed = discord.Embed(
            title="⚠️ Error Fetching Source News",
            description=str(e),
            color=ERROR_EMBED_COLOR
        )
        await interaction.followup.send(embed=embed)


@tree.command(name="news-sources", description="List available news sources")
async def news_sources_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="📋 Available News Sources",
        description="Here are all the news sources you can use with the bot:",
        color=NEWS_EMBED_COLOR
    )

    for source in AVAILABLE_SOURCES:
        embed.add_field(
            name=f"{source['name']} ({source['category']})",
            value=f"ID: `{source['id']}` | Country: {source['country'].upper()}",
            inline=False
        )

    embed.set_footer(text="Use /news source <id> to get news from a specific source")

    await interaction.response.send_message(embed=embed)


@tree.command(name="news-categories", description="List available news categories")
async def news_categories_command(interaction: discord.Interaction):
    categories_description = "\n".join([
        f"• **{cat.capitalize()}** - Use `/news category {cat}`"
        for cat in CATEGORIES.keys()
    ])

    embed = discord.Embed(
        title="📂 Available News Categories",
        description=categories_description,
        color=NEWS_EMBED_COLOR
    )
    embed.set_footer(text="Examples: /news general, /news tech, /news business")

    await interaction.response.send_message(embed=embed)


@tree.command(name="news-help", description="Get help with news bot commands")
async def news_help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="📰 News Bot Help",
        description="Get the latest news from around the world right in your Discord server!",
        color=NEWS_EMBED_COLOR
    )

    embed.add_field(
        name="/news [category]",
        value="Get the latest headlines. Categories: general, technology, business, entertainment, health, science, sports",
        inline=False
    )

    embed.add_field(
        name="/news search <query> [source]",
        value="Search for specific news articles",
        inline=False
    )

    embed.add_field(
        name="/news source <source_id>",
        value="Get news from a specific news source",
        inline=False
    )

    embed.add_field(
        name="/news sources",
        value="List all available news sources",
        inline=False
    )

    embed.add_field(
        name="/news categories",
        value="List all available news categories",
        inline=False
    )

    embed.add_field(
        name="/news help",
        value="Show this help message",
        inline=False
    )

    embed.set_footer(text="Powered by NewsAPI")

    await interaction.response.send_message(embed=embed)


@bot.command(name="news")
@commands.cooldown(rate=1, per=5, type=commands.BucketType.user)
async def news_prefix_command(ctx: commands.Context, category: Optional[str] = None):
    try:
        if not news_client:
            embed = discord.Embed(
                title="⚠️ Error",
                description="News client not initialized. Please try again later.",
                color=ERROR_EMBED_COLOR
            )
            await ctx.send(embed=embed)
            return

        category = category.lower() if category else 'general'
        api_category = CATEGORIES.get(category, 'general')

        result = await news_client.get_top_headlines(
            category=api_category,
            country='us',
            page_size=DEFAULT_ARTICLE_COUNT
        )

        articles = result.get('articles', [])

        if not articles:
            embed = discord.Embed(
                title=f"📰 No {category.capitalize()} News Found",
                description="No news articles found at the moment.",
                color=NEWS_EMBED_COLOR
            )
            await ctx.send(embed=embed)
            return

        embed = discord.Embed(
            title=f"🌍 Latest {category.capitalize()} News Headlines",
            color=NEWS_EMBED_COLOR
        )

        for i, article in enumerate(articles[:MAX_ARTICLES_PER_PAGE], 1):
            title = article.get('title', 'No title')
            source = article.get('source', {}).get('name', 'Unknown')
            url = article.get('url', '')
            description = article.get('description', '')

            value = f"{description[:150] if description else 'No description'}...\n[Read more]({url})" if url else (description[:150] if description else 'No description')

            embed.add_field(
                name=f"{i}. {title[:80]}...",
                value=value[:500],
                inline=False
            )

        embed.set_footer(text="Powered by NewsAPI")
        await ctx.send(embed=embed)

    except Exception as e:
        embed = discord.Embed(
            title="⚠️ Error",
            description=str(e),
            color=ERROR_EMBED_COLOR
        )
        await ctx.send(embed=embed)


@bot.command(name="search")
@commands.cooldown(rate=1, per=5, type=commands.BucketType.user)
async def search_prefix_command(ctx: commands.Context, *, query: str):
    try:
        if not news_client:
            embed = discord.Embed(
                title="⚠️ Error",
                description="News client not initialized.",
                color=ERROR_EMBED_COLOR
            )
            await ctx.send(embed=embed)
            return

        result = await news_client.search_news(
            query=query,
            page_size=DEFAULT_ARTICLE_COUNT
        )

        articles = result.get('articles', [])

        if not articles:
            embed = discord.Embed(
                title=f"📰 No Results for '{query}'",
                description="No articles found.",
                color=NEWS_EMBED_COLOR
            )
            await ctx.send(embed=embed)
            return

        embed = discord.Embed(
            title=f"🔍 Search: {query}",
            color=NEWS_EMBED_COLOR
        )

        for i, article in enumerate(articles[:MAX_ARTICLES_PER_PAGE], 1):
            title = article.get('title', 'No title')
            url = article.get('url', '')
            description = article.get('description', '')

            value = f"{description[:150] if description else 'No description'}...\n[Read more]({url})" if url else (description[:150] if description else 'No description')

            embed.add_field(
                name=f"{i}. {title[:80]}...",
                value=value[:500],
                inline=False
            )

        await ctx.send(embed=embed)

    except Exception as e:
        embed = discord.Embed(
            title="⚠️ Error",
            description=str(e),
            color=ERROR_EMBED_COLOR
        )
        await ctx.send(embed=embed)


@bot.command(name="sources")
async def sources_prefix_command(ctx: commands.Context):
    embed = discord.Embed(
        title="📋 Available News Sources",
        color=NEWS_EMBED_COLOR
    )

    for source in AVAILABLE_SOURCES:
        embed.add_field(
            name=f"{source['name']}",
            value=f"ID: `{source['id']}` | {source['category'].capitalize()}",
            inline=True
        )

    await ctx.send(embed=embed)


@bot.command(name="news-help")
async def help_prefix_command(ctx: commands.Context):
    embed = discord.Embed(
        title="📰 News Bot Commands",
        color=NEWS_EMBED_COLOR
    )

    embed.add_field(
        name=f"{BOT_PREFIX}news [category]",
        value="Get latest headlines (general, tech, business, etc.)",
        inline=False
    )

    embed.add_field(
        name=f"{BOT_PREFIX}search <query>",
        value="Search for specific news",
        inline=False
    )

    embed.add_field(
        name=f"{BOT_PREFIX}sources",
        value="List all news sources",
        inline=False
    )

    embed.add_field(
        name=f"{BOT_PREFIX}news-help",
        value="Show this help message",
        inline=False
    )

    await ctx.send(embed=embed)


async def main():
    if not DISCORD_TOKEN:
        print("Error: DISCORD_TOKEN not found in .env file")
        print("Please add your Discord bot token to the .env file")
        return

    if not NEWS_API_KEY:
        print("Error: NEWS_API_KEY not found in .env file")
        print("Please add your News API key to the .env file")
        return

    print(f"Discord Token: {DISCORD_TOKEN[:20]}...")
    print(f"News API Key: {NEWS_API_KEY}")

    try:
        async with bot:
            print("Starting bot...")
            await bot.start(DISCORD_TOKEN)
    except KeyboardInterrupt:
        print("\nShutting down bot...")
        if news_client:
            await news_client.close()
    except Exception as e:
        print(f"Error starting bot: {e}")
        import traceback
        traceback.print_exc()
        if news_client:
            await news_client.close()


if __name__ == "__main__":
    asyncio.run(main())