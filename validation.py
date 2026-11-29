PLATFORMS = ("linkedin", "instagram", "facebook")


def validate_lead(data):
    """Check a lead. Returns a list of error messages (empty list = valid).
    The seed command and the POST route both use this same function."""
    if not isinstance(data, dict):
        return ["Lead must be a JSON object."]

    errors = []

    for field in ("name", "post_text"):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field} is required.")
        elif len(value.strip()) > 500:
            errors.append(f"{field} must be 500 characters or less.")

    for field in ("business", "city", "contact"):
        value = data.get(field)
        if value is not None and not isinstance(value, str):
            errors.append(f"{field} must be text.")
        elif isinstance(value, str) and len(value.strip()) > 500:
            errors.append(f"{field} must be 500 characters or less.")

    if data.get("platform") not in PLATFORMS:
        errors.append("platform must be one of: linkedin, instagram, facebook.")

    return errors
