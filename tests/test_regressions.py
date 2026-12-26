from importlib import import_module
from unittest import TestCase
from unittest.mock import Mock, patch

from fastapi import HTTPException

from app.cache.query_cache import QueryCache
from app.extraction.structure_extractor import ExtractedPlan
from app.pipeline.troubleshooting_engine import TroubleshootingEngine


ARTICLE = {
    "siis_response": {
        "title": "Blank display",
        "content": "Charge the device.",
    }
}

PLAN = {
    "goal": "Troubleshoot a blank display",
    "title": "Blank display",
    "actions": [
        {
            "actionName": "Charge the device",
            "description": "It will restore battery power",
            "category": "manual",
            "stepGroups": [{"steps": ["Charge the device."]}],
        }
    ],
}


class QueryCacheTests(TestCase):
    def test_normalized_repeat_is_a_hit(self):
        cache = QueryCache()
        result = {"contexts": [{"title": "Enable Bluetooth"}]}
        cache.set("How do I turn on Bluetooth?", result)

        self.assertEqual(cache.get("  How do I TURN ON   Bluetooth?  "), result)

    def test_opposite_setting_and_different_feature_are_misses(self):
        cache = QueryCache()
        cache.set("How do I turn on Bluetooth?", {"contexts": [{"title": "Enable Bluetooth"}]})

        self.assertIsNone(cache.get("How do I turn off Bluetooth?"))
        self.assertIsNone(cache.get("How do I turn on Wi-Fi?"))

    def test_cache_evicts_the_least_recently_used_query(self):
        cache = QueryCache(max_entries=2)
        cache.set("Bluetooth", {"contexts": []})
        cache.set("Wi-Fi", {"contexts": []})
        cache.get("Bluetooth")
        cache.set("Display", {"contexts": []})

        self.assertIsNone(cache.get("Wi-Fi"))
        self.assertIsNotNone(cache.get("Bluetooth"))
        self.assertIsNotNone(cache.get("Display"))
        self.assertEqual(cache.size(), 2)


class TroubleshootApiTests(TestCase):
    @classmethod
    def setUpClass(cls):
        with patch("app.pipeline.troubleshooting_engine.SemanticRetriever"), patch(
            "app.pipeline.troubleshooting_engine.DeeplinkRetriever"
        ):
            cls.api = import_module("app.api")
            cls.engine = TroubleshootingEngine()

    def setUp(self):
        self.engine.siis_retriever.search.reset_mock(return_value=True)
        engine_patch = patch.object(self.api, "engine", self.engine)
        cache_patch = patch.object(self.api, "cache", QueryCache())
        engine_patch.start()
        cache_patch.start()
        self.addCleanup(engine_patch.stop)
        self.addCleanup(cache_patch.stop)

    def test_unrelated_query_returns_empty_without_calling_gemini(self):
        self.engine.siis_retriever.search.return_value = [(ARTICLE, 0.027)]
        with patch("app.extraction.structure_extractor.get_gemini_client") as gemini:
            response = self.api.troubleshoot(self.api.TroubleshootRequest(query="How do I cook pasta?"))

        self.assertEqual(response["response"], {"contexts": []})
        self.assertIsNone(response["meta"]["model"])
        self.assertEqual(self.api.cache.size(), 0)
        gemini.assert_not_called()

    def test_blank_query_does_not_search(self):
        response = self.api.troubleshoot(self.api.TroubleshootRequest(query="  "))

        self.assertEqual(response["response"], {"contexts": []})
        self.engine.siis_retriever.search.assert_not_called()

    def test_relevant_query_generates_and_caches_a_plan(self):
        self.engine.siis_retriever.search.return_value = [(ARTICLE, 0.6849)]
        gemini_client = Mock()
        gemini_client.models.generate_content.return_value.parsed = ExtractedPlan.model_validate(PLAN)
        request = self.api.TroubleshootRequest(query="My Galaxy phone screen is black")
        with patch("app.extraction.structure_extractor.get_gemini_client", return_value=gemini_client):
            first = self.api.troubleshoot(request)
            repeated = self.api.troubleshoot(request)

        self.assertEqual(first["response"]["contexts"][0]["title"], "Blank display")
        self.assertEqual(repeated["response"], first["response"])
        self.assertFalse(first["meta"]["cache_hit"])
        self.assertTrue(repeated["meta"]["cache_hit"])
        gemini_client.models.generate_content.assert_called_once()

    def test_invalid_gemini_category_returns_502_without_caching(self):
        self.engine.siis_retriever.search.return_value = [(ARTICLE, 0.6849)]
        invalid_plan = {**PLAN, "actions": [{**PLAN["actions"][0], "category": "automatic"}]}
        gemini_client = Mock()
        gemini_client.models.generate_content.return_value.parsed = invalid_plan
        request = self.api.TroubleshootRequest(query="My Galaxy phone screen is black")
        with patch("app.extraction.structure_extractor.get_gemini_client", return_value=gemini_client):
            with self.assertRaises(HTTPException) as raised:
                self.api.troubleshoot(request)

        self.assertEqual(raised.exception.status_code, 502)
        self.assertEqual(self.api.cache.size(), 0)
