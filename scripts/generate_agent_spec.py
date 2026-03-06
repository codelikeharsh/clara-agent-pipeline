import os
import json

ACCOUNTS_PATH = "outputs/accounts"


def generate_prompt(memo):

    company = memo.get("company_name") or "the company"

    hours = memo.get("business_hours", {})

    days = ", ".join(hours.get("days", []))
    start = hours.get("start", "")
    end = hours.get("end", "")

    prompt = f"""
You are the call answering assistant for {company}.

BUSINESS HOURS
{days} from {start} to {end}.

OFFICE HOURS FLOW

1. Greet the caller professionally
2. Ask the purpose of the call
3. Collect caller name and phone number
4. Determine if emergency or not
5. Route or transfer appropriately
6. If transfer fails apologize and promise follow up
7. Ask if they need anything else
8. Close politely

AFTER HOURS FLOW

1. Greet caller
2. Ask purpose
3. Determine if emergency
4. If emergency collect name phone address
5. Attempt transfer to emergency contact
6. If fail apologize and promise follow up
7. If non emergency take message
8. Close politely

IMPORTANT RULES

- Never mention internal systems
- Only collect required information
- Keep responses concise
"""

    return prompt.strip()


def generate_agent_spec(memo):

    return {
        "agent_name": f"{memo.get('company_name','Company')} Voice Agent",
        "version": memo.get("version", "v1"),

        "voice_style": "professional",

        "variables": {
            "timezone": memo["business_hours"].get("timezone", ""),
            "business_days": memo["business_hours"].get("days", []),
            "business_start": memo["business_hours"].get("start", ""),
            "business_end": memo["business_hours"].get("end", ""),
            "company_name": memo.get("company_name", ""),
            "office_address": memo.get("office_address", "")
        },

        "system_prompt": generate_prompt(memo),

        "call_transfer_protocol": {
            "timeout_seconds": 60,
            "retry_attempts": 1
        },

        "fallback_protocol": {
            "message": "I'm sorry, I couldn't connect the call right now. Someone will follow up shortly."
        }
    }


def run():

    accounts = os.listdir(ACCOUNTS_PATH)

    for account in accounts:

        memo_path = f"{ACCOUNTS_PATH}/{account}/v1/memo.json"

        if not os.path.exists(memo_path):
            continue

        with open(memo_path) as f:
            memo = json.load(f)

        agent = generate_agent_spec(memo)

        agent_path = f"{ACCOUNTS_PATH}/{account}/v1/agent_spec.json"

        with open(agent_path, "w") as f:
            json.dump(agent, f, indent=2)

        print(f"Generated agent spec for {account}")


if __name__ == "__main__":
    run()