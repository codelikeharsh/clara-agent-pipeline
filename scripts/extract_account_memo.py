import os
import json
import re
import logging
from datetime import datetime
from transcript_cleaner import clean_transcript

DATASET_PATH = "dataset/demo_calls"
OUTPUT_PATH = "outputs/accounts"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def generate_account_id(filename):

    num = re.findall(r"\d+", filename)

    if num:
        return f"account_{num[0]}"

    return f"account_{int(datetime.now().timestamp())}"

def split_sentences(text):
    """
    Splits transcript into sentences safely even if punctuation is messy.
    """
    lines = text.split("\n")

    sentences = []

    for line in lines:
        line = line.strip()

        if not line:
            continue

        # split if punctuation exists
        parts = re.split(r"[.!?]", line)

        for p in parts:
            p = p.strip()
            if p:
                sentences.append(p)

    return sentences
# --------------------------------------------------
# COMPANY NAME EXTRACTION (Improved)
# --------------------------------------------------
def extract_company_name(text):

    sentences = split_sentences(text)

    # Only check first few sentences
    intro = sentences[:5]

    for sentence in intro:

        s = sentence.lower()

        # pattern: "this is Ben from BrightSpark Electrical"
        match = re.search(
            r"this\s+is\s+[a-z]+\s+from\s+([a-z\s]+)",
            s
        )

        if match:

            words = match.group(1).split()

            # stop if next sentence starts
            stop_words = ["we", "our", "and"]

            company = []

            for w in words:
                if w in stop_words:
                    break
                company.append(w)

            if company:
                return " ".join(company).title()

        # pattern: "our company is called Arctic Air HVAC"
        match = re.search(
            r"company\s+(?:is\s+called|called|named)\s+([a-z\s]+)",
            s
        )

        if match:

            words = match.group(1).split()

            return " ".join(words[:4]).title()

    return None

# --------------------------------------------------
# BUSINESS HOURS
# --------------------------------------------------
def extract_business_hours(text):

    hours = {
        "days": [],
        "start": "",
        "end": "",
        "timezone": ""
    }

    text_lower = text.lower()

    if "monday" in text_lower:
        hours["days"] = [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday"
        ]

    match = re.search(
        r"(\d{1,2})\s*(?:am|pm)\s*(?:to|-)\s*(\d{1,2})\s*(?:am|pm)",
        text_lower
    )

    if match:
        hours["start"] = match.group(1)
        hours["end"] = match.group(2)

    return hours


# --------------------------------------------------
# SERVICE EXTRACTION
# --------------------------------------------------
def extract_services(text):

    sentences = split_sentences(text)

    service_triggers = [
        "we handle",
        "we provide",
        "we specialize in",
        "we mainly handle",
        "we offer"
    ]

    services = []

    for sentence in sentences:

        s = sentence.lower()

        for trigger in service_triggers:

            if trigger in s:

                # get text after trigger
                part = s.split(trigger)[1]

                # split by comma or "and"
                items = re.split(r",|and", part)

                for item in items:

                    service = item.strip()

                    # remove filler words
                    service = re.sub(
                        r"\b(for|the|some|mainly|mostly)\b",
                        "",
                        service
                    ).strip()

                    if len(service) > 3:
                        services.append(service)

    # normalize duplicates
    normalized = []

    for s in services:

        if "sprinkler" in s:
            normalized.append("sprinkler repair")

        elif "alarm" in s:
            normalized.append("fire alarm inspection")

        elif "hvac" in s:
            normalized.append("hvac service")

        elif "electrical" in s:
            normalized.append("electrical service")

        elif "panel" in s:
            normalized.append("panel change")

        elif "ev charger" in s:
            normalized.append("ev charger installation")

        elif "troubleshoot" in s:
            normalized.append("electrical troubleshooting")

        else:
            normalized.append(s)

    return list(set(normalized))

# --------------------------------------------------
# EMERGENCY EXTRACTION
# --------------------------------------------------
def extract_emergencies(text):

    text_lower = text.lower()

    triggers = [
        "sprinkler leak",
        "fire alarm",
        "alarm triggered",
        "system failure",
        "emergency",
        "urgent"
    ]

    found = []

    for t in triggers:
        if t in text_lower:
            found.append(t)

    return list(set(found))


# --------------------------------------------------
# BUILD ACCOUNT MEMO
# --------------------------------------------------
def build_memo(account_id, transcript):

    memo = {
        "account_id": account_id,
        "company_name": extract_company_name(transcript),
        "office_address": "",

        "business_hours": extract_business_hours(transcript),

        "services_supported": extract_services(transcript),

        "emergency_definition": extract_emergencies(transcript),

        "emergency_routing_rules": {
            "primary_contact": "",
            "secondary_contact": "",
            "transfer_order": [],
            "notes": ""
        },

        "non_emergency_routing_rules": {
            "during_hours": "",
            "after_hours": ""
        },

        "call_transfer_rules": {
            "timeout_seconds": "",
            "retry_attempts": "",
            "failure_message": ""
        },

        "integration_constraints": [],

        "after_hours_flow_summary": "",

        "office_hours_flow_summary": "",

        "questions_or_unknowns": [],

        "notes": "",

        "version": "v1",
        "source": "demo_call"
    }

    if memo["company_name"] is None:
        memo["questions_or_unknowns"].append(
            "company_name not clearly mentioned in transcript"
        )

    if not memo["services_supported"]:
        memo["questions_or_unknowns"].append(
            "services mentioned but extraction uncertain"
        )

    if not memo["emergency_definition"]:
        memo["questions_or_unknowns"].append(
            "emergency_definition missing"
        )

    return memo


# --------------------------------------------------
# SAVE OUTPUT
# --------------------------------------------------
def save_output(account_id, memo, cleaned_transcript):

    account_path = f"{OUTPUT_PATH}/{account_id}/v1"

    os.makedirs(account_path, exist_ok=True)

    with open(f"{account_path}/memo.json", "w") as f:
        json.dump(memo, f, indent=2)

    with open(f"{account_path}/clean_transcript.txt", "w") as f:
        f.write(cleaned_transcript)


# --------------------------------------------------
# MAIN PIPELINE
# --------------------------------------------------
def run_pipeline():

    files = os.listdir(DATASET_PATH)

    for file in files:

        if not file.endswith(".txt"):
            continue

        logging.info(f"Processing {file}")

        path = f"{DATASET_PATH}/{file}"

        with open(path, "r", encoding="utf-8") as f:
            raw = f.read()

        transcript = clean_transcript(raw)

        account_id = generate_account_id(file)

        memo = build_memo(account_id, transcript)

        save_output(account_id, memo, transcript)

        logging.info(f"Generated memo for {account_id}")


if __name__ == "__main__":
    run_pipeline()