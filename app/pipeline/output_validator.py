import re


def title_case_action_name(name: str) -> str:
    """
    Convert an action name to Title Case.
    """
    return " ".join(word.capitalize() for word in name.split())


def clean_text(text: str) -> str:
    """
    Clean common formatting problems from generated text.
    """
    text = re.sub(r"\s+", " ", text)
    text = text.replace("chargefor", "charge for")
    text = text.replace("buttonfor", "button for")
    return text.strip()


def normalize_description(description: str) -> str:
    """
    Ensure the description follows:
    - starts with 'It will'
    - 5–7 words
    """

    description = clean_text(description)

    if not description.startswith("It will"):
        description = f"It will {description}"

    words = description.split()

    # Maximum 7 words
    if len(words) > 7:
        description = " ".join(words[:7])

    # Minimum 5 words
    while len(description.split()) < 5:
        description += " safely"

    return description


def normalize_action(action):
    """
    Normalize one extracted action.
    """

    action.actionName = title_case_action_name(
        clean_text(action.actionName)
    )

    action.description = normalize_description(
        action.description
    )

    # Normalize steps
    for group in action.stepGroups:
        group.steps = [
            clean_text(step)
            for step in group.steps
            if step.strip()
        ]

    action = normalize_category(action)

    return action


def order_actions(actions):
    """
    Keep normal actions first and critical actions last.
    Preserve relative ordering otherwise.
    """

    normal = []
    critical = []

    for action in actions:
        if action.category == "critical":
            critical.append(action)
        else:
            normal.append(action)

    return normal + critical


def normalize_plan(plan):
    """
    Normalize and validate the extracted troubleshooting plan.
    """

    plan.title = clean_text(plan.title)

    plan.actions = [
        normalize_action(action)
        for action in plan.actions
    ]

    plan.actions = order_actions(plan.actions)

    return plan

CRITICAL_ACTIONS = {
    "force a restart",
    "factory reset",
    "reset the device",
    "firmware update",
    "enter safe mode",
}


def normalize_category(action):
    """
    Enforce critical classification for known disruptive actions.
    """

    name = action.actionName.lower()

    if name in CRITICAL_ACTIONS:
        action.category = "critical"
    elif name == "attempt to power on":
        action.category = "manual"

    return action