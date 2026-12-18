import re

from urllib.parse import urlparse, parse_qs


def extract_video_id(url: str) -> str:

    parsed_url = urlparse(url.strip())

    hostname = parsed_url.hostname

    video_id = None

    if parsed_url.scheme not in ("http", "https"):
        raise ValueError("Invalid URL scheme")

    if hostname == "youtu.be":

        video_id = parsed_url.path.strip("/")

    elif hostname in (
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com"
    ):

        if parsed_url.path == "/watch":

            query_params = parse_qs(parsed_url.query)

            video_id = query_params.get("v", [None])[0]

        elif parsed_url.path.startswith(
            ("/shorts/", "/embed/", "/live/")
        ):

            video_id = parsed_url.path.split("/")[2]

    if not video_id or not re.fullmatch(
        r"[A-Za-z0-9_-]{11}", video_id
    ):

        raise ValueError("Invalid YouTube URL")

    return video_id