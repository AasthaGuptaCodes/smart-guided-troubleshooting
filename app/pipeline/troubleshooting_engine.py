import time

from app.retrieval.semantic_retriever import SemanticRetriever
from app.retrieval.deeplink_retriever import DeeplinkRetriever
from app.extraction.structure_extractor import extract_plan
from app.loaders.siis_loader import load_siis
from app.loaders.deeplink_loader import load_deeplinks
from app.pipeline.output_validator import normalize_plan
from app.pipeline.schema_assembler import build_output


class TroubleshootingEngine:

    def __init__(
        self,
        siis_path="data/siis_responses.json",
        deeplink_path="data/deeplinks.json",
        min_siis_score=0.30,
    ):
        self.min_siis_score = min_siis_score

        # -------------------------------------------------
        # Load SIIS knowledge
        # -------------------------------------------------

        self.siis_responses = load_siis(
            siis_path
        )

        # -------------------------------------------------
        # Build SIIS semantic retriever
        # -------------------------------------------------

        self.siis_retriever = SemanticRetriever()

        self.siis_retriever.build_index(
            self.siis_responses
        )

        # -------------------------------------------------
        # Load deeplinks
        # -------------------------------------------------

        self.deeplinks = load_deeplinks(
            deeplink_path
        )

        # -------------------------------------------------
        # Build deeplink retriever
        # -------------------------------------------------

        self.deeplink_retriever = DeeplinkRetriever()

        self.deeplink_retriever.build_index(
            self.deeplinks
        )

    def troubleshoot(self, query):
        if not query.strip():
            return {"contexts": []}

    # -----------------------------
    # START TIMING
    # -----------------------------
        total_start = time.perf_counter()

    # -----------------------------
    # 1. SIIS RETRIEVAL
    # -----------------------------
        retrieval_start = time.perf_counter()

        results = self.siis_retriever.search(
            query,
            top_k=1
        )

        retrieval_end = time.perf_counter()

        print(
            f"[TIMING] SIIS retrieval: "
            f"{(retrieval_end - retrieval_start) * 1000:.2f} ms"
        )

        if not results:
            return {"contexts": []}

        siis_response, siis_score = results[0]
        if siis_score < self.min_siis_score:
            return {"contexts": []}

    # -----------------------------
    # 2. GEMINI EXTRACTION
    # -----------------------------
        extraction_start = time.perf_counter()

        plan = extract_plan(
            query,
            siis_response
        )

        plan = normalize_plan(plan)

        extraction_end = time.perf_counter()

        print(
            f"[TIMING] Gemini extraction: "
            f"{(extraction_end - extraction_start) * 1000:.2f} ms"
        )

    # -----------------------------
    # 3. DEEPLINK RESOLUTION
    # -----------------------------
        deeplink_start = time.perf_counter()

        resolved_actions = []

        for action in plan.actions:

            deeplink = None

            if action.category == "auto":

                steps = []

                for group in action.stepGroups:
                    steps.extend(group.steps)

                deeplink = self.deeplink_retriever.resolve(
                    action.actionName,
                    action.description,
                    steps=steps
                )

            resolved_actions.append({
                "action": action,
                "deeplink": deeplink
            })

        result = build_output(
            plan,
            resolved_actions,
            siis_score
        )

        deeplink_end = time.perf_counter()

        print(
            f"[TIMING] Deeplink + assembly: "
            f"{(deeplink_end - deeplink_start) * 1000:.2f} ms"
        )

    # -----------------------------
    # TOTAL
    # -----------------------------
        total_end = time.perf_counter()

        print(
            f"[TIMING] TOTAL engine: "
            f"{(total_end - total_start) * 1000:.2f} ms"
        )

        return result
