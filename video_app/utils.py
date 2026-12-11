import os
import shutil
import subprocess

from django.conf import settings
from django.core.cache import cache
from django.http import Http404

from .models import Video

RESOLUTIONS = {"480p": 480, "720p": 720, "1080p": 1080}
VIDEO_LIST_KEY = "video_list"
HLS_OPTIONS = (
    "-c:v libx264 -pix_fmt yuv420p -c:a aac -hls_time 10 -hls_playlist_type vod".split()
)
THUMBNAIL_OPTIONS = "-ss 00:00:01 -vframes 1 -update 1".split()


def get_hls_dir(video_id, resolution=""):
    """Returns the HLS folder of a video or of one resolution."""
    return os.path.join(settings.MEDIA_ROOT, "hls", str(video_id), resolution)


def get_hls_file(movie_id, resolution, filename):
    """Returns the path of an existing HLS file or raises 404."""
    if resolution not in RESOLUTIONS or not Video.objects.filter(id=movie_id).exists():
        raise Http404
    path = os.path.join(get_hls_dir(movie_id, resolution), os.path.basename(filename))
    if not os.path.isfile(path):
        raise Http404
    return path


def build_hls_command(source, output_dir, height):
    """Builds the ffmpeg command for one HLS resolution."""
    base = ["ffmpeg", "-y", "-i", source, "-vf", f"scale=-2:{height}"]
    segments = os.path.join(output_dir, "%03d.ts")
    playlist = os.path.join(output_dir, "index.m3u8")
    return base + HLS_OPTIONS + ["-hls_segment_filename", segments, playlist]


def convert_to_hls(source, video_id, resolution, height):
    """Converts the source video into HLS segments of one resolution."""
    output_dir = get_hls_dir(video_id, resolution)
    os.makedirs(output_dir, exist_ok=True)
    subprocess.run(build_hls_command(source, output_dir, height), check=True)


def build_thumbnail_command(source, target):
    """Builds the ffmpeg command that extracts one frame."""
    return ["ffmpeg", "-y", "-i", source, *THUMBNAIL_OPTIONS, target]


def create_thumbnail(video):
    """Extracts a frame as thumbnail if none was uploaded."""
    if video.thumbnail:
        return
    relative_path = f"thumbnail/{video.id}.jpg"
    full_path = os.path.join(settings.MEDIA_ROOT, relative_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    command = build_thumbnail_command(video.video_file.path, full_path)
    subprocess.run(command, check=True)
    Video.objects.filter(id=video.id).update(thumbnail=relative_path)
    cache.delete(VIDEO_LIST_KEY)


def process_video(video_id):
    """Converts a video into all HLS resolutions and creates a thumbnail."""
    video = Video.objects.get(id=video_id)
    for resolution, height in RESOLUTIONS.items():
        convert_to_hls(video.video_file.path, video.id, resolution, height)
    create_thumbnail(video)


def delete_video_files(video):
    """Removes the original, thumbnail and HLS files of a video."""
    if video.video_file:
        video.video_file.delete(save=False)
    if video.thumbnail:
        video.thumbnail.delete(save=False)
    shutil.rmtree(get_hls_dir(video.id), ignore_errors=True)
