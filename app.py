#!/usr/bin/env python3
"""DomainSnap - Simple .com domain availability checker"""
from http.server import HTTPServer, SimpleHTTPRequestHandler
import urllib.request
import urllib.error
import json
import re

RDAP = "https://rdap.verisign.com/com/v1/domain/{}"


def check_domain(domain):
    """Check if a .com domain is registered via Verisign RDAP"""
    domain = domain.lower().strip()
    if not domain.endswith(".com"):
        domain += ".com"
    
    # Validate domain format
    if not re.match(r'^[a-z0-9-]+\.com$', domain):
        return {"domain": domain, "status": "INVALID", "message": "Invalid domain format"}
    
    req = urllib.request.Request(RDAP.format(domain), headers={"Accept": "application/rdap+json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return {"domain": domain, "status": "REGISTERED", "message": "Domain is taken"}
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {"domain": domain, "status": "AVAILABLE", "message": "Domain may be available"}
        if e.code == 429:
            return {"domain": domain, "status": "RATE_LIMITED", "message": "Too many requests, wait a moment"}
        return {"domain": domain, "status": "ERROR", "message": f"HTTP error {e.code}"}
    except Exception as e:
        return {"domain": domain, "status": "ERROR", "message": str(e)}


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode())
        elif self.path.startswith("/check?"):
            query = self.path.split("?", 1)[1] if "?" in self.path else ""
            params = dict(p.split("=") for p in query.split("&") if "=" in p)
            domain = params.get("domain", "")
            
            result = check_domain(domain)
            
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(result).encode())
        else:
            self.send_error(404)
    
    def log_message(self, format, *args):
        pass  # Suppress logging


HTML_PAGE = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DomainSnap - Check .com Domains</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: #f5f5f5;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 60px 20px;
        }
        h1 {
            font-size: 2.5rem;
            font-weight: 700;
            color: #1a1a1a;
            margin-bottom: 8px;
        }
        .tagline {
            color: #666;
            margin-bottom: 40px;
        }
        .search-box {
            display: flex;
            gap: 10px;
            margin-bottom: 40px;
            width: 100%;
            max-width: 500px;
        }
        input[type="text"] {
            flex: 1;
            padding: 16px 20px;
            font-size: 1.1rem;
            border: 2px solid #ddd;
            border-radius: 8px;
            outline: none;
            transition: border-color 0.2s;
        }
        input[type="text"]:focus {
            border-color: #0066ff;
        }
        button {
            padding: 16px 32px;
            font-size: 1.1rem;
            font-weight: 600;
            background: #0066ff;
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            transition: background 0.2s;
        }
        button:hover {
            background: #0052cc;
        }
        button:disabled {
            background: #ccc;
            cursor: not-allowed;
        }
        #results {
            width: 100%;
            max-width: 500px;
        }
        .result {
            background: white;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 12px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }
        .domain-name {
            font-size: 1.2rem;
            font-weight: 600;
            color: #1a1a1a;
        }
        .status {
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
        }
        .status-available {
            background: #d4edda;
            color: #155724;
        }
        .status-registered {
            background: #f8d7da;
            color: #721c24;
        }
        .status-error {
            background: #fff3cd;
            color: #856404;
        }
        .loading {
            text-align: center;
            color: #666;
            padding: 20px;
        }
        .footer {
            margin-top: auto;
            padding-top: 60px;
            color: #999;
            font-size: 0.85rem;
        }
    </style>
</head>
<body>
    <h1>DomainSnap</h1>
    <p class="tagline">Check .com domain availability instantly</p>
    
    <div class="search-box">
        <input type="text" id="domainInput" placeholder="Enter domain name (e.g., mysite)" autofocus>
        <button id="checkBtn" onclick="checkDomain()">Check</button>
    </div>
    
    <div id="results"></div>
    
    <p class="footer">Powered by Verisign RDAP</p>

    <script>
        const input = document.getElementById('domainInput');
        const btn = document.getElementById('checkBtn');
        const results = document.getElementById('results');

        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') checkDomain();
        });

        async function checkDomain() {
            const domain = input.value.trim();
            if (!domain) return;

            btn.disabled = true;
            btn.textContent = 'Checking...';
            results.innerHTML = '<div class="loading">Checking ' + escapeHtml(domain) + '.com...</div>';

            try {
                const res = await fetch('/check?domain=' + encodeURIComponent(domain));
                const data = await res.json();
                
                let statusClass = 'status-error';
                if (data.status === 'AVAILABLE') statusClass = 'status-available';
                else if (data.status === 'REGISTERED') statusClass = 'status-registered';

                results.innerHTML = `
                    <div class="result">
                        <span class="domain-name">${escapeHtml(data.domain)}</span>
                        <span class="status ${statusClass}">${escapeHtml(data.status)}</span>
                    </div>
                    <p style="color:#666; font-size:0.9rem; margin-top:8px;">${escapeHtml(data.message)}</p>
                `;
            } catch (err) {
                results.innerHTML = '<div class="result"><span>Error checking domain</span></div>';
            }

            btn.disabled = false;
            btn.textContent = 'Check';
        }

        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }
    </script>
</body>
</html>
'''


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 8000))
    print(f"DomainSnap is running at http://localhost:{port}")
    print("Press Ctrl+C to stop")
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
