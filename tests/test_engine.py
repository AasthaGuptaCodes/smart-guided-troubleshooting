if __name__ == "__main__":
    import json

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
        "I try to interact with the phone."
    )


    # ---------------------------------------------------------
    # Run complete engine
    # ---------------------------------------------------------

    print("\nRunning troubleshooting engine...")

    result = engine.troubleshoot(query)


    # ---------------------------------------------------------
    # Display final API response
    # ---------------------------------------------------------

    print("\n" + "=" * 70)
    print("FINAL API RESPONSE")
    print("=" * 70)

    print(
        json.dumps(
            result,
            indent=2
        )
    )
