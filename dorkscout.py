#!/usr/bin/env python3
"""
DorkScout - GitHub Secret Dorking Automation Tool
Automates the discovery of leaked secrets via GitHub Search API
"""

import requests
import json
import time
import os
import sys
import argparse
from datetime import datetime
from urllib.parse import quote
from colorama import Fore, Style, init

# Initialize colorama for cross-platform colors
init(autoreset=True)

# GitHub API Configuration
GITHUB_API_URL = "https://api.github.com/search/code"
GITHUB_API_VERSION = "2022-11-28"

# Color scheme
SUCCESS = Fore.GREEN
WARNING = Fore.YELLOW
ERROR = Fore.RED
INFO = Fore.CYAN
BANNER = Fore.MAGENTA


class DorkScout:
    def __init__(self, token, target=None, output_file="results.json"):
        self.token = token
        self.target = target
        self.output_file = output_file
        self.results = []
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json",
            "X-GitHub-Api-Version": GITHUB_API_VERSION,
            "User-Agent": "DorkScout/1.0"
        })
        self.rate_limit_remaining = None
        self.rate_limit_reset = None

    def print_banner(self):
        banner = f"""
{BANNER}
██████╗  ██████╗ ██████╗ ██╗  ██╗███████╗ ██████╗ ██████╗ ██╗   ██╗████████╗
██╔══██╗██╔═══██╗██╔══██╗██║ ██╔╝██╔════╝██╔═══██╗██╔══██╗██║   ██║╚══██╔══╝
██║  ██║██║   ██║██████╔╝█████╔╝ ███████╗██║   ██║██████╔╝██║   ██║   ██║   
██║  ██║██║   ██║██╔══██╗██╔═██╗ ╚════██║██║   ██║██╔══██╗██║   ██║   ██║   
██████╔╝╚██████╔╝██║  ██║██║  ██╗███████║╚██████╔╝██████╔╝╚██████╔╝   ██║   
╚═════╝  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═════╝  ╚═════╝    ╚═╝   
{Style.RESET_ALL}
{INFO}GitHub Secret Dorking Automation Tool{Style.RESET_ALL}
{WARNING}Use responsibly and only on authorized targets{Style.RESET_ALL}
        """
        print(banner)

    def check_rate_limit(self):
        """Check GitHub API rate limit status"""
        response = self.session.get("https://api.github.com/rate_limit")
        if response.status_code == 200:
            data = response.json()
            core = data["resources"]["core"]
            self.rate_limit_remaining = core["remaining"]
            self.rate_limit_reset = core["reset"]
            
            if self.rate_limit_remaining < 10:
                reset_time = datetime.fromtimestamp(self.rate_limit_reset)
                wait_seconds = self.rate_limit_reset - int(time.time())
                print(f"{WARNING}[!] Rate limit low ({self.rate_limit_remaining} remaining)")
                print(f"{WARNING}[!] Reset at {reset_time} (waiting {wait_seconds}s)...")
                time.sleep(wait_seconds + 1)
            return True
        return False

    def search_code(self, dork, per_page=30):
        """Execute a single dork search against GitHub API"""
        query = dork
        if self.target:
            query = f"{self.target} {dork}"
        
        encoded_query = quote(query)
        url = f"{GITHUB_API_URL}?q={encoded_query}&per_page={per_page}"
        
        try:
            response = self.session.get(url)
            
            if response.status_code == 403:
                if "rate limit" in response.text.lower():
                    print(f"{ERROR}[!] Rate limit exceeded. Checking reset time...")
                    self.check_rate_limit()
                    return self.search_code(dork, per_page)
                else:
                    print(f"{ERROR}[!] Access forbidden. Check your token permissions.")
                    return None
                    
            elif response.status_code == 422:
                print(f"{ERROR}[!] Invalid search query: {dork}")
                return None
                
            elif response.status_code == 200:
                return response.json()
                
            else:
                print(f"{ERROR}[!] Unexpected status code: {response.status_code}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"{ERROR}[!] Network error: {e}")
            return None

    def process_results(self, data, dork):
        """Process and store search results"""
        if not data or "items" not in data:
            return 0
        
        count = 0
        for item in data["items"]:
            result = {
                "timestamp": datetime.now().isoformat(),
                "dork": dork,
                "repository": item["repository"]["full_name"],
                "repository_url": item["repository"]["html_url"],
                "file_path": item["path"],
                "file_url": item["html_url"],
                "score": item.get("score", 0)
            }
            
            # Try to get file content preview
            if "text_matches" in item:
                result["matches"] = [
                    match.get("fragment", "") for match in item["text_matches"]
                ]
            
            self.results.append(result)
            count += 1
            
            # Print to console
            print(f"\n{SUCCESS}[+] Found match for: {dork}")
            print(f"    Repository: {result['repository']}")
            print(f"    File: {result['file_path']}")
            print(f"    URL: {result['file_url']}")
            
        return count

    def save_results(self):
        """Save results to JSON file"""
        output_data = {
            "scan_info": {
                "timestamp": datetime.now().isoformat(),
                "target": self.target or "global",
                "total_findings": len(self.results)
            },
            "findings": self.results
        }
        
        with open(self.output_file, 'w') as f:
            json.dump(output_data, f, indent=2)
        
        print(f"\n{SUCCESS}[+] Results saved to: {self.output_file}")

    def run_dork_list(self, dork_file):
        """Execute all dorks from file"""
        if not os.path.exists(dork_file):
            print(f"{ERROR}[!] Dork file not found: {dork_file}")
            return
        
        with open(dork_file, 'r') as f:
            dorks = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        
        print(f"{INFO}[*] Loaded {len(dorks)} dorks from {dork_file}")
        print(f"{INFO}[*] Target scope: {self.target or 'Global (no target)'}\n")
        
        total_findings = 0
        
        for i, dork in enumerate(dorks, 1):
            print(f"{INFO}[{i}/{len(dorks)}] Searching: {dork[:60]}...")
            
            data = self.search_code(dork)
            
            if data:
                findings = self.process_results(data, dork)
                total_findings += findings
                
                # Respect rate limits
                if i < len(dorks):
                    time.sleep(2)  # Be nice to the API
            
            else:
                print(f"{WARNING}[-] No results or error for: {dork[:60]}")
        
        print(f"\n{SUCCESS}[+] Scan complete!")
        print(f"{SUCCESS}[+] Total findings: {total_findings}")
        
        if self.results:
            self.save_results()


def main():
    parser = argparse.ArgumentParser(
        description="DorkScout - GitHub Secret Dorking Automation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python dorkscout.py -t "org:examplecorp" -o results.json
  python dorkscout.py -t "user:johndoe" --dorks custom_dorks.txt
  python dorkscout.py  # Global search (no target)
        """
    )
    
    parser.add_argument(
        '-t', '--target',
        help='Target scope (e.g., "org:company", "user:username", "example.com")'
    )
    
    parser.add_argument(
        '-d', '--dorks',
        default='dorks.txt',
        help='Path to dorks file (default: dorks.txt)'
    )
    
    parser.add_argument(
        '-o', '--output',
        default='results.json',
        help='Output file for results (default: results.json)'
    )
    
    parser.add_argument(
        '--token',
        help='GitHub Personal Access Token (or set GITHUB_TOKEN env var)'
    )

    args = parser.parse_args()
    
    # Get token
    token = args.token or os.getenv('GITHUB_TOKEN')
    if not token:
        print(f"{ERROR}[!] GitHub token required. Use --token or set GITHUB_TOKEN env var.")
        print(f"{INFO}[*] Create token at: https://github.com/settings/tokens")
        sys.exit(1)
    
    # Initialize and run
    scout = DorkScout(token, target=args.target, output_file=args.output)
    scout.print_banner()
    scout.check_rate_limit()
    scout.run_dork_list(args.dorks)


if __name__ == "__main__":
    main()