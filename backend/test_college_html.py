
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

url = "https://www.careers360.com/university/indian-institute-of-technology-hyderabad"

response = requests.get(
    url,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=30
)

soup = BeautifulSoup(response.text, "html.parser")

keywords = [
    "website",
    "official website",
    "visit website",
    "contact details"
]

print("POSSIBLE COLLEGE WEBSITE LINKS:\n")

for link in soup.find_all("a", href=True):

    text = link.get_text(" ", strip=True)
    href = urljoin(url, link["href"])

    if any(word in text.lower() for word in keywords):

        print("TEXT:", text)
        print("URL:", href)
        print("-" * 50)
