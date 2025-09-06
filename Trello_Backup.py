import os
import json
import requests
from pathlib import Path
import re

# 🔑 Replace these with your own API key & token from https://trello.com/app-key
API_KEY = "Your API_KEY"
API_TOKEN = "Your API_TOKEN"

# 📂 Where to save backups
BACKUP_DIR = Path("trello_backups")

# Create the backup folder if it doesn't exist
BACKUP_DIR.mkdir(exist_ok=True)

# Utility: clean board names to safe filenames
def safe_filename(name: str) -> str:
    return re.sub(r'[^a-zA-Z0-9_-]', '_', name)

# 1. Get all boards for the current user
boards_url = f"https://api.trello.com/1/members/me/boards"
params = {"key": API_KEY, "token": API_TOKEN, "fields": "name"}
resp = requests.get(boards_url, params=params)

if resp.status_code != 200:
    print("❌ Error fetching boards:", resp.text)
    exit(1)

boards = resp.json()
print(f"✅ Found {len(boards)} boards")

# 2. Backup each board
for board in boards:
    board_id = board["id"]
    board_name = safe_filename(board["name"])
    print(f"⬇️ Backing up: {board_name}")

    board_url = f"https://api.trello.com/1/boards/{board_id}"
    params = {
        "key": API_KEY,
        "token": API_TOKEN,
        "fields": "all",
        "lists": "all",
        "cards": "all",
        "checklists": "all",
        "members": "all",
    }

    r = requests.get(board_url, params=params)
    if r.status_code == 200:
        data = r.json()
        out_file = BACKUP_DIR / f"{board_name}.json"
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"   ✅ Saved to {out_file}")
    else:
        print(f"   ❌ Error fetching board {board_name}: {r.text}")

print("🎉 Backup complete!")
