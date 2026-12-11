from django.apps import AppConfig


class VideoAppConfig(AppConfig):
    """App configuration for videos."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "video_app"

    def ready(self):
        """Registers the signal handlers."""
        import video_app.signals  # noqa: F401
