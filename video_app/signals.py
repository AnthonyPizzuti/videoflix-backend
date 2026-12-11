import django_rq
from django.core.cache import cache
from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Video
from .utils import VIDEO_LIST_KEY, delete_video_files, process_video


@receiver(post_save, sender=Video)
def video_post_save(sender, instance, created, **kwargs):
    """Clears the list cache and queues the conversion of new videos."""
    cache.delete(VIDEO_LIST_KEY)
    if created:
        transaction.on_commit(
            lambda: django_rq.enqueue(process_video, instance.id, job_timeout=3600)
        )


@receiver(post_delete, sender=Video)
def video_post_delete(sender, instance, **kwargs):
    """Deletes all files of a removed video and clears the list cache."""
    delete_video_files(instance)
    cache.delete(VIDEO_LIST_KEY)
