# Deploying KSP Sahayak on Zoho Catalyst

The app is a pure static web client — it deploys onto **Catalyst Web Client
Hosting** with no code changes.

## One-time setup

1. Claim your Datathon Catalyst credits (guide linked in the Hack2skill
   "Submit Your Prototype" email).
2. Install the CLI and log in:

```bash
npm install -g zcatalyst-cli
catalyst login
```

## Deploy

```bash
# from this repo's root
catalyst init          # choose: Web Client Hosting · project name: ksp-sahayak
                       # when asked for the web client source, point it at ./app
catalyst deploy        # uploads app/ and prints your <project>.catalystserverless.com URL
```

`catalyst init` writes `catalyst.json` / `client-package.json` for your
project ID — commit them after the first deploy so future deploys are just
`catalyst deploy`.

## Post-deploy checklist

- Open the printed URL and confirm the chat loads (crimes.json ≈ 2.3 MB,
  first load takes a few seconds on slow links; Catalyst serves it gzipped).
- Paste the URL into the pitch deck's "Deployed Link" slide and the
  Hack2skill submission form.
