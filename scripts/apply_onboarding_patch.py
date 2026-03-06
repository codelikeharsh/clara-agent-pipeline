import os
import json
import re

ONBOARDING_PATH = "dataset/onboarding_calls"
OUTPUT_PATH = "outputs/accounts"


def generate_account_id(filename):

    num = re.findall(r"\d+", filename)

    if num:
        return f"account_{num[0]}"

    return None


def extract_updates(transcript):

    transcript = transcript.lower()

    updates = {}

    # business hours update
    match = re.search(
        r"(\d{1,2})\s*(?:am|pm)\s*(?:to|-)\s*(\d{1,2})\s*(?:am|pm)",
        transcript
    )

    if match:
        updates["business_hours"] = {
            "start": match.group(1),
            "end": match.group(2)
        }

    # emergency rules
    emergency_rules = []

    if "sprinkler leak" in transcript:
        emergency_rules.append("sprinkler leak")

    if "fire alarm" in transcript:
        emergency_rules.append("fire alarm")

    if "panel failure" in transcript:
        emergency_rules.append("panel failure")

    if "electrical outage" in transcript:
        emergency_rules.append("electrical outage")

    if emergency_rules:
        updates["emergency_definition"] = emergency_rules

    # CRM / integration detection
    if "jobber" in transcript:
        updates["integration_constraints"] = ["Jobber CRM"]

    if "servicetitan" in transcript:
        updates["integration_constraints"] = ["ServiceTitan"]

    if "housecall pro" in transcript:
        updates["integration_constraints"] = ["Housecall Pro"]

    return updates


def apply_patch(original, updates, changelog):

    for key, value in updates.items():

        if key not in original:
            original[key] = value
            changelog.append(f"Added field {key}")
            continue

        if isinstance(value, dict):

            for subkey, subvalue in value.items():

                old_value = original[key].get(subkey)

                if old_value != subvalue:
                    original[key][subkey] = subvalue
                    changelog.append(
                        f"{key}.{subkey} changed from {old_value} → {subvalue}"
                    )

        else:

            old_value = original.get(key)

            if old_value != value:
                original[key] = value
                changelog.append(
                    f"{key} updated from {old_value} → {value}"
                )

    return original


def save_v2(account_id, memo, changelog):

    v2_path = f"{OUTPUT_PATH}/{account_id}/v2"

    os.makedirs(v2_path, exist_ok=True)

    memo["version"] = "v2"
    memo["source"] = "onboarding_call"

    with open(f"{v2_path}/memo.json", "w") as f:
        json.dump(memo, f, indent=2)

    changes_path = f"{OUTPUT_PATH}/{account_id}/changes.md"

    with open(changes_path, "w") as f:
        for change in changelog:
            f.write(f"- {change}\n")


def run():

    files = sorted(os.listdir(ONBOARDING_PATH))

    for file in files:

        if not file.endswith(".txt"):
            continue

        account_id = generate_account_id(file)

        if not account_id:
            print(f"Skipping {file}, no account id detected")
            continue

        transcript_path = f"{ONBOARDING_PATH}/{file}"

        with open(transcript_path) as f:
            transcript = f.read()

        v1_path = f"{OUTPUT_PATH}/{account_id}/v1/memo.json"

        if not os.path.exists(v1_path):
            print(f"Skipping {account_id}, no v1 found")
            continue

        with open(v1_path) as f:
            memo = json.load(f)

        updates = extract_updates(transcript)

        if not updates:
            print(f"No updates detected for {account_id}")
            continue

        changelog = []

        updated_memo = apply_patch(memo, updates, changelog)

        save_v2(account_id, updated_memo, changelog)

        print(f"Updated {account_id} to v2")


if __name__ == "__main__":
    run()