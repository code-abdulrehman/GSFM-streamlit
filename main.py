import os
import json
import base64
import tempfile
import random
from datetime import timedelta
from dotenv import load_dotenv
from google.cloud import storage

# 1. Load .env
load_dotenv(dotenv_path=".env")

# 2. Get env vars
service_account_b64 = os.getenv("GOOGLE_APPLICATION_CREDENTIALS_JSON_BASE64")
photo_bucket = os.getenv("PHOTO_STORAGE_BUCKET")
public_bucket = os.getenv("PUBLIC_BUCKET")

print("Photo bucket:", photo_bucket)
print("Public bucket:", public_bucket)

# 3. Decode base64 JSON and write to temp file
service_account_info = json.loads(base64.b64decode(service_account_b64))
with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as tmp:
    tmp.write(json.dumps(service_account_info).encode("utf-8"))
    service_account_path = tmp.name

# 4. Auth with service account file
client = storage.Client.from_service_account_json(service_account_path)
bucket = client.bucket(photo_bucket)

# 5. Get all blobs sorted by time (latest first)
blobs = sorted(bucket.list_blobs(), key=lambda b: b.updated, reverse=True)


def list_all_files():
    print(f"\n📂 All files in bucket {photo_bucket}:")
    for blob in blobs:
        print(" -", blob.name)


def count_files():
    print(f"\n📦 Total files in bucket {photo_bucket}: {len(blobs)}")


def get_n_files():
    """Ask user for N and order (first/last/random)"""
    try:
        n = int(input("👉 Enter how many files you want: ").strip())
    except ValueError:
        print("⚠️ Invalid number.")
        return

    order = input("👉 Do you want [first / last / random]? ").strip().lower()

    if order == "first":
        selected = blobs[:n]
    elif order == "last":
        selected = blobs[-n:]
    elif order == "random":
        selected = random.sample(blobs, min(n, len(blobs)))
    else:
        print("⚠️ Invalid choice.")
        return

    print(f"\n📂 Selected {len(selected)} file(s):")
    for blob in selected:
        print(" -", blob.name)


def show_bucket_info():
    """Show basic info about bucket and contents"""
    print("\nℹ️ Bucket Info:")
    print(f" - Bucket name: {bucket.name}")
    print(f" - Project: {client.project}")
    print(f" - Total files: {len(blobs)}")
    if blobs:
        print(f" - Latest file: {blobs[0].name}")
        print(f" - Oldest file: {blobs[-1].name}")


def get_signed_urls():
    """Get signed URLs for N files"""
    try:
        n = int(input("👉 Enter how many files you want signed URLs for: ").strip())
    except ValueError:
        print("⚠️ Invalid number.")
        return

    order = input("👉 Do you want [first / last / random]? ").strip().lower()

    if order == "first":
        selected = blobs[:n]
    elif order == "last":
        selected = blobs[-n:]
    elif order == "random":
        selected = random.sample(blobs, min(n, len(blobs)))
    else:
        print("⚠️ Invalid choice.")
        return

    print(f"\n🔑 Signed URLs for {len(selected)} file(s) in bucket {photo_bucket}:")
    for blob in selected:
        signed_url = blob.generate_signed_url(
            expiration=timedelta(hours=1),  # valid for 1 hour
            method="GET"
        )
        print(f" - {blob.name} → {signed_url}")


def last_three_signed_urls():
    """Signed URLs for last 3 files"""
    print(f"\n🔑 Signed URLs for last 3 files in bucket {photo_bucket}:")
    for blob in blobs[:3]:
        signed_url = blob.generate_signed_url(
            expiration=timedelta(hours=1),  # valid for 1 hour
            method="GET"
        )
        print(f" - {blob.name} → {signed_url}")


def download_file():
    """Download a specific file from the bucket"""
    print(f"\n📥 Download file from bucket {photo_bucket}:")
    filename = input("👉 Enter the filename to download: ").strip()
    
    # Find the blob
    blob = bucket.blob(filename)
    if not blob.exists():
        print(f"⚠️ File '{filename}' not found in bucket.")
        return
    
    # Ask for download location
    download_path = input("👉 Enter download path (or press Enter for current directory): ").strip()
    if not download_path:
        download_path = filename
    elif not download_path.endswith('/'):
        download_path = f"{download_path}/{filename}"
    else:
        download_path = f"{download_path}{filename}"
    
    try:
        blob.download_to_filename(download_path)
        print(f"✅ File downloaded successfully to: {download_path}")
    except Exception as e:
        print(f"❌ Error downloading file: {e}")


def upload_file():
    """Upload a file to the bucket"""
    print(f"\n📤 Upload file to bucket {photo_bucket}:")
    file_path = input("👉 Enter the local file path to upload: ").strip()
    
    if not os.path.exists(file_path):
        print(f"⚠️ File '{file_path}' not found locally.")
        return
    
    # Ask for bucket filename
    bucket_filename = input("👉 Enter filename in bucket (or press Enter to use original name): ").strip()
    if not bucket_filename:
        bucket_filename = os.path.basename(file_path)
    
    try:
        blob = bucket.blob(bucket_filename)
        blob.upload_from_filename(file_path)
        print(f"✅ File uploaded successfully as: {bucket_filename}")
    except Exception as e:
        print(f"❌ Error uploading file: {e}")


def search_files():
    """Search for files by name pattern"""
    print(f"\n🔍 Search files in bucket {photo_bucket}:")
    pattern = input("👉 Enter search pattern (filename contains): ").strip().lower()
    
    if not pattern:
        print("⚠️ Please enter a search pattern.")
        return
    
    matching_files = [blob for blob in blobs if pattern in blob.name.lower()]
    
    if matching_files:
        print(f"\n📂 Found {len(matching_files)} matching file(s):")
        for blob in matching_files:
            print(" -", blob.name)
    else:
        print(f"❌ No files found matching pattern: {pattern}")


def file_details():
    """Show detailed information about a specific file"""
    print(f"\n📋 File details from bucket {photo_bucket}:")
    filename = input("👉 Enter the filename: ").strip()
    
    # Find the blob
    blob = bucket.blob(filename)
    if not blob.exists():
        print(f"⚠️ File '{filename}' not found in bucket.")
        return
    
    try:
        blob.reload()  # Refresh blob metadata
        print(f"\n📄 Details for: {filename}")
        print(f" - Size: {blob.size} bytes")
        print(f" - Content Type: {blob.content_type}")
        print(f" - Created: {blob.time_created}")
        print(f" - Updated: {blob.updated}")
        print(f" - MD5 Hash: {blob.md5_hash}")
        print(f" - CRC32C: {blob.crc32c}")
    except Exception as e:
        print(f"❌ Error getting file details: {e}")


def menu():
    while True:
        print("\n" + "="*50)
        print("🗂️  Google Cloud Storage File Manager")
        print("="*50)
        print("Choose an option:")
        print("1.  List all file names")
        print("2.  Show total file count")
        print("3.  Get N file names (first/last/random)")
        print("4.  Show bucket info")
        print("5.  Get signed URLs of last 3 files")
        print("6.  Get signed URLs for N files (first/last/random)")
        print("7.  Download a file")
        print("8.  Upload a file")
        print("9.  Search files by name pattern")
        print("10. Show file details")
        print("11. Exit")

        choice = input("\n👉 Enter choice (1-11): ").strip()

        if choice == "1":
            list_all_files()
        elif choice == "2":
            count_files()
        elif choice == "3":
            get_n_files()
        elif choice == "4":
            show_bucket_info()
        elif choice == "5":
            last_three_signed_urls()
        elif choice == "6":
            get_signed_urls()
        elif choice == "7":
            download_file()
        elif choice == "8":
            upload_file()
        elif choice == "9":
            search_files()
        elif choice == "10":
            file_details()
        elif choice == "11":
            print("👋 Exiting...")
            break
        else:
            print("⚠️ Invalid choice, try again.")


if __name__ == "__main__":
    menu()
