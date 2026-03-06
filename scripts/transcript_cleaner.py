import re


def clean_transcript(text):

    text = text.lower()

    fillers = [
        "um",
        "uh",
        "you know",
        "kind of",
        "sort of",
        "like",
        "i mean"
    ]

    for f in fillers:
        text = text.replace(f, "")

    noise_patterns = [
        r"hey\s+[a-z]+",
        r"how are you",
        r"can you hear me",
        r"good morning",
        r"good afternoon",
        r"thanks",
        r"thank you",
        r"okay",
        r"yeah",
        r"right"
    ]

    for pattern in noise_patterns:
        text = re.sub(pattern, "", text)

    text = re.sub(r"[^\w\s,]", "", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()