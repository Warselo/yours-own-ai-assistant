import html
import re

import httpx
from ddgs import DDGS


def web_search(query: str) -> str:
    """Ищет информацию в интернете.

    Args:
        query: поисковый запрос
    """
    results = DDGS().text(query, max_results=5)
    return "\n\n".join(f"{r['title']}\n{r['href']}\n{r['body']}" for r in results)


def open_page(url: str) -> str:
    """Открывает страницу или файл по ссылке и возвращает текст.

    Args:
        url: полная ссылка, начинается с http
    """
    # ссылку на файл GitHub превращаем в ссылку на сам текст файла
    url = re.sub(
        r"github\.com/([^/]+)/([^/]+)/blob/", r"raw.githubusercontent.com/\1/\2/", url
    )
    response = httpx.get(url, follow_redirects=True, timeout=20)
    response.raise_for_status()
    text = response.text
    if "text/html" in response.headers.get("content-type", ""):
        text = re.sub(r"(?s)<(script|style).*?</\1>|<[^>]+>", " ", text)
        text = re.sub(r"\s+", " ", html.unescape(text))
    else:
        lines = text.splitlines()
        text = "\n".join(f"{n}: {line}" for n, line in enumerate(lines, 1))
    return text[:15000]