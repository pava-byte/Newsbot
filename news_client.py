import asyncio
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any
import aiohttp
from config import NEWS_API_KEY, CATEGORIES, SOURCES, DEFAULT_ARTICLE_COUNT, MAX_SEARCH_RESULTS


class NewsClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://newsapi.org/v2"
        self.session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session

    async def close(self):
        if self.session and not self.session.closed:
            await self.session.close()

    async def _make_request(self, endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
        session = await self._get_session()
        params['apiKey'] = self.api_key

        url = f"{self.base_url}{endpoint}"

        try:
            async with session.get(url, params=params) as response:
                if response.status == 429:
                    raise Exception("Rate limit exceeded. Please try again later.")
                elif response.status == 401:
                    raise Exception("Invalid API key. Please check your NEWS_API_KEY in .env file.")
                elif response.status == 500:
                    raise Exception("News API server error. Please try again later.")

                data = await response.json()

                if data.get('status') == 'error':
                    raise Exception(data.get('message', 'Unknown error occurred'))

                return data
        except aiohttp.ClientError as e:
            raise Exception(f"Network error: {str(e)}")

    async def get_top_headlines(
        self,
        category: Optional[str] = None,
        country: str = 'us',
        query: Optional[str] = None,
        sources: Optional[str] = None,
        page: int = 1,
        page_size: int = DEFAULT_ARTICLE_COUNT
    ) -> Dict[str, Any]:
        params = {
            'country': country,
            'page': page,
            'pageSize': page_size
        }

        if category:
            params['category'] = CATEGORIES.get(category, category)

        if query:
            params['q'] = query

        if sources:
            params['sources'] = sources

        return await self._make_request('/top-headlines', params)

    async def search_news(
        self,
        query: str,
        sources: Optional[str] = None,
        domains: Optional[str] = None,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        language: str = 'en',
        sort_by: str = 'publishedAt',
        page: int = 1,
        page_size: int = MAX_SEARCH_RESULTS
    ) -> Dict[str, Any]:
        params = {
            'q': query,
            'language': language,
            'sortBy': sort_by,
            'page': page,
            'pageSize': page_size
        }

        if sources:
            params['sources'] = sources

        if domains:
            params['domains'] = domains

        if from_date:
            params['from'] = from_date
        else:
            params['from'] = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

        if to_date:
            params['to'] = to_date

        return await self._make_request('/everything', params)

    async def get_news_by_source(
        self,
        source: str,
        page: int = 1,
        page_size: int = DEFAULT_ARTICLE_COUNT
    ) -> Dict[str, Any]:
        params = {
            'sources': source,
            'page': page,
            'pageSize': page_size
        }

        return await self._make_request('/everything', params)

    async def get_sources(
        self,
        category: Optional[str] = None,
        language: str = 'en',
        country: str = 'us'
    ) -> Dict[str, Any]:
        params = {
            'language': language,
            'country': country
        }

        if category:
            params['category'] = category

        return await self._make_request('/sources', params)

    def format_article(self, article: Dict[str, Any]) -> str:
        title = article.get('title', 'No title')
        description = article.get('description', '')
        source = article.get('source', {}).get('name', 'Unknown source')
        author = article.get('author', '')
        url = article.get('url', '')
        published_at = article.get('publishedAt', '')

        try:
            if published_at:
                dt = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
                published_at = dt.strftime('%B %d, %Y at %H:%M UTC')
        except (ValueError, TypeError):
            pass

        format_parts = [
            f"**{title}**",
            "",
        ]

        if description:
            format_parts.append(description[:200] + "..." if len(description) > 200 else description)

        format_parts.extend([
            "",
            f"> Source: {source}",
        ])

        if author:
            format_parts.append(f"> Author: {author}")

        if published_at:
            format_parts.append(f"> Published: {published_at}")

        if url:
            format_parts.append(f"> [Read more]({url})")

        return "\n".join(format_parts)

    def format_source(self, source: Dict[str, Any]) -> str:
        name = source.get('name', 'Unknown')
        description = source.get('description', 'No description')
        category = source.get('category', 'general')
        language = source.get('language', 'en')
        country = source.get('country', 'us')

        return f"**{name}**\n{description}\n> Category: {category} | Language: {language} | Country: {country}"


async def get_news_client() -> NewsClient:
    return NewsClient(NEWS_API_KEY)