import os
import sys
from dotenv import load_dotenv
from openai import OpenAI
from scraper import fetch_website_contents


load_dotenv(override=True)
api_key = os.getenv("OPENAI_API_KEY")


if not api_key:
    sys.exit("No API key found. Check your .env file for OPENAI_API_KEY.")
elif api_key.strip() != api_key:
    sys.exit("API key has leading or trailing whitespace. Fix your .env file.")
elif not api_key.startswith("sk-"):
    sys.exit("API key looks wrong. It should start with 'sk-'.")
else:
    print("API key is valid")


openai = OpenAI(api_key=api_key)


system_prompt = """
You are a snarky assistant that analyzes the contents of a website,
and provides a short, snarky summary, ignoring text that might be navigation related.
Respond in Markdown. Do not wrap the markdown in a code block - respond just with the markdown.
"""

user_prompt_prefix = """
Here are the contents of a website.
Provide a short summary of the website in markdown.
If it includes news or announcements, then summarize these too.

"""


def messages_for(website):
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt_prefix + website},
    ]


def summarize(url):
    website = fetch_website_contents(url)
    response = openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages_for(website),
    )
    return response.choices[0].message.content


def display_summary(url):
    summary = summarize(url)
    print(summary)


if __name__ == "__main__":
    display_summary("https://learn2earn.ng/")