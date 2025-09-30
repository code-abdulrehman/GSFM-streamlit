#!/usr/bin/env python3
"""
Script to generate JSON for non-Quran categories (adhan, nasheeds, lectures, etc.)
Ignores quran/ folders.
Auto-cleans file names to proper titles.
"""

import json
import os
import re
from google.cloud import storage
from google.oauth2 import service_account


# Allowed top-level categories (skip quran/)
CATEGORIES = [
    "adhan",
    "adhkars",
    "bedtime_stories",
    "duas_collection",
    "hadith_explanation",
    "islamic_lectures",
    "kids_stories",
    "learning_islam",
    "nasheeds_collection",
    "others",
    "prophets_stories",
    "remembrance",
    "seerah_of_prophet",
]


def authenticate_gcs():
    """Authenticate with Google Cloud Storage using service account"""
    try:
        credentials = service_account.Credentials.from_service_account_file(
            "google-cloud.json",
            scopes=["https://www.googleapis.com/auth/cloud-platform"],
        )
        client = storage.Client(credentials=credentials, project="islamnow")
        return client
    except Exception as e:
        print(f"❌ Authentication failed: {e}")
        return None


def clean_name(filepath):
    """Clean file name into a readable title"""
    base = os.path.basename(filepath)  # get filename
    name, _ = os.path.splitext(base)

    # remove category and duplicate folder names
    parts = name.split("_")
    cleaned_parts = []

    for p in parts:
        if p.lower() in CATEGORIES:
            continue
        if p.strip() == "":
            continue
        cleaned_parts.append(p)

    # join and capitalize
    cleaned = " ".join(cleaned_parts)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    cleaned = cleaned.replace("-", " ")

    # Title case
    return cleaned.title()


def build_category_json(client, bucket_name="islamnow"):
    """Build JSON structure for allowed categories"""
    result = {}
    total_entries = 0

    bucket = client.bucket(bucket_name)
    print(f"✓ Connected to bucket: {bucket.name}")

    for category in CATEGORIES:
        print(f"\n→ Scanning {category}/ ...")
        category_items = []
        blobs = bucket.list_blobs(prefix=f"{category}/")

        for idx, blob in enumerate(blobs, start=1):
            file_path = blob.name

            # skip non-mp3
            if not file_path.endswith(".mp3"):
                continue

            # skip placeholder files
            if file_path.endswith(".folder_placeholder"):
                continue

            # build cloud url
            cloud_url = f"https://storage.googleapis.com/{bucket_name}/{file_path}"

            # clean name
            name = clean_name(file_path)

            category_items.append({"name": name, "cloud_url": cloud_url})
            total_entries += 1

            if idx % 200 == 0:
                print(f"   Processed {idx} files in {category}/")

        if category_items:
            result[category] = category_items
            print(f"✓ {category} → {len(category_items)} items")
        else:
            print(f"⚠️ {category} skipped (empty)")

    print(f"\nTotal categories mapped: {len(result)}")
    print(f"Total entries mapped: {total_entries}")
    return result


def save_json(result, output_file="data/assets_audio_mapping.json"):
    """Save JSON to file"""
    print(f"\nSaving JSON to {output_file}...")
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    size = os.path.getsize(output_file)
    print(f"✓ File saved: {size:,} bytes ({size/1024/1024:.2f} MB)")


def print_sample(result, max_categories=2, max_items=3):
    """Print sample JSON data"""
    print("\nSample Data:")

    shown = 0
    for category, items in result.items():
        if shown >= max_categories:
            break
        print(f"\nCategory: {category}")
        for i, item in enumerate(items[:max_items]):
            print(f"  {i+1}. {item['name']} → {item['cloud_url']}")
        remaining = len(items) - max_items
        if remaining > 0:
            print(f"  ... and {remaining} more")
        shown += 1


def main():
    print("=== Non-Quran Audio JSON Generator ===")

    client = authenticate_gcs()
    if not client:
        return

    result = build_category_json(client)

    if not result:
        print("❌ No non-Quran audio files found.")
        return

    save_json(result)
    print_sample(result)

    print("\n=== Generation Complete ===")


if __name__ == "__main__":
    main()
