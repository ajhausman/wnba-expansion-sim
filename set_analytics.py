"""Add the Cloudflare Web Analytics visitor counter to every page (or update its token).
Usage: python3 set_analytics.py <token>   (the token is public; it ships in every page)
Get the token in Cloudflare: Web Analytics > Add a site > ajhausman.github.io.
The boards are templates for pipeline/gen_boards.py and gen_resolution.py, so the counter
carries into future builds once it is set here."""
import glob, re, sys

tok = sys.argv[1]
assert re.fullmatch(r"[0-9a-f]{32}", tok), "a Cloudflare Web Analytics token is 32 hex characters"

SNIPPET = (
    "<!-- Cloudflare Web Analytics - cookieless, no fingerprinting, no consent banner needed.\n"
    "     Set the token with: python3 set_analytics.py <your-token> -->\n"
    '<script defer src="https://static.cloudflareinsights.com/beacon.min.js"\n'
    "        data-cf-beacon='{\"token\": \"%s\"}'></script>\n"
)

for f in sorted(glob.glob("*.html")):
    s = open(f, encoding="utf-8").read()
    if "data-cf-beacon" in s:
        n = re.sub(r'(data-cf-beacon=\'\{"token": ")[^"]*(")', r"\g<1>" + tok + r"\2", s)
    elif "</body>" in s:
        i = s.rindex("</body>")
        n = s[:i] + SNIPPET % tok + s[i:]
    else:
        continue
    if n != s:
        open(f, "w", encoding="utf-8").write(n)
        print("set", f)

print("Also restore the README Privacy section (see git history before the counter was removed).")
