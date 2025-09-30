#!/usr/bin/env python3
"""
Script to generate complete JSON structure for ALL Qaari (reciters) with surah-by-surah audio
Authenticates with Google Cloud Storage and discovers ALL Qaari names automatically
Format: {qaari_name: {chapter: cloud_url}}
Generates mapping for all 114 surahs for each Qaari
"""

import json
import os
import re
from google.cloud import storage
from google.oauth2 import service_account


def load_quran_data():
    """Load quran_data.json to get surah information"""
    with open("data/quran_data.json", "r", encoding="utf-8") as f:
        return json.load(f)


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


def discover_all_qaari_from_cloud(client, bucket_name="islamnow"):
    """Discover ALL Qaari names from Google Cloud Storage"""
    print("Connecting to Google Cloud Storage...")

    try:
        bucket = client.bucket(bucket_name)
        print(f"✓ Connected to bucket: {bucket_name}")

        prefix = "quran/surah-by-surah/"
        blobs = bucket.list_blobs(prefix=prefix)

        qaari_names = set()
        total_files = 0

        print(f"Scanning folder: {prefix}")

        for blob in blobs:
            total_files += 1
            file_path = blob.name

            # Match files like: quran/surah-by-surah/qaari_name/quran_qaari_name_90.mp3
            match = re.match(
                r"quran/surah-by-surah/([^/]+)/quran_[^/]+_(\d+)\.mp3", file_path
            )
            if match:
                qaari_name = match.group(1)
                surah_num = match.group(2)
                qaari_names.add(qaari_name)
                print(f"Found: {qaari_name} - Surah {surah_num}")
            else:
                print(f"No match: {file_path}")

        print(f"\nScanned {total_files} files")
        print(f"Found {len(qaari_names)} unique Qaari: {sorted(qaari_names)}")

        return sorted(list(qaari_names))

    except Exception as e:
        print(f"❌ Error scanning cloud storage: {e}")
        return []


def generate_qaari_cloud_url(qaari_name, surah_num, bucket_name="islamnow"):
    """Generate Google Cloud Storage URL for Qaari surah file"""
    filename = (
        f"quran/surah-by-surah/{qaari_name}/quran_{qaari_name}_{surah_num}.mp3"
    )
    return f"https://storage.googleapis.com/{bucket_name}/{filename}"


def build_qaari_json_structure(qaari_names, quran_data):
    """Build the complete JSON structure for all Qaari with all surahs"""
    result = {}

    print(f"\nGenerating complete Qaari surah-by-surah mapping for {len(qaari_names)} Qaari...")
    total_mappings = 0

    for qaari_name in qaari_names:
        print(f"Processing Qaari: {qaari_name}...")
        result[qaari_name] = {}

        for surah in quran_data["surahs"]:
            surah_id = int(surah["surah_id"])
            cloud_url = generate_qaari_cloud_url(qaari_name, surah_id)

            result[qaari_name][surah_id] = {
                "chapter": surah_id,
                "cloud_url": cloud_url,
            }
            total_mappings += 1

        print(f"  {qaari_name}: {len(result[qaari_name])} surahs mapped")

    print(f"\nTotal mappings generated: {total_mappings}")
    return result


def validate_qaari_structure(result, quran_data):
    """Validate the generated Qaari structure"""
    print("\nValidating Qaari structure...")

    expected_surahs = len(quran_data["surahs"])

    for qaari_name, surahs in result.items():
        actual_surahs = len(surahs)

        if actual_surahs == expected_surahs:
            print(f"✓ {qaari_name}: {actual_surahs} surahs (correct)")
        else:
            print(f"✗ {qaari_name}: Expected {expected_surahs}, got {actual_surahs}")

    print(f"\nTotal Qaari: {len(result)}")
    print(f"Expected surahs per Qaari: {expected_surahs}")


def save_qaari_json_structure(result, output_file="data/qaari_audio_mapping.json"):
    """Save the complete Qaari JSON structure to file"""
    print(f"\nSaving Qaari structure to {output_file}...")

    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    file_size = os.path.getsize(output_file)
    print(f"✓ File saved: {file_size:,} bytes ({file_size/1024/1024:.2f} MB)")


def print_sample_qaari_structure(result, max_qaari=3, max_surahs=3):
    """Print a sample of the generated Qaari structure"""
    print(f"\nSample Qaari structure (first {max_qaari} Qaari):")

    qaari_shown = 0
    for qaari_name in sorted(result.keys()):
        if qaari_shown >= max_qaari:
            break

        print(f"Qaari: {qaari_name}")
        surahs_shown = 0

        for surah_num in sorted(result[qaari_name].keys()):
            if surahs_shown >= max_surahs:
                break

            surah_data = result[qaari_name][surah_num]
            print(f"  Chapter {surah_num}: {surah_data['cloud_url']}")
            surahs_shown += 1

        if surahs_shown < len(result[qaari_name]):
            remaining = len(result[qaari_name]) - surahs_shown
            print(f"  ... and {remaining} more surahs")

        qaari_shown += 1


def main():
    """Main function to generate the complete Qaari JSON structure"""
    print("=== Complete Qaari Surah-by-Surah Cloud Mapping Generator ===")

    # Load Quran data
    print("Loading Quran data...")
    quran_data = load_quran_data()
    print(f"✓ Loaded data for {len(quran_data['surahs'])} surahs")

    # Authenticate with Google Cloud Storage
    print("Authenticating with Google Cloud Storage...")
    client = authenticate_gcs()
    if not client:
        print("❌ Failed to authenticate with Google Cloud Storage")
        return

    print("✓ Authentication successful")

    # Discover all Qaari names
    print("\nDiscovering ALL Qaari names from cloud storage...")
    qaari_names = discover_all_qaari_from_cloud(client)

    if not qaari_names:
        print("❌ No Qaari names found in cloud storage!")
        return

    print(f"✓ Found {len(qaari_names)} Qaari: {qaari_names}")

    # Generate complete structure
    result = build_qaari_json_structure(qaari_names, quran_data)

    # Validate structure
    validate_qaari_structure(result, quran_data)

    # Save to file
    save_qaari_json_structure(result)

    # Print sample
    print_sample_qaari_structure(result)

    print(f"\n=== Generation Complete ===")
    print(f"Generated mapping for {len(result)} Qaari")
    print(f"Each Qaari has {len(quran_data['surahs'])} surahs mapped")
    print(
        f"Total mappings: {len(result) * len(quran_data['surahs'])}"
    )
    print(
        "Cloud URLs follow pattern: https://storage.googleapis.com/islamnow/quran/surah-by-surah/qaari_name/quran_qaari_name_surah.mp3"
    )


if __name__ == "__main__":
    main()
