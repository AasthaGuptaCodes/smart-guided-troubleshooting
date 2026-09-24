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
        deeplink_path="data/deeplinks.json"
    ):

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

        # -------------------------------------------------
        # 1. Retrieve relevant SIIS knowledge
        # -------------------------------------------------

        results = self.siis_retriever.search(
            query,
            top_k=1
        )

        if not results:
            return None

        siis_response, siis_score = results[0]

        # -------------------------------------------------
        # 2. Extract structured troubleshooting plan
        # -------------------------------------------------

        plan = extract_plan(query, siis_response)

        # Normalize and validate the LLM output
        plan = normalize_plan(plan)

        # -------------------------------------------------
        # 3. Resolve deeplinks for actions
        # -------------------------------------------------
        resolved_actions = []

        for action in plan.actions:

            deeplink = None

            # Only standard Settings actions should receive
            # actionable deeplinks.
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

        # -------------------------------------------------
        # 4. Return intermediate result
        # -------------------------------------------------
        return build_output(
            plan,
            resolved_actions,
            siis_score
        )
        