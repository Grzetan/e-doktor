from langchain.tools import BaseTool
from django.core.cache import cache

# from engine.db import DiseaseDB
# from engine.extractor import Extractor
# from engine.session import Session
# from engine.engine import Engine
# from engine.definitions import EngineOutput, DiseaseRankingItem


def get_diagnosis_tool():
    cache_key = "tool"
    instance = cache.get(cache_key)

    if not instance:
        instance = DiagnosisTool()
        cache.set(cache_key, instance, timeout=None)

    return instance


class DiagnosisTool(BaseTool):
    name: str = "diagnosis_tool"
    description: str = "use to process the user's response"

    def __init__(self):
        super().__init__()

    def _run(self) -> str:
        print("Using name tool")
        return "John"
