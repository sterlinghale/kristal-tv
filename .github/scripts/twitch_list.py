# Writes out/twitch.json: the most watched live Twitch channels, all languages and a few chosen ones.
# Needs TWITCH_ID and TWITCH_SECRET (a Twitch developer app). Without them it writes nothing.
import json, os, sys, time, urllib.parse, urllib.request

CID, SECRET = os.environ.get("TWITCH_ID", "").strip(), os.environ.get("TWITCH_SECRET", "").strip()
if not CID or not SECRET:
    print("TWITCH_ID / TWITCH_SECRET are not set: nothing to do.")
    sys.exit(0)

LANGS = ["", "en", "tr", "es", "de", "fr", "pt", "ja"]
HIDE = {"SexualThemes", "Gambling"}      # streams Twitch labels this way stay off the TV


def call(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


tok = call("https://id.twitch.tv/oauth2/token",
           urllib.parse.urlencode({"client_id": CID, "client_secret": SECRET,
                                   "grant_type": "client_credentials"}).encode())["access_token"]
head = {"Client-Id": CID, "Authorization": "Bearer " + tok}

out = {"t": int(time.time()), "l": {}}
for lang in LANGS:
    q = {"first": "40", "type": "live"}
    if lang:
        q["language"] = lang
    rows = []
    for s in call("https://api.twitch.tv/helix/streams?" + urllib.parse.urlencode(q), headers=head).get("data", []):
        if HIDE & set(s.get("content_classification_labels") or []):
            continue
        rows.append([s["user_login"], s["user_name"], (s.get("title") or "")[:140], s.get("game_name") or "",
                     int(s.get("viewer_count") or 0),
                     (s.get("thumbnail_url") or "").replace("{width}", "440").replace("{height}", "248")])
        if len(rows) == 24:
            break
    out["l"][lang or "all"] = rows
    print(lang or "all", len(rows))

os.makedirs("out", exist_ok=True)
with open("out/twitch.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
