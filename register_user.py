#!/usr/bin/env python3
"""
Register a new user for git-chat.

Usage:
  python3 register_user.py

This will prompt for a username and password, then create the
user file at users/<username>.json with a salted SHA-256 hash.

Optionally, you can include a GitHub Personal Access Token (PAT)
so the user can send messages directly (faster) instead of going
through GitHub Actions (slower but no PAT needed).
"""

import hashlib
import secrets
import json
import os
import sys

def main():
    print("╔══════════════════════════════╗")
    print("║   git-chat user registration ║")
    print("╚══════════════════════════════╝")
    print()

    username = input("Username: ").strip().lower()
    if not username or not all(c.isalnum() or c in '-_' for c in username):
        print("Error: username must be alphanumeric (dashes/underscores ok)")
        sys.exit(1)

    password = input("Password: ").strip()
    if len(password) < 4:
        print("Error: password must be at least 4 characters")
        sys.exit(1)

    token = input("GitHub PAT (optional, press Enter to skip): ").strip()

    # Generate salt and hash
    salt = secrets.token_hex(16)
    password_hash = hashlib.sha256((password + salt).encode()).hexdigest()

    user_data = {
        "username": username,
        "password_hash": password_hash,
        "salt": salt,
        "created": "auto",
    }

    if token:
        user_data["token"] = token

    # Write file
    os.makedirs("users", exist_ok=True)
    filepath = f"users/{username}.json"

    if os.path.exists(filepath):
        overwrite = input(f"'{filepath}' already exists. Overwrite? (y/n): ").strip().lower()
        if overwrite != 'y':
            print("Aborted.")
            sys.exit(0)

    with open(filepath, 'w') as f:
        json.dump(user_data, f, indent=2)

    print()
    print(f"✓ Created {filepath}")
    print()
    print("Next steps:")
    print(f"  1. git add {filepath}")
    print(f"  2. git commit -m 'add user: {username}'")
    print(f"  3. git push")
    print()
    if not token:
        print("Note: Without a PAT, messages go through GitHub Actions")
        print("      (slight delay). Add a PAT later for instant sends.")
    print()

if __name__ == '__main__':
    main()
