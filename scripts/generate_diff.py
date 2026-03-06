import os
import json

ACCOUNTS_PATH = "outputs/accounts"

def compare_dicts(d1, d2, prefix=""):

    changes = []

    for key in d1:

        if key not in d2:
            continue

        if isinstance(d1[key], dict):
            changes += compare_dicts(d1[key], d2[key], f"{prefix}{key}.")
        else:
            if d1[key] != d2[key]:
                changes.append(
                    f"{prefix}{key}: {d1[key]} → {d2[key]}"
                )

    return changes


def run():

    accounts = os.listdir(ACCOUNTS_PATH)

    for account in accounts:

        v1_path = f"{ACCOUNTS_PATH}/{account}/v1/memo.json"
        v2_path = f"{ACCOUNTS_PATH}/{account}/v2/memo.json"

        if not os.path.exists(v1_path) or not os.path.exists(v2_path):
            continue

        with open(v1_path) as f:
            v1 = json.load(f)

        with open(v2_path) as f:
            v2 = json.load(f)

        changes = compare_dicts(v1, v2)

        diff_path = f"{ACCOUNTS_PATH}/{account}/diff.txt"

        with open(diff_path, "w") as f:

            for change in changes:
                f.write(change + "\n")

        print(f"Generated diff for {account}")


if __name__ == "__main__":
    run()