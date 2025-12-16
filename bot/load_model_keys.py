# load_model_keys.py


def load_model_keys(path: str) -> dict:
    keys = {}

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            if ":" not in line:
                continue

            name, value = line.split(":", 1)
            name = name.strip().upper()
            value = value.strip()

            if value:
                keys[name] = value

    return keys
