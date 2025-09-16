
import os
import requests
from urllib.parse import urlparse
import hashlib

# Directory to save images
SAVE_DIR = "Fetched_Images"

# Ensure directory exists
os.makedirs(SAVE_DIR, exist_ok=True)

# Allowed image content-types
ALLOWED_TYPES = {
    "image/jpeg",
    "image/png",
    "image/jpg",
    "image/gif",
    "image/webp"
}


def get_filename_from_url(url):
    """Extract filename from URL or generate one if missing."""
    parsed = urlparse(url)
    filename = os.path.basename(parsed.path)

    if not filename:  # If no filename in URL
        hash_part = hashlib.md5(url.encode()).hexdigest()[:8]
        filename = "image_" + hash_part + ".jpg"

    return filename


def is_duplicate(content):
    """Check if image is already downloaded (by hash)."""
    new_hash = hashlib.md5(content).hexdigest()

    for existing_file in os.listdir(SAVE_DIR):
        file_path = os.path.join(SAVE_DIR, existing_file)
        with open(file_path, "rb") as f:
            existing_hash = hashlib.md5(f.read()).hexdigest()
            if new_hash == existing_hash:
                return True

    return False


def fetch_image(url):
    """Fetch and save image from a given URL."""
    try:
        response = requests.get(url, timeout=10, stream=True)
        response.raise_for_status()

        # Check HTTP headers
        content_type = response.headers.get("Content-Type", "").lower()
        if content_type not in ALLOWED_TYPES:
            print(
                "⚠️ Skipped: {} "
                "(Disallowed content-type: {})".format(
                    url, content_type
                )
            )
            return

        # Get content safely
        content = response.content

        # Prevent duplicates
        if is_duplicate(content):
            print("🔁 Duplicate skipped: {}".format(url))
            return

        # Create filename
        filename = get_filename_from_url(url)
        save_path = os.path.join(SAVE_DIR, filename)

        # Save image in binary mode
        with open(save_path, "wb") as f:
            f.write(content)

        print("✅ Image saved: {}".format(save_path))

    except requests.exceptions.RequestException as e:
        print("❌ Error fetching {}: {}".format(url, e))


def main():
    """Main entry point: prompt user and fetch images."""
    print(" Image Fetcher - 'Lets get those images'")

    urls = input(
        "Enter one or more image URLs (comma-separated): "
    ).split(",")

    for url in [u.strip() for u in urls if u.strip()]:
        fetch_image(url)


if __name__ == "__main__":
    main()
