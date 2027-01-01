# Eager Kids Lab

Website for the kids educational channel **Eager Kids Lab**.

- Domain: [eagerkidslab.com](https://eagerkidslab.com)
- Hosting: Cloudflare Workers Static Assets

## Local preview

```bash
npm install
npm run dev
```

## Deploy

Cloudflare login is required once:

```bash
npx wrangler login
npm run deploy
```

That publishes the site and attaches `eagerkidslab.com` and `www.eagerkidslab.com`.

## Update social links

The YouTube channel is linked from `public/js/site.js`, and the videos are listed on `public/videos.html`. Add the Instagram and Facebook URLs in `public/js/site.js` when those pages are ready.

## Brand files

- Profile icon: `public/assets/logo-icon.jpg`
- Wordmark: `public/assets/logo-wordmark.jpg`
- Channel banner: `public/assets/banner.jpg`

## Daily videos

`topic-agent/` picks a topic and writes the script. `studio/` renders it. See [studio/VIDEO_GUIDE.md](studio/VIDEO_GUIDE.md) and [topic-agent/AGENT.md](topic-agent/AGENT.md).

A story is rendered only after it passes the meaningfulness check in the topic agent. The studio places the channel characters from `studio/assets/`. A new story changes the cards and the spoken lines.
