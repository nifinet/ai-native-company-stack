"""Helper script for the lead-enrichment-brief skill.

Pulls public-web context on a lead (LinkedIn, company website) and returns
a normalized JSON dict for the skill to synthesize from.

Designed to be called by the agent as part of skill execution, or run
standalone for debugging:

    python scripts/enrich.py --name "Jane Doe" --company "Acme Corp" --company-url https://acme.example
"""

import argparse
import json
import sys
from urllib.parse import urlparse


def normalize_company_url(url: str) -> str:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url


def search_web(query: str) -> list[dict]:
    """Search the public web. In Hermes the agent uses the built-in search tool.

    This stub returns an empty list. Real implementation: the agent calls
    the built-in web search and page-extract tools that ship with Hermes.
    """
    # Placeholder: real implementation calls Hermes's built-in web search.
    return []


def extract_company_page(url: str) -> dict:
    """Extract structured signals from the company's homepage."""
    # Placeholder: real implementation uses Hermes's page-extract tool.
    return {
        "url": url,
        "stated_product": None,
        "stated_icp": None,
        "team_size_signals": [],
        "recent_announcements": [],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Enrich a lead with public-web context.")
    parser.add_argument("--name", required=True, help="Lead's full name")
    parser.add_argument("--email", default=None, help="Lead's email address")
    parser.add_argument("--company", required=True, help="Company name")
    parser.add_argument("--company-url", required=True, help="Company URL")
    parser.add_argument("--source", default=None, help="Where the lead came from")
    args = parser.parse_args()

    company_url = normalize_company_url(args.company_url)
    domain = urlparse(company_url).netloc

    context = {
        "lead": {
            "name": args.name,
            "email": args.email,
            "source": args.source,
        },
        "company": {
            "name": args.company,
            "url": company_url,
            "domain": domain,
        },
        "web_search_results": {
            "lead": search_web(f'"{args.name}" "{args.company}"'),
            "company": search_web(f'"{args.company}" site:linkedin.com'),
        },
        "company_page": extract_company_page(company_url),
    }

    json.dump(context, sys.stdout, indent=2, default=str)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
