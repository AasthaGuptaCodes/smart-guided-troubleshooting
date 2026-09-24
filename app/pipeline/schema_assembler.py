from schema import ContextDeeplinkResponse
from app.pipeline.output_validator import normalize_plan


def build_output(plan, resolved_actions, score):
    """
    Build and validate the final troubleshooting response.
    """

    plan = normalize_plan(plan)

    actions = []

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

        actions.append({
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
                "actions": actions,
                "score": float(score)
            }
        ]
    }

    # Final schema validation
    validated = ContextDeeplinkResponse.model_validate(result)

    return validated.model_dump(exclude_none=True)

    