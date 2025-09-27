import os
import json
import random
from datetime import timedelta
from google.cloud import storage
from google.api_core import exceptions

# 1. Load Google Cloud credentials from JSON file
def load_google_cloud_config():
    """Load Google Cloud configuration from google-cloud.json"""
    try:
        with open('google-cloud.json', 'r') as f:
            config = json.load(f)
        return config
    except FileNotFoundError:
        print("❌ google-cloud.json file not found!")
        return None
    except json.JSONDecodeError:
        print("❌ Invalid JSON in google-cloud.json file!")
        return None

# 2. Load configuration
config = load_google_cloud_config()
if not config:
    exit(1)

# 3. Extract project and bucket information from JSON
project_id = config.get('project_id')
bucket_name = config.get('bucket_name')

# 4. Validate configuration
if not project_id or project_id == "your-project-id":
    print("❌ Please update project_id in google-cloud.json with your actual project ID!")
    exit(1)

if not bucket_name or bucket_name == "your-bucket-name":
    print("❌ Please update bucket_name in google-cloud.json with your actual bucket name!")
    exit(1)

print(f"📋 Project: {project_id}")
print(f"🪣 Bucket: {bucket_name}")

# 5. Auth with service account using JSON data directly
client = storage.Client.from_service_account_info(config)
bucket = client.bucket(bucket_name)

# 6. Check if bucket exists and get blobs
print("🔍 Checking bucket access...")
try:
    # Test bucket access
    bucket.reload()
    print(f"✅ Bucket '{bucket_name}' exists and is accessible")
    
    # Get all blobs sorted by time (latest first)
    blobs = sorted(bucket.list_blobs(), key=lambda b: b.updated, reverse=True)
    print(f"📦 Found {len(blobs)} files in bucket")
    
except exceptions.NotFound:
    print(f"❌ Bucket '{bucket_name}' does not exist!")
    print("💡 You need to create the bucket first.")
    print("   Options:")
    print("   1. Create bucket in Google Cloud Console")
    print("   2. Run: python3 create_bucket.py")
    print("   3. Use an existing bucket name")
    exit(1)
except exceptions.Forbidden:
    print(f"❌ No access to bucket '{bucket_name}' (permission denied)")
    print("💡 Your service account needs 'Storage Object Viewer' or 'Storage Admin' role")
    exit(1)
except Exception as e:
    print(f"❌ Error accessing bucket: {e}")
    exit(1)

def list_all_files():
    print(f"\n📂 All files in bucket {bucket_name}:")
    if blobs:
        for blob in blobs:
            print(" -", blob.name)
    else:
        print("   No files found in bucket")

def count_files():
    print(f"\n📦 Total files in bucket {bucket_name}: {len(blobs)}")

def get_n_files():
    """Ask user for N and order (first/last/random)"""
    if not blobs:
        print("❌ No files in bucket to select from")
        return
        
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
    if not blobs:
        print("❌ No files in bucket to generate URLs for")
        return
        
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

    print(f"\n🔑 Signed URLs for {len(selected)} file(s) in bucket {bucket_name}:")
    for blob in selected:
        signed_url = blob.generate_signed_url(
            expiration=timedelta(hours=1),  # valid for 1 hour
            method="GET"
        )
        print(f" - {blob.name} → {signed_url}")

def last_three_signed_urls():
    """Signed URLs for last 3 files"""
    if not blobs:
        print("❌ No files in bucket to generate URLs for")
        return
        
    print(f"\n🔑 Signed URLs for last 3 files in bucket {bucket_name}:")
    for blob in blobs[:3]:
        signed_url = blob.generate_signed_url(
            expiration=timedelta(hours=1),  # valid for 1 hour
            method="GET"
        )
        print(f" - {blob.name} → {signed_url}")

def download_file():
    """Download a specific file from the bucket"""
    print(f"\n📥 Download file from bucket {bucket_name}:")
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
    print(f"\n📤 Upload file to bucket {bucket_name}:")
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
        print("🔄 Refreshing file list...")
        # Refresh the blobs list
        global blobs
        blobs = sorted(bucket.list_blobs(), key=lambda b: b.updated, reverse=True)
    except Exception as e:
        print(f"❌ Error uploading file: {e}")

def search_files():
    """Search for files by name pattern"""
    print(f"\n🔍 Search files in bucket {bucket_name}:")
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
    print(f"\n📋 File details from bucket {bucket_name}:")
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
