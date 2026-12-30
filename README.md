# youtube-transcript-api RequestBlocked: 40 of 40 at home, 0 of 40 on a server

![How many of the same 40 transcripts came back: home 40, two servers 0, datacenter proxies 1, residential proxies 31 with one try and 39 to 40 with up to three](picture.png)

A script that reads YouTube transcripts works at home. You put it on a server, and every video fails with `RequestBlocked` or `IpBlocked`.

Your code is fine. YouTube refuses the address the request comes from, and the [README of youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api#working-around-ip-bans-requestblocked-or-ipblocked-exception) says that most addresses of cloud providers are blocked. We wanted to know how well each way around it works, so we asked for the same 40 videos, with the same script, from five places.

*We are Stratum ICS, and we sell a tool for this. It comes near the end, and you do not need it for anything before that.*

## What came back

| Where YouTube saw the request come from | Transcripts |
| --- | --- |
| A home connection | 40 of 40 |
| A server at Hetzner | 0 of 40, in both runs |
| A Vercel sandbox | 0 of 40, in both runs |
| Datacenter proxies | 1 of 40 |
| Residential proxies, one try per video | 31 of 40 |
| Residential proxies, up to three tries | 39, 40 and 39 of 40, in three runs |

The videos are eight each from TED, Veritasium, Marques Brownlee, Kurzgesagt and freeCodeCamp. All 40 have English captions, so every miss is a block, not a missing transcript. The test ran on 30 December 2026 with version 1.2.6 of the library. `results.csv` has each video's answer from one run of each kind.

**A server got nothing.** That was true at two different companies.

**Datacenter proxies hardly helped.** They are the cheap kind, but they are servers too, and YouTube seems to treat them the same way.

**Home did not last.** A few minutes after those 40 transcripts, YouTube blocked the home connection as well. A video page still opened, but the script got `IpBlocked`.

## What to do

**For a few videos now and then,** run the script at home, slowly, and save every transcript, so that you never ask for the same one twice.

**On a server,** use rotating residential proxies, which send each request from an ordinary home connection, and try again when you are blocked. If your proxies come from Webshare, the library does the repeating for you: its `WebshareProxyConfig` tries up to ten times. For other proxies, `check.py` shows how, and it tells you how your own server does. Put in your videos, and run it once without a proxy and once with one:

```python
# pip install youtube-transcript-api
from collections import Counter

import requests
from youtube_transcript_api import CouldNotRetrieveTranscript, RequestBlocked, YouTubeTranscriptApi
from youtube_transcript_api.proxies import GenericProxyConfig

VIDEOS = ["UF8uR6Z6KLc", "arj7oStGLkU"]  # your video IDs
PROXY = None  # or "http://user:password@host:port"
TRIES = 3 if PROXY else 1  # without a proxy, another try comes from the same address


def check(video):
    config = GenericProxyConfig(http_url=PROXY, https_url=PROXY) if PROXY else None
    for _ in range(TRIES):
        try:
            # A new object opens a new connection. With rotating proxies, that is a new address.
            YouTubeTranscriptApi(proxy_config=config).fetch(video, languages=["en"])
            return "ok"
        except RequestBlocked:  # IpBlocked is a kind of RequestBlocked
            result = "blocked"
        except requests.RequestException:
            result = "connection failed"
        except CouldNotRetrieveTranscript as error:
            return type(error).__name__  # no captions, for example: another try changes nothing
    return result


print(Counter(check(video) for video in VIDEOS))
```

**Before you buy proxies, count the traffic.** They are sold by the gigabyte, and the library loads the whole video page for every transcript. In our test that came to 0.48 MB per transcript, repeated tries included, so 1,000 transcripts are about half a gigabyte. [Webshare](https://www.webshare.io/pricing), which the library's README recommends and we did not test, sells 1 GB a month for $3.50. Its lowest price, $1.40 per GB, needs 3,000 GB.

**If you do not want to run proxies,** use a hosted tool. Ours is [YouTube Transcript API & Scraper](https://apify.com/stratumics/youtube-transcript-scraper) on Apify. It uses residential proxies too, but only for the one request that gets blocked, and it keeps trying longer than the script above. It returned all 40 videos, in 10 seconds. It costs $1.00 per 1,000 transcripts on Apify's free plan, which comes with $5 of credit every month, and $0.80 on the Starter plan, plus $0.0005 per run.

```python
import requests

rows = requests.post(
    "https://api.apify.com/v2/acts/stratumics~youtube-transcript-scraper/run-sync-get-dataset-items",
    headers={"Authorization": "Bearer YOUR_APIFY_TOKEN"},
    json={"videoUrls": ["https://www.youtube.com/watch?v=UF8uR6Z6KLc"], "languages": ["en"]},
    timeout=300,
).json()
print(rows[0]["transcriptText"][:200])
```

There are others like it in the Apify Store, so compare them on your own videos. YouTube restricts automated access in its terms, so decide first whether this is right for you or your company.

## What this test does not tell you

It was one afternoon, five large channels and the proxies of one company, Apify. Run `check.py` on your own server before you pay anyone, us included. If your numbers look different, please open an issue. We would like to see them.

*Tested and written with Claude, Anthropic's AI. We sell our tool through Apify's store. We are not connected to YouTube, Webshare or the makers of the library.*
