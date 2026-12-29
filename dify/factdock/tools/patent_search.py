from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.factdock_api import call_engine, run, split_list


def split_places(value: Any) -> tuple[dict[str, str], ...]:
    """'KR, CH:it' -> ({'country': 'KR'}, {'country': 'CH', 'language': 'it'}). 'none' -> () (English only)."""
    out: list[dict[str, str]] = []
    for item in split_list(value):
        if item.lower() == "none":
            continue
        country, _, language = item.partition(":")
        place = {"country": country.strip().upper()}
        if language.strip():
            place["language"] = language.strip()
        out.append(place)
    return tuple(out)  # a tuple, because call_engine leaves out empty lists and "English only" must be sent


class PatentSearchTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        p = tool_parameters
        keywords = split_list(p.get("keywords"))
        countries = (p.get("countries") or "").strip()
        summary = (p.get("summary") or "").strip()
        args = {
            "invention": None if summary else p.get("invention"),
            "search_token": (p.get("search_token") or "").strip(),
            "summary": summary,
            "keywords": keywords,
            "places": split_places(countries) if keywords and countries else None,
            "period": p.get("period") or "wide",
            "applicant": p.get("applicant"),
            "classes": p.get("classes"),
            "lang": (p.get("lang") or "").strip(),
        }
        yield from run(self, self.runtime.credentials.get("factdock_api_key"), lambda k: call_engine(k, "patent_search", args))
