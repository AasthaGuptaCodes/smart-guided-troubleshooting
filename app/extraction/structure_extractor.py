import os
from functools import lru_cache
from typing import List

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
from pydantic import BaseModel, ValidationError

from schema import actionCategory


# ---------------------------------------------------------
# Load API key
# ---------------------------------------------------------

GEMINI_MODEL = "gemini-3.5-flash-lite"


class PlanExtractionError(Exception):
    """Gemini could not produce a valid troubleshooting plan."""


class GeminiConfigurationError(Exception):
    """The application is missing its Gemini credentials."""


@lru_cache(maxsize=1)
def get_gemini_client():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise GeminiConfigurationError("GEMINI_API_KEY is not configured.")
    return genai.Client(api_key=api_key)


# ---------------------------------------------------------
# Output models
# ---------------------------------------------------------

class ExtractedStepGroup(BaseModel):
    steps: List[str]


class ExtractedAction(BaseModel):
    actionName: str
    description: str
    category: actionCategory
    stepGroups: List[ExtractedStepGroup]


class ExtractedPlan(BaseModel):
    goal: str
    title: str
    actions: List[ExtractedAction]


# ---------------------------------------------------------
# System instructions
# ---------------------------------------------------------

SYSTEM_PROMPT = """
You are a troubleshooting-plan extraction engine.

Your job is to convert Samsung SIIS troubleshooting
knowledge into a structured troubleshooting plan.

IMPORTANT RULES:

1. Treat the SIIS content as the ONLY source of truth.

2. Do NOT use your general knowledge.

3. Do NOT expand, elaborate, explain, or infer
   instructions that are not explicitly present
   in the SIIS content.

4. Every troubleshooting action must correspond
   directly to an instruction or intervention
   explicitly stated in the SIIS content.

5. Do NOT add physical details, button combinations,
   timings, navigation paths, tools, components,
   or diagnostic procedures unless they are explicitly
   present in the SIIS content.

6. Preserve the original meaning and scope of each
   SIIS instruction.

7. Prefer concise paraphrasing over elaboration.

8. If the SIIS instruction says only "Charge the Device",
   do not invent how long to charge it, which charger
   to use, or what to inspect.

9. If the SIIS instruction says "Force a Restart",
   do not invent button combinations unless the supplied
   SIIS content explicitly provides them.

10. Do NOT invent Samsung settings, features, URLs,
   deeplinks, or solutions.

11. Each action must represent ONE physical screen
   or ONE distinct troubleshooting intervention.

12. If multiple interactions belong to the same physical
   screen, group them into one action.

13. Order actions from least disruptive to most disruptive.

14. Physical interventions should use category "manual".

15. Disruptive operations such as restart, factory reset,
   firmware update, or safe mode should use category "critical".

16. Standard Settings configuration actions should use
   category "auto".

17. Every step must be imperative.

18. Each step should describe ONE physical interaction.
 
19. A step may contain only information explicitly supported
by the SIIS content. Do not split a high-level SIIS instruction into multiple
more-specific physical operations unless the SIIS content
itself provides those operations.

20. Do not include URLs or deeplinks in steps.

21  . The goal MUST follow this exact format:

    Follow these steps to perform this <Topic> Troubleshooting

22. The title must contain 2-3 words and use sentence case.

23. The description must:
    - start with "It will"
    - contain 5-7 words
    - describe the benefit of the action.

24. Preserve the meaning of the SIIS instructions.
    Do not add information from your general knowledge.

25. If the SIIS text does not provide enough information
    to create a specific action, do not invent details.
"""


# ---------------------------------------------------------
# Gemini extraction
# ---------------------------------------------------------

def extract_plan(query: str, siis_response: dict) -> ExtractedPlan:

    title = siis_response["siis_response"]["title"]
    content = siis_response["siis_response"]["content"]

    prompt = f"""
User complaint:

{query}


SIIS troubleshooting knowledge:

Title:
{title}

Troubleshooting content:
{content}


Convert the SIIS knowledge into the required
structured troubleshooting plan.
"""
    print(f"[DEBUG] prompt length: {len(prompt)} characters")
    client = get_gemini_client()
    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json",
                response_schema=ExtractedPlan,
                temperature=0,
            ),
        )
        return ExtractedPlan.model_validate(response.parsed)
    except (errors.APIError, ValidationError) as exc:
        raise PlanExtractionError("Gemini did not return a valid troubleshooting plan.") from exc
