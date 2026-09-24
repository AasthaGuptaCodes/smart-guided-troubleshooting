from app.pipeline.troubleshooting_engine import (
    TroubleshootingEngine
)


# ---------------------------------------------------------
# Create engine
# ---------------------------------------------------------

print("Initializing troubleshooting engine...")

engine = TroubleshootingEngine()

print("Engine initialized.")


# ---------------------------------------------------------
# Test complaint
# ---------------------------------------------------------

query = (
    "My Galaxy S22 screen inputs are delayed and the touch "
    "responsiveness is laggy, causing a noticeable delay when "
    "I try to interact with the phone. "
)


# ---------------------------------------------------------
# Run troubleshooting
# ---------------------------------------------------------

print("\nRunning troubleshooting engine...")

result = engine.troubleshoot(
    query
)


# ---------------------------------------------------------
# Display result
# ---------------------------------------------------------

print("\n" + "=" * 70)
print("FINAL RESULT")
print("=" * 70)

print("\nQuery:")
print(result["query"])

print("\nSIIS similarity:")
print(result["siis_score"])

print("\nTroubleshooting plan:")
print(
    result["plan"].model_dump_json(
        indent=2
    )
)


# ---------------------------------------------------------
# Display resolved deeplinks
# ---------------------------------------------------------

print("\n" + "=" * 70)
print("DEEPLINK RESOLUTION")
print("=" * 70)

for item in result["resolved_actions"]:

    action = item["action"]

    print(
        f"\nAction: {action.actionName}"
    )

    print(
        f"Category: {action.category}"
    )

    print(
        "Deeplink:",
        item["deeplink"]
    )