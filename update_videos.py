"""
Update videos with an embeddable YouTube URL
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'elearning.settings')
django.setup()

from elearning.courses.models import Video

# Using a sample educational video that allows embedding
# This is a sample Khan Academy video about mathematics
EMBEDDABLE_YOUTUBE_URL = "https://www.youtube.com/watch?v=kQZmZRE0cQY"

# Update all videos
videos = Video.objects.all()

print(f"Updating {videos.count()} videos with embeddable YouTube URL...")

for video in videos:
    video.video_url = EMBEDDABLE_YOUTUBE_URL
    video.save()
    embed_url = video.get_embed_url()
    print(f"  ✓ {video.title}")
    print(f"    Original: {video.video_url}")
    print(f"    Embed: {embed_url}")

print(f"\n✅ All videos updated!")
print(f"\n💡 This is a sample educational video. Replace with your actual content.")
