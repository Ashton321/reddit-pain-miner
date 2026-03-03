import json

import requests
import re
from flask import Flask, render_template, request
from bs4 import BeautifulSoup

app = Flask(__name__)

pain_words = [
    # Desire for automation / tooling
    "manually", "spreadsheet", "automate", "wish there was",
    "is there an app", "is there a tool", "need a way to",
    "no good tool", "can't find anything", "looking for software",
    # Time & effort frustration
    "takes forever", "hours every week", "wasting time", "tedious",
    "repetitive", "every time i", "keep track", "lose track",
    # Existing solution pain
    "too expensive", "clunky", "outdated", "buggy", "doesn't work",
    "hate using", "switching between", "copy and paste",
    # Explicit pain signals
    "nightmare", "pain point", "frustrated", "overwhelmed",
    "struggling with", "no solution", "wish i could", "can't afford",
]



@app.route("/", methods=["GET", "POST"])
def index():
    subreddit = request.form.get("subreddit", "smallbusiness").strip()
    result = get_requests(subreddit)
    titles, selftexts, links = get_all_titles_and_selftexts(result)
    pain_stories = check_for_pain(titles, selftexts, links)
    return render_template("index.html", pain_stories=pain_stories, subreddit=subreddit)

def get_requests(subreddit: str) -> dict:
    url = f"https://www.reddit.com/r/{subreddit}/new.json?limit=100"

    headers = {
        "User-Agent": "PainMiner/1.0 by Ashton"
    }

    response = requests.get(url, headers=headers)
    return response.json()

def get_subreddit_titles(result: json, idx: int) -> str:
   return result['data']['children'][idx]['data']['title']

def get_subreddit_selftext(result: json, idx: int) -> str:
   return result['data']['children'][idx]['data']['selftext']



def get_all_titles_and_selftexts(result: dict) -> tuple:
    titles = []
    selftexts = []
    link = []
    children = result.get('data', {}).get('children', [])
    for post in children:
        post_data = post.get('data', {})
        titles.append(post_data.get('title', 'No title found'))
        selftexts.append(post_data.get('selftext', ''))
        permalink = post_data.get('permalink', '')
        link.append('https://reddit.com' + permalink if permalink else '')
    return titles, selftexts, link


def check_for_pain(titles: list, texts: list, links: list):
    pain_stories = []
    for title, text, link in zip(titles, texts, links):
        for pain in pain_words:
            if pain.lower() in title.lower() or pain.lower() in text.lower():
                pain_stories.append({"title": title, "text": text, "link": link})
                break
    return pain_stories
    
    
    
    
if __name__ == '__main__':
    app.run(debug=True)
    