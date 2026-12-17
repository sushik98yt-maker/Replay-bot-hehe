# BeatLeader Pass Bot

Watches BeatLeader player 333440 and posts only replay viewer links to the configured Discord channel. It does not post song names, stats, or replay attachments.

## Deploy
1. Create a Discord application and add a Bot.
2. Invite it to your server with View Channels and Send Messages permissions.
3. In Render, choose New > Background Worker (or Blueprint after this repo contains render.yaml) and connect this repository.
4. Set the private environment variable DISCORD_TOKEN in Render. The channel and player IDs are already configured.
5. Deploy and check logs.

The first run saves existing scores as a baseline; later scores are posted when BeatLeader exposes a replay field. The API response field should be checked against a live score before relying on it.

Never share or commit your bot token.