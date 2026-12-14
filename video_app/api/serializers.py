from rest_framework import serializers

from video_app.models import Video

from django.utils.text import Truncator

DESCRIPTION_PREVIEW_LENGTH = 150


class VideoSerializer(serializers.ModelSerializer):
    """Serializes video metadata with an absolute thumbnail URL."""

    thumbnail_url = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()

    class Meta:
        model = Video
        fields = [
            "id",
            "created_at",
            "title",
            "description",
            "thumbnail_url",
            "category",
        ]

    def get_thumbnail_url(self, obj):
        """Returns the absolute thumbnail URL or None."""
        if not obj.thumbnail:
            return None
        return self.context["request"].build_absolute_uri(obj.thumbnail.url)

    def get_description(self, obj):
        """Returns the description shortened for the video list."""
        return Truncator(obj.description).chars(DESCRIPTION_PREVIEW_LENGTH)
