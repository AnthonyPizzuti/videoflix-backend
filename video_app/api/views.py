from django.core.cache import cache
from django.http import FileResponse
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from video_app.models import Video
from video_app.utils import VIDEO_LIST_KEY, get_hls_file
from .serializers import VideoSerializer


class VideoListView(ListAPIView):
    """Returns all videos for authenticated users, cached in Redis."""

    queryset = Video.objects.all()
    serializer_class = VideoSerializer

    def list(self, request, *args, **kwargs):
        """Returns the video list from the cache or the database."""
        data = cache.get(VIDEO_LIST_KEY)
        if data is None:
            data = super().list(request, *args, **kwargs).data
            cache.set(VIDEO_LIST_KEY, data, 60 * 15)
        return Response(data)


class VideoManifestView(APIView):
    """Returns the HLS playlist of a video in one resolution."""

    def get(self, request, movie_id, resolution):
        path = get_hls_file(movie_id, resolution, "index.m3u8")
        return FileResponse(
            open(path, "rb"), content_type="application/vnd.apple.mpegurl"
        )


class VideoSegmentView(APIView):
    """Returns one HLS segment of a video in one resolution."""

    def get(self, request, movie_id, resolution, segment):
        path = get_hls_file(movie_id, resolution, segment)
        return FileResponse(open(path, "rb"), content_type="video/MP2T")
