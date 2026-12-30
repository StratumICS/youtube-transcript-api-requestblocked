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
