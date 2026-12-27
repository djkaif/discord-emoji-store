
import argparse
import base64
import json
import mimetypes
import os
import re
import sys
import time
from pathlib import Path

import requests

API_URL = "https://discord.com/api/v10"
EMOJI_DIR = Path("emojis")
MAX_SIZE = 256 * 1024
IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif"}


def api_request(session, method, url, **kwargs):
    for attempt in range(8):
        response = session.request(method, url, timeout=30, **kwargs)

        if response.status_code == 429:
            data = response.json()
            delay = float(data.get("retry_after", 1))
            time.sleep(delay + 0.5)
            continue

        if not response.ok:
            raise RuntimeError(
                f"Discord API {response.status_code}: "
                f"{response.text[:500]}"
            )

        if response.status_code == 204:
            return None

        return response.json()

    raise RuntimeError("Discord rate limit retry limit exceeded.")


def get_images():
    images = {}

    if not EMOJI_DIR.exists():
        raise RuntimeError("The emojis/ directory does not exist.")

    for path in sorted(EMOJI_DIR.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in IMAGE_TYPES:
            continue

        name = path.stem.lower()

        if not re.fullmatch(r"[a-zA-Z0-9_]{2,32}", name):
            raise RuntimeError(f"Invalid emoji filename: {path}")

        if name in images:
            raise RuntimeError(f"Duplicate emoji name: {name}")

        if path.stat().st_size > MAX_SIZE:
            raise RuntimeError(f"Image exceeds 256 KiB: {path}")

        images[name] = path

    if not images:
        raise RuntimeError("No emoji images found in emojis/.")

    return images


def image_data(path):
    mime = mimetypes.guess_type(path.name)[0]

    if not mime:
        mime = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".gif": "image/gif",
            ".webp": "image/webp",
            ".avif": "image/avif"
        }[path.suffix.lower()]

    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def list_emojis(session, application_id):
    url = f"{API_URL}/applications/{application_id}/emojis"
    result = api_request(session, "GET", url)
    return result.get("items", [])


def delete_emoji(session, application_id, emoji_id):
    url = f"{API_URL}/applications/{application_id}/emojis/{emoji_id}"
    api_request(session, "DELETE", url)


def create_emoji(session, application_id, name, path):
    url = f"{API_URL}/applications/{application_id}/emojis"

    return api_request(
        session,
        "POST",
        url,
        json={
            "name": name,
            "image": image_data(path)
        }
    )


def constant_name(name):
    value = re.sub(r"\W", "_", name).upper()

    if value[0].isdigit():
        value = f"EMOJI_{value}"

    return value


def generate_module(emojis, output):
    lines = [
        '"""SuperAlpha Do application emojis."""',
        ""
    ]

    used_constants = set()

    for item in sorted(emojis, key=lambda x: x["name"]):
        name = item["name"]
        constant = constant_name(name)

        if constant in used_constants:
            raise RuntimeError(f"Duplicate Python constant: {constant}")

        used_constants.add(constant)

        emoji_id = item["id"]
        animated = item.get("animated", False)
        prefix = "a" if animated else ""

        lines.append(
            f'{constant} = "<{prefix}:{name}:{emoji_id}>"'
        )

    lines.append("")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")

    return lines[2:-1]


def upload_target(target, config, images, output, replace):
    application = config[target]
    application_id = str(application["application_id"])
    token = application["token"]

    if not application_id.isdigit() or not token:
        raise RuntimeError(f"Invalid configuration for {target}")

    session = requests.Session()
    session.headers.update({
        "Authorization": f"Bot {token}",
        "User-Agent": "SuperAlpha-Emoji-Store/1.0"
    })

    existing = {
        item["name"]: item
        for item in list_emojis(session, application_id)
    }

    uploaded = []
    skipped = []
    errors = []

    print(f"\nUploading to: {target}")

    for name, path in images.items():
        current = existing.get(name)

        try:
            if current and not replace:
                skipped.append(name)
                print(f"Skipped: {name}")
                continue

            if current and replace:
                delete_emoji(session, application_id, current["id"])
                print(f"Deleted old emoji: {name}")

            result = create_emoji(
                session,
                application_id,
                name,
                path
            )

            uploaded.append(
                f'{constant_name(name)} = '
                f'"<{"a" if result.get("animated") else ""}:'
                f'{name}:{result["id"]}>"'
            )

            print(f"Uploaded: {name}")

        except Exception as error:
            errors.append(f"{name}: {error}")
            print(f"Failed: {name} - {error}")

    all_emojis = list_emojis(session, application_id)
    module_path = output / target / "emoji.py"

    new_lines = generate_module(all_emojis, module_path)

    return {
        "target": target,
        "uploaded": uploaded,
        "skipped": skipped,
        "errors": errors,
        "module": module_path,
        "new_lines": uploaded,
        "total": len(all_emojis)
    }


def write_summary(results):
    summary = os.getenv("GITHUB_STEP_SUMMARY")

    if not summary:
        return

    with open(summary, "a", encoding="utf-8") as file:
        file.write("# Emoji Upload Report\n\n")

        for result in results:
            file.write(f'## {result["target"]}\n\n')
            file.write(f'- Uploaded: {len(result["uploaded"])}\n')
            file.write(f'- Skipped: {len(result["skipped"])}\n')
            file.write(f'- Total application emojis: {result["total"]}\n')
            file.write(f'- Generated: `{result["module"]}`\n\n')

            if result["new_lines"]:
                file.write("### New Python constants\n\n")
                file.write("```python\n")
                file.write("\n".join(result["new_lines"]))
                file.write("\n```\n\n")

            if result["errors"]:
                file.write("### Errors\n\n")

                for error in result["errors"]:
                    file.write(f"- {error}\n")

                file.write("\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True)
    parser.add_argument("--output", default="dist")
    parser.add_argument("--replace", default="false")
    args = parser.parse_args()

    replace = args.replace.lower() in ("true", "1", "yes")

    raw_config = os.getenv("DISCORD_APPLICATIONS")

    if not raw_config:
        raise RuntimeError("DISCORD_APPLICATIONS secret is missing.")

    config = json.loads(raw_config)
    images = get_images()
    output = Path(args.output)

    targets = list(config) if args.target == "all" else [args.target]

    results = []

    for target in targets:
        if target not in config:
            print(f"Unknown application target: {target}")
            continue

        try:
            result = upload_target(
                target,
                config,
                images,
                output,
                replace
            )
            results.append(result)

        except Exception as error:
            print(f"Target failed ({target}): {error}")
            results.append({
                "target": target,
                "uploaded": [],
                "skipped": [],
                "errors": [str(error)],
                "module": "Not generated",
                "new_lines": [],
                "total": 0
            })

    write_summary(results)

    if not results or any(result["errors"] for result in results):
        sys.exit(1)


if __name__ == "__main__":
    main()
