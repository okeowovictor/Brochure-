import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from scraper import fetch_website_links, fetch_website_contents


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


openai = OpenAI()
MODEL = "gpt-4o-mini"

# A full Business solution
# Now we will take our project from day 1 to the next level
# BUSINESS CHALLENGE
#Create a product that builds a Brochure for a company to be used for prospective clients, investors and potential recruits.
# We will be provided a company name and thier primary website.

links = fetch_website_links("https://learn2earn.ng/")

link_system_prompt = """
You are provided with a list of links found on a website.
You are able to decide which links would be most relevant to include in a brochure about the company,
such as links to an About page , or a company page, or Careers/Jobs pages.
You should response in JSON as in this example:

{
    "links": [
        {"type": "about page", "url": "https://full.url/goes/here/about"},
        {"type": "careers page", "url": "https://another.full.url/careers"}
    ]
}
"""

def get_links_user_prompt(url):
    user_prompt = f"""
    Here is the list of links on the website {url}-
    Please decide which of these are relevant web links for a brochure about the company,
    respond with the full hhttps URL in JSON format.
    Do not include Terms of Service, Privacy, email links.

    Links(some might be relative links):
    """

    links = fetch_website_links(url)
    user_prompt += "\n".join(links)
    return user_prompt


def select_relevant_links(url):
    print(f"selecting relevant links for {url}, using model{MODEL}")
    response = openai.chat.completions.create(
        model = MODEL,
        messages = [
            {"role": "system", "content": link_system_prompt},
            {"role": "user", "content" : get_links_user_prompt(url)}
        ],
        response_format = {"type":"json_object"}
    )
    result = response.choices[0].message.content
    links = json.loads(result)
    return links
print(select_relevant_links("https://learn2earn.ng/"))

def fetch_page_and_all_relevant_links(url):
    contents = fetch_website_contents(url)
    relevant_links = select_relevant_links(url)
    result = f"## Landing Page:\n\n{contents}\n## Relevant Links:\n"
    for link in relevant_links['links']:
        result += f"\n\n### Link: {link['type']}\n"
        result += fetch_website_contents(link["url"])
    return result


brochure_system_prompt = """
You are an assistant that analyzes the contents of several relevant pages from a company website
and creates a short brochure about the company for prospective customers, investors and recruits.
Respond in markdown without code blocks.
Include details of company culture, customers and careers/jobs if you have the information.
"""

def get_brochure_user_prompt(company_name, url):
    user_prompt = f"""
You are looking at a company called: {company_name}
Here are the contents of its landing page and other relevant pages;
use this information to build a short brochure of the company in markdown without code blocks.\n\n
"""
    user_prompt += fetch_page_and_all_relevant_links(url)
    user_prompt = user_prompt[:5_000] # Truncate if more than 5,000 characters
    return user_prompt


def stream_brochure(company_name, url):
    stream = openai.chat.completions.create(
        model="gpt-6-luna",
        reasoning_effort="none",
        messages=[
            {"role": "system", "content": brochure_system_prompt},
            {"role": "user", "content": get_brochure_user_prompt(company_name, url)}
          ],
        stream=True
    )    
    response = ""

    for chunk in stream:
        content = chunk.choices[0].delta.content or ''
        response += content
        print(content, end="", flush=True)
        
    print() 
    return response

stream_brochure("Learn2Earn", "https://learn2earn.ng/")

