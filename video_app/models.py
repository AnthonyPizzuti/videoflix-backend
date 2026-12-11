from django.db import models


class Video(models.Model):
    """A movie with metadata, original upload and thumbnail."""

    created_at = models.DateTimeField(auto_now_add=True)
    title = models.CharField(max_length=100)
    description = models.TextField()
    category = models.CharField(max_length=50)
    video_file = models.FileField(upload_to="videos/")
    thumbnail = models.ImageField(upload_to="thumbnail/", blank=True, null=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        """Returns the video title."""
        return self.title
