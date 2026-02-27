# > git-chat

A chatroom that lives entirely in a GitHub repo. Messages are stored as commits, users register by adding a file, and the whole thing is hosted on GitHub Pages.

```
┌─────────────────────────────────────┐
│  > git chat                         │
│  a chatroom in a github repo        │
│                                     │
│  10:30  alice  hey everyone!        │
│  10:31  bob    this is wild         │
│  10:31  alice  right? it's all git  │
│                                     │
│  [type a message...        ] [send] │
└─────────────────────────────────────┘
```

## How it works

- **Chat UI** → A single `index.html` hosted on GitHub Pages
- **Messages** → Stored in `messages.json`, updated via commits
- **Users** → Each user has a `users/<name>.json` file with a salted password hash
- **Sending** → Either direct commits (with a PAT) or via GitHub Actions workflow dispatch

## Quick Setup (5 minutes)

### 1. Create the repo

Fork or clone this repo to your GitHub account.

### 2. Configure the chat

Open `index.html` and update the CONFIG at the top:

```javascript
const CONFIG = {
  owner: 'your-github-username',
  repo: 'your-repo-name',
  branch: 'main',
  pollInterval: 4000,
};
```

### 3. Enable GitHub Pages

Go to **Settings → Pages → Source** and select `Deploy from a branch` → `main` → `/ (root)`.

Your chat will be live at `https://your-username.github.io/your-repo-name/`

### 4. Register users

Run the registration script locally:

```bash
python3 register_user.py
```

This creates a `users/<username>.json` file with a salted password hash. Commit and push it:

```bash
git add users/
git commit -m "add user: alice"
git push
```

### 5. Start chatting!

Visit your GitHub Pages URL, log in with your username and password, and start chatting.

## Two ways to send messages

### Option A: With a GitHub PAT (instant)

If you include a Personal Access Token during registration, messages are committed directly to the repo via the GitHub API. This is near-instant.

To create a PAT: **GitHub → Settings → Developer settings → Personal access tokens → Fine-grained tokens** → Create a token with `Contents: Read and write` permission scoped to this repo only.

### Option B: Without a PAT (via GitHub Actions)

Messages are sent via `repository_dispatch`, which triggers a GitHub Actions workflow that appends the message to `messages.json`. This is slower (~15-30 seconds) but doesn't require users to have a PAT.

**Note:** For the dispatch method to work, the repo needs a PAT with Actions access stored as a secret, OR the repo must be public (public repos allow unauthenticated dispatch reads but authenticated writes).

## Repo structure

```
├── index.html                    # The chat UI (GitHub Pages)
├── messages.json                 # All chat messages
├── register_user.py              # User registration script
├── users/
│   ├── alice.json                # User: alice (hashed password)
│   └── bob.json                  # User: bob
├── .github/
│   └── workflows/
│       └── chat.yml              # Actions workflow for message handling
└── README.md
```

## User file format

```json
{
  "username": "alice",
  "password_hash": "sha256hex...",
  "salt": "random-hex-salt",
  "token": "ghp_optional_pat"
}
```

The password is hashed client-side as `SHA-256(password + salt)` and compared against `password_hash`. The token field is optional.

## Security notes

- Passwords are salted + hashed (SHA-256). The actual password is never stored.
- User files are public in the repo, but only the hash is exposed — not reversible.
- PATs in user files **are visible** if the repo is public. For public repos, consider using the Actions dispatch method instead (no PAT in user files).
- For a private repo, PATs in user files are only visible to collaborators.
- This is a fun project, not a bank vault. Treat it accordingly!

## Customization

- **Poll interval**: Change `pollInterval` in CONFIG (lower = more API calls)
- **Message limit**: Change `maxMessages` in CONFIG
- **Colors**: Edit the `.uc0` through `.uc9` CSS classes
- **Theme**: All colors are CSS variables at the top of the `<style>` block

## Limitations

- GitHub API rate limit: 60 requests/hour (unauthenticated) or 5,000/hour (with PAT)
- Messages via Actions have a ~15-30s delay
- Not real-time — it polls every few seconds
- Concurrent sends can cause conflicts (the Actions workflow handles this with retries)

## License

MIT — do whatever you want with it.
