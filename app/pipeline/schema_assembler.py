from app.pipeline.output_validator import normalize_plan
from schema import ContextDeeplinkResponse

def build_output(plan, resolved_actions, score):
    """
    Convert the extracted/normalized plan and resolved deeplinks
    into the official ContextDeeplinkResponse structure.
    """

    plan = normalize_plan(plan)

    contexts = []

    for resolved in resolved_actions:

        action = resolved["action"]
        deeplink_item = resolved["deeplink"]

        step_groups = []

        for group in action.stepGroups:

            actionable_deeplink = None

            if deeplink_item is not None:
                actionable_deeplink = {
                    "deeplink": deeplink_item["deeplink"],
                    "description": deeplink_item.get("description", ""),
                    "message": deeplink_item.get("message", ""),
                    "classes": deeplink_item.get("classes"),
                    "originalType": deeplink_item.get("originalType")
                }

            step_groups.append({
                "steps": group.steps,
                "validationDeeplink": None,
                "actionableDeeplink": actionable_deeplink
            })

        contexts.append({
            "actionName": action.actionName,
            "description": action.description,
            "stepGroups": step_groups,
            "category": action.category
        })

    result = {
        "contexts": [
            {
                "goal": plan.goal,
                "title": plan.title,
                "actions": contexts,
                "score": float(score)
            }
        ]
    }

    validated = ContextDeeplinkResponse.model_validate(result)

    return validated.model_dump(exclude_none=True)

    