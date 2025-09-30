#!/usr/bin/env python3
"""
GCS Link Generator
A simple app to generate signed URLs for Google Cloud Storage files
"""

import os
import re
import sys
from datetime import timedelta
from google.cloud import storage
from google.cloud.exceptions import GoogleCloudError

class GCSLinkGenerator:
    def __init__(self, credentials_file="google-cloud.json", bucket_name="islamnow"):
        """Initialize the GCS Link Generator"""
        self.credentials_file = credentials_file
        self.bucket_name = bucket_name
        self.client = None
        self.bucket = None
        
        # Initialize connection
        self._initialize_connection()
    
    def _initialize_connection(self):
        """Initialize Google Cloud Storage connection"""
        try:
            if not os.path.exists(self.credentials_file):
                print(f"❌ Error: Credentials file '{self.credentials_file}' not found!")
                print("Please ensure the JSON credentials file is in the current directory.")
                sys.exit(1)
            
            # Set environment variable for credentials
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = self.credentials_file
            
            # Initialize client
            self.client = storage.Client.from_service_account_json(self.credentials_file)
            self.bucket = self.client.bucket(self.bucket_name)
            
            # Test connection
            if not self.bucket.exists():
                print(f"❌ Error: Bucket '{self.bucket_name}' does not exist or is not accessible!")
                sys.exit(1)
            
            print(f"✅ Connected to bucket: {self.bucket_name}")
            
        except Exception as e:
            print(f"❌ Error connecting to Google Cloud Storage: {str(e)}")
            sys.exit(1)
    
    def extract_file_path(self, gcs_url):
        """Extract file path from GCS URL"""
        # Pattern to match GCS URLs like: https://storage.googleapis.com/bucket/path/file
        pattern = r'https://storage\.googleapis\.com/[^/]+/(.+)'
        match = re.search(pattern, gcs_url)
        
        if match:
            return match.group(1)
        else:
            # If it's already a file path (not a full URL)
            return gcs_url.strip()
    
    def generate_signed_url(self, gcs_url, expiration_hours=1):
        """Generate a signed URL for a file"""
        try:
            # Extract file path from URL
            file_path = self.extract_file_path(gcs_url)
            print(f"🔗 Processing file: {file_path}")
            
            # Get blob
            blob = self.bucket.blob(file_path)
            
            # Check if file exists
            if not blob.exists():
                print(f"❌ File not found: {file_path}")
                return None
            
            # Generate signed URL
            signed_url = blob.generate_signed_url(
                expiration=timedelta(hours=expiration_hours),
                method="GET"
            )
            
            print(f"✅ Signed URL generated (expires in {expiration_hours} hour(s)):")
            print(f"🔗 {signed_url}")
            
            return signed_url
            
        except Exception as e:
            print(f"❌ Error generating signed URL: {str(e)}")
            return None
    
    def interactive_mode(self):
        """Interactive mode for generating signed URLs"""
        print("\n" + "="*60)
        print("🔗 GCS LINK GENERATOR")
        print("="*60)
        print("Enter GCS URLs or file paths to generate signed URLs")
        print("Examples:")
        print("  - https://storage.googleapis.com/islamnow/quran/word-by-word/114_006_002.mp3")
        print("  - quran/word-by-word/114_006_002.mp3")
        print("  - Type 'quit' or 'exit' to stop")
        print("="*60)
        
        while True:
            try:
                user_input = input("\n🔗 Enter GCS URL or file path: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                
                if not user_input:
                    print("❌ Please enter a URL or file path.")
                    continue
                
                # Generate signed URL
                signed_url = self.generate_signed_url(user_input)
                
                if signed_url:
                    print(f"\n📋 Copy this signed URL:")
                    print(f"🔗 {signed_url}")
                    print(f"⏰ Expires in 1 hour")
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {str(e)}")

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="GCS Link Generator - Generate signed URLs for Google Cloud Storage files")
    parser.add_argument("--credentials", "-c", default="google-cloud.json", 
                       help="Path to Google Cloud credentials JSON file")
    parser.add_argument("--bucket", "-b", default="islamnow", 
                       help="GCS bucket name")
    parser.add_argument("--url", "-u", type=str, 
                       help="GCS URL to generate signed URL for")
    parser.add_argument("--hours", "-h", type=int, default=1, 
                       help="Expiration hours (default: 1)")
    parser.add_argument("--interactive", "-i", action="store_true", 
                       help="Run in interactive mode")
    
    args = parser.parse_args()
    
    # Initialize generator
    generator = GCSLinkGenerator(args.credentials, args.bucket)
    
    if args.url:
        # Single URL mode
        generator.generate_signed_url(args.url, args.hours)
    elif args.interactive or len(sys.argv) == 1:
        # Interactive mode
        generator.interactive_mode()
    else:
        print("Use --help for available options or run without arguments for interactive mode.")

if __name__ == "__main__":
    main()
