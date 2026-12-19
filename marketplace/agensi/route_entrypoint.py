def main():
    import json
    import sys

    limit = 20_000  # Characters of total input; documented in SKILL.md.
    try:
        data = sys.stdin.read(limit + 1)
        if len(data) > limit:
            raise ValueError
        request = json.loads(data)
        flags = {"corrected", "same_failure", "essential"}
        fields = flags | {"objective", "remaining_percent", "policy", "event", "escalations"}
        if type(request) is not dict or request.keys() - fields:
            raise ValueError
        objective = request.get("objective")
        if not isinstance(objective, str) or not objective.strip() or len(objective) > 8_000:
            raise ValueError
        remaining = request.get("remaining_percent")
        if remaining is not None and (type(remaining) not in (float, int) or not 0 <= remaining <= 100):
            raise ValueError
        mode = request.get("policy")
        if mode is not None and mode not in ("balanced", "economy", "quality", "conservation"):
            raise ValueError
        event = request.get("event", "none")
        used = request.get("escalations", 0)
        if event not in EVENTS or type(used) is not int or not 0 <= used <= 2:
            raise ValueError
        if any(type(request.get(key, False)) is not bool for key in flags):
            raise ValueError
        attempted = request.get("corrected", False)
        matched = request.get("same_failure", False)
        if matched and not attempted:
            raise ValueError
    except (ValueError, RecursionError):
        print("Provide a valid routing request as JSON on stdin.", file=sys.stderr)
        return 2
    result = decide(Config(), objective, event=event, used=used, attempted=attempted, matched_failure=matched,
                    remaining=remaining, operating_mode=mode, essential=request.get("essential", False))
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
