import json
import os
from pathlib import Path

import aiofiles
import httpx
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")


class GoogleScraper:

    base_url: str = "https://google.serper.dev/search"

    def __init__(self):
        self.client = httpx.AsyncClient()
        self.headers = {
            "X-API-KEY": os.getenv("X_API_KEY"),
            "Content-Type": "application/json",
        }

    async def fetch_data(self, search_query: str) -> dict:
        payload = {"q": search_query, "gl": "cz", "hl": "cs"}
        response = await self.client.post(
            self.base_url, headers=self.headers, json=payload
        )
        response.raise_for_status()
        return response.json()

    @staticmethod
    def manipulate_data(json_data: dict) -> list[dict]:
        organic_search_list = []

        organic_list = json_data.get("organic", [])
        for dct in organic_list:
            one_search_dict = dict(
                title=dct.get("title"),
                link=dct.get("link"),
                snippet=dct.get("snippet"),
                date=dct.get("date"),
            )
            organic_search_list.append(one_search_dict)

        return organic_search_list

    @staticmethod
    async def write_into_file(data: list[dict], search_id: str):
        async with aiofiles.open(
            f"result_{search_id}.json", mode="w", encoding="utf-8"
        ) as f:
            content = json.dumps(data, ensure_ascii=False, indent=4)
            await f.write(content)

    @staticmethod
    async def read_from_file(search_id: str):
        async with aiofiles.open(
            f"result_{search_id}.json", mode="r", encoding="utf-8"
        ) as f:
            content = await f.read()
            return json.loads(content)
