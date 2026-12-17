import os, json, logging
from pathlib import Path
import aiohttp, discord
from discord.ext import tasks

TOKEN=os.environ["DISCORD_TOKEN"]
CHANNEL=int(os.getenv("DISCORD_CHANNEL_ID","1471721270704869406"))
PLAYER=os.getenv("BEATLEADER_PLAYER_ID","333440")
INTERVAL=max(30,int(os.getenv("POLL_SECONDS","90")))
STATE=Path(os.getenv("STATE_FILE","state.json"))
URL=f"https://api.beatleader.com/player/{PLAYER}/scores"
VIEWER="https://replay.beatleader.xyz/?scoreId={}"

logging.basicConfig(level=logging.INFO)
log=logging.getLogger("beatleader-bot")
def load_seen():
    try: return set(json.loads(STATE.read_text()).get("seen",[]))
    except (FileNotFoundError,ValueError): return set()
def save_seen(seen):
    STATE.parent.mkdir(parents=True,exist_ok=True)
    STATE.write_text(json.dumps({"seen":sorted(seen)}))

class Bot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.none())
        self.seen=load_seen()
        self.http=None
    async def setup_hook(self):
        self.http=aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=20))
        self.poll.change_interval(seconds=INTERVAL)
        self.poll.start()
    async def close(self):
        if self.http: await self.http.close()
        await super().close()
    @tasks.loop(seconds=90)
    async def poll(self):
        try:
            async with self.http.get(URL,params={"page":1,"count":100,"sortBy":"date","order":"desc"}) as r:
                r.raise_for_status(); payload=await r.json()
            scores=payload.get("data",[]) if isinstance(payload,dict) else []
            if not self.seen:
                self.seen.update(str(x["id"]) for x in scores if x.get("id") is not None)
                save_seen(self.seen); log.info("Saved initial score baseline."); return
            channel=self.get_channel(CHANNEL) or await self.fetch_channel(CHANNEL)
            for score in reversed(scores):
                sid=score.get("id")
                if sid is None or str(sid) in self.seen: continue
                replay=score.get("replay")
                if not replay: continue
                await channel.send(VIEWER.format(sid),allowed_mentions=discord.AllowedMentions.none())
                self.seen.add(str(sid)); save_seen(self.seen)
        except Exception: log.exception("BeatLeader polling failed")
    @poll.before_loop
    async def before_poll(self): await self.wait_until_ready()
    async def on_ready(self): log.info("Monitoring BeatLeader player %s",PLAYER)

if __name__=="__main__":
    if not TOKEN: raise SystemExit("Set DISCORD_TOKEN")
    if not CHANNEL: raise SystemExit("Set DISCORD_CHANNEL_ID")
    Bot().run(TOKEN)
