#!/usr/bin/env python3
"""Check .com registration status via the public Verisign RDAP service.
No packages or keys needed. Run on your own computer:

    python3 check_com_domains.py                # checks the built-in list
    python3 check_com_domains.py name1 name2    # checks names you give (with or without .com)

NOT_FOUND means the registry has no record. It is NOT a guarantee you can buy it
(premium/reserved names exist), so confirm on Namecheap before paying.
"""
import sys
import time
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor

DEFAULT_NAMES = [
    "ventaro", "nexvent", "autovent", "zenvent", "axivent", "capvent",
    "scalvent", "orbivent", "venzaro", "ventlo", "vyntro", "venqo",
    "venturo", "ventiq", "venova", "zovent", "kivent",
]

RDAP = "https://rdap.verisign.com/com/v1/domain/{}"


def check(domain):
    req = urllib.request.Request(RDAP.format(domain), headers={"Accept": "application/rdap+json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return domain, "REGISTERED" if r.status == 200 else f"UNKNOWN (HTTP {r.status})"
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return domain, "NOT_FOUND (not confirmed available)"
        if e.code == 429:
            return domain, "UNKNOWN (rate limited, wait and retry)"
        return domain, f"UNKNOWN (HTTP {e.code})"
    except Exception as e:  # timeout, DNS, etc.
        return domain, f"UNKNOWN ({type(e).__name__})"


def main():
    names = sys.argv[1:] or DEFAULT_NAMES
    domains = [n.lower() if n.lower().endswith(".com") else n.lower() + ".com" for n in names]
    start = time.time()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for domain, status in pool.map(check, domains):
            print(f"{domain:<20} {status}")
    print(f"\nDone in {time.time() - start:.1f}s. Confirm any NOT_FOUND name on Namecheap before buying.")


if __name__ == "__main__":
    main()
