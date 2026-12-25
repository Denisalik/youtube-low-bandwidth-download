import yt_dlp
from yt_dlp.networking.impersonate import ImpersonateTarget

from .model import ChannelList, ChannelVideo
from .url_re import parse_channel_url


def list_channel_videos(url: str) -> ChannelList:
    if not url.endswith("/videos"):
        url = url + "/videos"
    ydl_opts: yt_dlp._Params = {
        "impersonate": ImpersonateTarget(
            client="chrome",
            version="154",
            os="linux",
            os_version="ubuntu-24.04",
        ),
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,  # type: ignore[typeddict-item]
        "extract_flat": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        videos = info.get("entries", [])
        channel_videos = [get_channel_video(video["title"], video["id"]) for video in videos]
        parsed_channel = parse_channel_url(url)
        channel_name = (parsed_channel.name if parsed_channel is not None else "unknown") or "unknown"
        return ChannelList(
            size=len(channel_videos), videos=channel_videos, channel_name=channel_name
        )


def get_channel_video(video_title: str, video_id: str):
    url = f"https://www.youtube.com/watch?v={video_id}"
    return ChannelVideo(title=video_title, url=url)
