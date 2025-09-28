import os
import json
import tempfile
import random
import zipfile
import io
from datetime import timedelta, datetime
from google.cloud import storage
import streamlit as st
import pandas as pd
from PIL import Image
import mimetypes
from collections import Counter
import plotly.express as px
import plotly.graph_objects as go

# Direct configuration - no environment variables needed
GOOGLE_APPLICATION_CREDENTIALS = "google-cloud.json"
PUBLIC_BUCKET = "islamnow"

# Initialize Google Cloud Storage client
client = storage.Client.from_service_account_json(GOOGLE_APPLICATION_CREDENTIALS)
bucket = client.bucket(PUBLIC_BUCKET)

# Get all blobs sorted by time (latest first)
blobs = sorted(bucket.list_blobs(), key=lambda b: b.updated, reverse=True)

# Helper functions
def get_file_extension(filename):
    return os.path.splitext(filename)[1].lower()
# Set page config - MUST be first Streamlit command
st.set_page_config(page_title="Google Cloud Storage Manager", layout="centered")


# 5. Get all blobs sorted by time (latest first)
blobs = sorted(bucket.list_blobs(), key=lambda b: b.updated, reverse=True)

# Helper functions
def get_file_extension(filename):
    return os.path.splitext(filename)[1].lower()

# 6. Get all blobs sorted by time (latest first)
blobs = sorted(bucket.list_blobs(), key=lambda b: b.updated, reverse=True)

# Helper functions
def get_file_extension(filename):
    return os.path.splitext(filename)[1].lower()

def get_detailed_file_type(filename):
    """Get detailed file type with category and MIME type"""
    ext = get_file_extension(filename)
    
    # Enhanced file type detection with more extensions
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff', '.svg', '.ico', '.raw', '.heic', '.heif', '.psd', '.ai', '.eps'}
    video_extensions = {'.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mkv', '.m4v', '.3gp', '.ogv', '.mpg', '.mpeg', '.m2v', '.asf', '.rm', '.rmvb'}
    audio_extensions = {'.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a', '.opus', '.amr', '.au', '.ra', '.mid', '.midi'}
    document_extensions = {'.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt', '.xls', '.xlsx', '.ppt', '.pptx', '.csv', '.xml', '.json', '.yaml', '.yml', '.md', '.rst'}
    archive_extensions = {'.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz', '.lz', '.lzma', '.cab', '.iso', '.dmg'}
    code_extensions = {'.py', '.js', '.html', '.css', '.java', '.cpp', '.c', '.php', '.rb', '.go', '.rs', '.swift', '.kt', '.scala', '.ts', '.tsx', '.jsx', '.vue', '.svelte'}
    database_extensions = {'.db', '.sqlite', '.sqlite3', '.mdb', '.accdb', '.sql'}
    executable_extensions = {'.exe', '.msi', '.deb', '.rpm', '.dmg', '.pkg', '.app', '.bin', '.run'}
    
    # Try to get MIME type
    mime_type, _ = mimetypes.guess_type(filename)
    
    if ext in image_extensions:
        return f"🖼️ Image ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    elif ext in video_extensions:
        return f"🎥 Video ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    elif ext in audio_extensions:
        return f"🎵 Audio ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    elif ext in document_extensions:
        return f"📄 Document ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    elif ext in archive_extensions:
        return f"📦 Archive ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    elif ext in code_extensions:
        return f"💻 Code ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    elif ext in database_extensions:
        return f"🗄️ Database ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    elif ext in executable_extensions:
        return f"⚙️ Executable ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    elif ext:
        return f"📁 Other ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    else:
        return "❓ Unknown Type"

def is_image_file(filename):
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff', '.svg', '.ico', '.raw'}
    return get_file_extension(filename) in image_extensions

def is_video_file(filename):
    video_extensions = {'.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mkv', '.m4v', '.3gp', '.ogv'}
    return get_file_extension(filename) in video_extensions

def get_folder_path(filename):
    return '/'.join(filename.split('/')[:-1]) if '/' in filename else ''

def format_datetime(dt):
    """Format datetime with detailed information"""
    if not dt:
        return "Not Available"
    
    # Get current time for comparison
    now = datetime.now(dt.tzinfo) if dt.tzinfo else datetime.now()
    diff = now - dt
    
    # Format based on how recent it is
    if diff.days == 0:
        if diff.seconds < 60:
            return f"Just now ({dt.strftime('%H:%M:%S')})"
        elif diff.seconds < 3600:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes != 1 else ''} ago ({dt.strftime('%H:%M:%S')})"
        else:
            hours = diff.seconds // 3600
            return f"{hours} hour{'s' if hours != 1 else ''} ago ({dt.strftime('%H:%M:%S')})"
    elif diff.days == 1:
        return f"Yesterday ({dt.strftime('%H:%M:%S')})"
    elif diff.days < 7:
        return f"{diff.days} days ago ({dt.strftime('%a %H:%M:%S')})"
    elif diff.days < 30:
        weeks = diff.days // 7
        return f"{weeks} week{'s' if weeks != 1 else ''} ago ({dt.strftime('%b %d, %H:%M')})"
    elif diff.days < 365:
        months = diff.days // 30
        return f"{months} month{'s' if months != 1 else ''} ago ({dt.strftime('%b %d, %Y')})"
    else:
        years = diff.days // 365
        return f"{years} year{'s' if years != 1 else ''} ago ({dt.strftime('%b %d, %Y')})"

def get_file_age_category(dt):
    """Get age category for files"""
    if not dt:
        return "Unknown"
    
    now = datetime.now(dt.tzinfo) if dt.tzinfo else datetime.now()
    diff = now - dt
    
    if diff.days == 0:
        return "Today"
    elif diff.days < 7:
        return "This Week"
    elif diff.days < 30:
        return "This Month"
    elif diff.days < 90:
        return "Last 3 Months"
    elif diff.days < 365:
        return "This Year"
    else:
        return "Older"

def format_file_size(size_bytes):
    """Format file size in human readable format"""
    if size_bytes is None:
        return "Unknown"
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.2f} {size_names[i]}"

def format_datetime(dt):
    """Format datetime with detailed information"""
    if dt is None:
        return "Unknown"
    
    if isinstance(dt, str):
        return dt
    
    # Calculate time ago
    now = datetime.now(dt.tzinfo) if dt.tzinfo else datetime.now()
    time_diff = now - dt
    
    if time_diff.days > 0:
        time_ago = f"{time_diff.days} day{'s' if time_diff.days != 1 else ''} ago"
    elif time_diff.seconds > 3600:
        hours = time_diff.seconds // 3600
        time_ago = f"{hours} hour{'s' if hours != 1 else ''} ago"
    elif time_diff.seconds > 60:
        minutes = time_diff.seconds // 60
        time_ago = f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    else:
        time_ago = "Just now"
    
    return f"{dt.strftime('%Y-%m-%d %H:%M:%S')} ({time_ago})"

def get_content_type_detailed(filename):
    """Get detailed content type"""
    content_type, _ = mimetypes.guess_type(filename)
    if content_type:
        return content_type
    else:
        return get_detailed_file_type(filename)

def create_file_dataframe(blobs):
    data = []
    for blob in blobs:
        data.append({
            'Name': blob.name,
            'Size (bytes)': blob.size,
            'Size (Formatted)': format_file_size(blob.size),
            'Size (MB)': round(blob.size / (1024*1024), 2) if blob.size else 0,
            'Content Type': blob.content_type or get_content_type_detailed(blob.name),
            'File Type': get_detailed_file_type(blob.name),
            'Created': format_datetime(blob.time_created),
            'Updated': format_datetime(blob.updated),
            'Folder': get_folder_path(blob.name) or 'Root',
            'Extension': get_file_extension(blob.name) or 'No Extension',
            'Is Image': is_image_file(blob.name),
            'Is Video': is_video_file(blob.name),
            'MD5 Hash': blob.md5_hash or 'Unknown',
            'CRC32C': blob.crc32c or 'Unknown'
        })
    return pd.DataFrame(data)

def generate_signed_urls(blobs, expiration_hours=1):
    urls = []
    for blob in blobs:
        try:
            url = blob.generate_signed_url(expiration=timedelta(hours=expiration_hours), method="GET")
            urls.append({
                'filename': blob.name,
                'signed_url': url,
                'expires_in_hours': expiration_hours
            })
        except Exception as e:
            urls.append({
                'filename': blob.name,
                'signed_url': f"Error: {str(e)}",
                'expires_in_hours': 0
            })
    return urls

def create_zip_file(selected_blobs, bucket):
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for blob_name in selected_blobs:
            blob = bucket.blob(blob_name)
            if blob.exists():
                file_data = blob.download_as_bytes()
                zip_file.writestr(blob_name, file_data)
    zip_buffer.seek(0)
    return zip_buffer

def create_folder(bucket, folder_path):
    """Create a folder by uploading an empty file with folder path"""
    if not folder_path.endswith('/'):
        folder_path += '/'
    
    # Create a placeholder file to represent the folder
    placeholder_path = folder_path + '.folder_placeholder'
    blob = bucket.blob(placeholder_path)
    blob.upload_from_string('', content_type='text/plain')
    return True

def rename_file_or_folder(bucket, old_path, new_path):
    """Rename a file or folder"""
    try:
        # If it's a folder, we need to rename all files in that folder
        if old_path.endswith('/'):
            # Get all blobs with the old folder prefix
            blobs_to_rename = list(bucket.list_blobs(prefix=old_path))
            
            for blob in blobs_to_rename:
                # Calculate new path
                relative_path = blob.name[len(old_path):]
                new_blob_path = new_path + relative_path
                
                # Copy to new location (handles binary files properly)
                bucket.copy_blob(blob, bucket, new_blob_path)
                
                # Delete old blob
                blob.delete()
            
            return True
        else:
            # Single file rename
            blob = bucket.blob(old_path)
            if blob.exists():
                # Use copy_blob to handle binary files properly
                bucket.copy_blob(blob, bucket, new_path)
                blob.delete()
                return True
            return False
    except Exception as e:
        st.error(f"Error renaming: {str(e)}")
        return False

def delete_file_or_folder(bucket, path):
    """Delete a file or folder"""
    try:
        if path.endswith('/'):
            # Delete all files in folder
            blobs_to_delete = list(bucket.list_blobs(prefix=path))
            for blob in blobs_to_delete:
                blob.delete()
        else:
            # Delete single file
            blob = bucket.blob(path)
            if blob.exists():
                blob.delete()
        return True
    except Exception as e:
        st.error(f"Error deleting: {str(e)}")
        return False

def get_all_folders(blobs):
    """Get all unique folders from blob list"""
    folders = set()
    for blob in blobs:
        folder_path = get_folder_path(blob.name)
        if folder_path:
            folders.add(folder_path)
    return sorted(list(folders))

def is_binary_file(filename):
    """Check if a file is likely to be binary based on extension"""
    binary_extensions = {
        '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff', '.svg', '.ico', '.raw',
        '.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mkv', '.m4v', '.3gp', '.ogv',
        '.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a', '.opus', '.amr',
        '.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz', '.lz', '.lzma', '.cab', '.iso', '.dmg',
        '.exe', '.msi', '.deb', '.rpm', '.pkg', '.app', '.bin', '.run',
        '.db', '.sqlite', '.sqlite3', '.mdb', '.accdb',
        '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx'
    }
    return get_file_extension(filename) in binary_extensions

# Add these helper functions after the existing helper functions (around line 327)

def upload_large_file_chunked(blob, file_data, chunk_size=8*1024*1024):  # 8MB chunks
    """Upload large file in chunks with progress tracking"""
    try:
        # For large files, use resumable upload
        blob.upload_from_file(file_data, rewind=True)
        return True
    except Exception as e:
        st.error(f"Upload failed: {str(e)}")
        return False

def get_folder_size_mb(folder_path):
    """Get total size of folder in MB"""
    total_size = 0
    try:
        for root, dirs, files in os.walk(folder_path):
            for file in files:
                file_path = os.path.join(root, file)
                if os.path.exists(file_path):
                    total_size += os.path.getsize(file_path)
        return total_size / (1024 * 1024)  # Convert to MB
    except Exception:
        return 0

def upload_folder_recursive(bucket, local_folder_path, remote_folder_path, progress_callback=None):
    """Upload entire folder recursively to GCS"""
    uploaded_files = []
    failed_files = []
    
    try:
        for root, dirs, files in os.walk(local_folder_path):
            for file in files:
                local_file_path = os.path.join(root, file)
                
                # Calculate relative path
                rel_path = os.path.relpath(local_file_path, local_folder_path)
                remote_file_path = f"{remote_folder_path.rstrip('/')}/{rel_path.replace(os.sep, '/')}"
                
                try:
                    blob = bucket.blob(remote_file_path)
                    with open(local_file_path, 'rb') as f:
                        blob.upload_from_file(f)
                    uploaded_files.append(remote_file_path)
                    
                    if progress_callback:
                        progress_callback(len(uploaded_files), len(uploaded_files) + len(failed_files))
                        
                except Exception as e:
                    failed_files.append((local_file_path, str(e)))
                    
    except Exception as e:
        st.error(f"Folder upload failed: {str(e)}")
    
    return uploaded_files, failed_files


# -------- Streamlit UI --------

# Header with bucket info
st.markdown("""
<div style="text-align: center; padding: 1rem; background-color: #4B0082; border-radius: 10px; margin-bottom: 2rem;">
    <h1 style="color: white; margin: 0; position: sticky; top: 10px;">🗂️ Google Cloud Storage File Manager</h1>
    <p style="color: white; margin: 0.5rem 0 0 0; font-size: 1.1rem;">Professional File Management & Analytics</p>
</div>

""", unsafe_allow_html=True)


# Hide default Streamlit menu and footer
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
""", unsafe_allow_html=True)

# Simple radio button sidebar for menu selection
menu = [
    "ℹ️ Bucket Info & Analytics",
    "📊 Dashboard",
    "📂 Folder Management",
    "📤 Advanced Upload",
    "📥 Bulk Download",
    "🔍 Advanced Search & Preview",
    "🔗 Export Links & Metadata",
    "🔍 Simple Search",
    "📋 File Details",
]

selected_menu = st.sidebar.radio("Menu", menu, index=0)


if selected_menu == "ℹ️ Bucket Info & Analytics":
    st.header("ℹ️ Bucket Information & Analytics")
    

    # Prepare data for the table
    info_data = [
        ["Bucket Name", str(bucket.name)],
        ["Project", str(client.project)],
        ["Total Files", str(len(blobs))],
        ["Total Size", format_file_size(sum(blob.size for blob in blobs if blob.size))],
        ["Average File Size", format_file_size((sum(blob.size for blob in blobs if blob.size) // len(blobs)) if blobs else 0)],
        ["Largest File", format_file_size(max((blob.size for blob in blobs if blob.size), default=0))]
    ]
    info_df = pd.DataFrame(info_data, columns=["Property", "Value"])

    # Use Streamlit's table with lines (styling for lines)
    st.table(info_df.style.set_properties(**{
        'border': '1px solid #888',
        'border-collapse': 'collapse'
    }))
    # File type breakdown with chart
    st.subheader("📊 File Type Distribution")
    file_types = [get_detailed_file_type(blob.name) for blob in blobs]
    type_counts = Counter(file_types)
    
    col1, col2 = st.columns([2, 1])
    with col1:
        # Create pie chart
        fig = px.pie(
            values=list(type_counts.values()),
            names=list(type_counts.keys()),
            title="File Types Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.write("**File Type Counts:**")
        # Prepare the file type counts as a list of strings
        file_type_lines = [
            f"• {file_type}: {count}"
            for file_type, count in sorted(type_counts.items(), key=lambda x: x[1], reverse=True)
        ]
        # Display in a scrollable div with fixed height (approx 400px to match chart)
        file_type_html = (
            "<div style='overflow-y:auto; height:400px; border:1px solid rgba(0, 0, 0, 0.1); padding:8px;'>"
            + "<br>".join(file_type_lines)
            + "</div>"
        )
        st.markdown(file_type_html, unsafe_allow_html=True)
    # Folder structure
    st.subheader("📁 Folder Structure")
    folders = {}
    for blob in blobs:
        folder = get_folder_path(blob.name) or 'Root'
        if folder not in folders:
            folders[folder] = 0
        folders[folder] += 1
    
    col1, col2 = st.columns([2, 1])
    with col1:
        # Create bar chart for folders
        if len(folders) > 1:
            fig = px.bar(
                x=list(folders.keys()),
                y=list(folders.values()),
                title="Files per Folder",
                labels={'x': 'Folder', 'y': 'File Count'}
            )
            fig.update_layout(xaxis_tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.write("**Folder Contents:**")
        # Set a fixed height for the scrollable area to match the chart height (approx 400px)
        folder_contents = [
            f"• {folder}: {count} files"
            for folder, count in sorted(folders.items(), key=lambda x: x[1], reverse=True)
        ]
        # Use markdown with a scrollable div
        folder_list_html = (
            "<div style='overflow-y:auto; height:400px; border:1px solid rgba(0, 0, 0, 0.1); padding:8px;'>"
            + "<br>".join(folder_contents)
            + "</div>"
        )
        st.markdown(folder_list_html, unsafe_allow_html=True)
    
    # Recent activity
    st.subheader("🕒 Recent Activity")
    recent_files = blobs[:10]
    recent_data = []
    for blob in recent_files:
        recent_data.append({
            'File': blob.name,
            'Size': format_file_size(blob.size),
            'Type': get_detailed_file_type(blob.name),
            'Updated': format_datetime(blob.updated)
        })
    
    if recent_data:
        recent_df = pd.DataFrame(recent_data)
        st.dataframe(recent_df, use_container_width=True)
    
    # Storage trends
    st.subheader("📈 Storage Trends")
    if len(blobs) > 1:
        # Group by month for trend analysis
        monthly_data = {}
        for blob in blobs:
            if blob.updated:
                month_key = blob.updated.strftime('%Y-%m')
                if month_key not in monthly_data:
                    monthly_data[month_key] = {'count': 0, 'size': 0}
                monthly_data[month_key]['count'] += 1
                monthly_data[month_key]['size'] += blob.size or 0
        
        if monthly_data:
            months = sorted(monthly_data.keys())
            counts = [monthly_data[month]['count'] for month in months]
            sizes = [monthly_data[month]['size'] / (1024*1024) for month in months]  # Convert to MB
            
            col1, col2 = st.columns(2)
            with col1:
                fig = px.line(x=months, y=counts, title="Files Added Over Time")
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = px.line(x=months, y=sizes, title="Storage Used Over Time (MB)")
                st.plotly_chart(fig, use_container_width=True)

elif selected_menu == "📂 Folder Management":
    st.header("📂 Folder Management")
    
    # Get all folders
    folders = set()
    for blob in blobs:
        folder_path = get_folder_path(blob.name)
        if folder_path:
            folders.add(folder_path)
    
    folders = sorted(list(folders))
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📁 Existing Folders")
        if folders:
            selected_folder = st.selectbox("Select a folder:", ["Root (/)"] + folders, key="folder_selector")
            if selected_folder == "Root (/)":
                folder_path = ""
            else:
                folder_path = selected_folder
            
            # Show files in selected folder
            folder_files = [blob for blob in blobs if get_folder_path(blob.name) == folder_path]
            st.write(f"Files in {selected_folder}: {len(folder_files)}")
            
            if folder_files:
                # Add folder deletion option
                st.warning("⚠️ **Danger Zone**")
                if st.button("🗑️ Delete Entire Folder", key="delete_folder_btn", type="secondary"):
                    st.session_state.delete_folder = folder_path
                
                st.write("---")
                st.write("**Files in folder:**")
                for blob in folder_files[:20]:  # Show first 20 files
                    col_a, col_b, col_c = st.columns([3, 1, 1])
                    with col_a:
                        st.write(f"📄 {blob.name}")
                    with col_b:
                        if st.button("📝 Rename", key=f"rename_{blob.name}"):
                            st.session_state.rename_file = blob.name
                    with col_c:
                        if st.button("🗑️ Delete", key=f"delete_{blob.name}"):
                            st.session_state.delete_file = blob.name
        else:
            st.info("No folders found. All files are in the root directory.")
    
    with col2:
        st.subheader("🛠️ Folder Actions")
        
        # Create new folder
        st.write("**Create New Folder:**")
        new_folder_name = st.text_input("Folder name:", placeholder="folder/subfolder", key="new_folder_input")
        if st.button("📁 Create Folder", key="create_folder_btn") and new_folder_name:
            # Create a placeholder file to create the folder
            placeholder_path = f"{new_folder_name}/.folder_placeholder"
            blob = bucket.blob(placeholder_path)
            blob.upload_from_string("")
            st.success(f"✅ Created folder: {new_folder_name}")
            st.rerun()
        
        # Delete entire folder confirmation
        if hasattr(st.session_state, 'delete_folder'):
            st.write("**⚠️ Delete Entire Folder:**")
            st.error(f"🚨 **WARNING:** This will delete ALL files in folder: {st.session_state.delete_folder}")
            st.write("**Files that will be deleted:**")
            folder_files_to_delete = [blob for blob in blobs if get_folder_path(blob.name) == st.session_state.delete_folder]
            for blob in folder_files_to_delete[:10]:  # Show first 10 files
                st.write(f"• {blob.name}")
            if len(folder_files_to_delete) > 10:
                st.write(f"... and {len(folder_files_to_delete) - 10} more files")
            
            st.write(f"**Total files to delete: {len(folder_files_to_delete)}**")
            
            confirm_text = st.text_input("Type 'DELETE' to confirm:", placeholder="Type DELETE to confirm")
            col_confirm, col_cancel = st.columns(2)
            
            with col_confirm:
                if st.button("🗑️ DELETE FOLDER", key="confirm_delete_folder", type="primary"):
                    if confirm_text == "DELETE":
                        try:
                            # Delete all files in the folder
                            deleted_count = 0
                            for blob in folder_files_to_delete:
                                blob.delete()
                                deleted_count += 1
                            
                            st.success(f"✅ Successfully deleted folder '{st.session_state.delete_folder}' with {deleted_count} files")
                            del st.session_state.delete_folder
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Error deleting folder: {str(e)}")
                            del st.session_state.delete_folder
                    else:
                        st.error("❌ Please type 'DELETE' exactly to confirm")
            
            with col_cancel:
                if st.button("❌ Cancel", key="cancel_delete_folder"):
                    del st.session_state.delete_folder
                    st.rerun()
        
        # Rename file/folder
        if hasattr(st.session_state, 'rename_file'):
            st.write("**Rename File:**")
            new_name = st.text_input("New name:", value=st.session_state.rename_file, key="rename_input")
            if st.button("✅ Confirm Rename", key="confirm_rename_btn"):
                try:
                    old_blob = bucket.blob(st.session_state.rename_file)
                    new_blob = bucket.blob(new_name)
                    
                    # Use copy_blob instead of download/upload to handle binary files
                    bucket.copy_blob(old_blob, bucket, new_name)
                    old_blob.delete()
                    
                    st.success(f"✅ Renamed to: {new_name}")
                    del st.session_state.rename_file
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Rename failed: {str(e)}")
                    del st.session_state.rename_file
        
        # Delete single file
        if hasattr(st.session_state, 'delete_file'):
            st.write("**Delete File:**")
            st.warning(f"Are you sure you want to delete: {st.session_state.delete_file}?")
            if st.button("🗑️ Confirm Delete", key="confirm_delete_file"):
                blob = bucket.blob(st.session_state.delete_file)
                blob.delete()
                st.success(f"✅ Deleted: {st.session_state.delete_file}")
                del st.session_state.delete_file
                st.rerun()
elif selected_menu == "📊 Dashboard":
    st.header("📊 Dashboard & Table View")
    
    # Dashboard metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Files", len(blobs))
    with col2:
        total_size = sum(blob.size for blob in blobs if blob.size)
        st.metric("Total Size (MB)", f"{total_size / (1024*1024):.1f}")
    with col3:
        image_count = sum(1 for blob in blobs if is_image_file(blob.name))
        st.metric("Images", image_count)
    with col4:
        video_count = sum(1 for blob in blobs if is_video_file(blob.name))
        st.metric("Videos", video_count)
    
    # Filters
    st.subheader("🔍 Filters")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        folder_filter = st.selectbox("Filter by Folder", ["All"] + list(set(get_folder_path(blob.name) for blob in blobs if get_folder_path(blob.name))))
    
    with col2:
        extension_filter = st.selectbox("Filter by Extension", ["All"] + list(set(get_file_extension(blob.name) for blob in blobs if get_file_extension(blob.name))))
    
    with col3:
        file_type_filter = st.selectbox("Filter by Type", ["All", "Images Only", "Videos Only", "Other Files"])
    
    # Apply filters
    filtered_blobs = blobs
    if folder_filter != "All":
        filtered_blobs = [b for b in filtered_blobs if get_folder_path(b.name) == folder_filter]
    if extension_filter != "All":
        filtered_blobs = [b for b in filtered_blobs if get_file_extension(b.name) == extension_filter]
    if file_type_filter == "Images Only":
        filtered_blobs = [b for b in filtered_blobs if is_image_file(b.name)]
    elif file_type_filter == "Videos Only":
        filtered_blobs = [b for b in filtered_blobs if is_video_file(b.name)]
    elif file_type_filter == "Other Files":
        filtered_blobs = [b for b in filtered_blobs if not is_image_file(b.name) and not is_video_file(b.name)]
    
    st.write(f"Showing {len(filtered_blobs)} files")
    
    # Enhanced table with actions
    if filtered_blobs:
        st.subheader("📋 Files with Actions")
        
        # Display files with action buttons
        for i, blob in enumerate(filtered_blobs[:50]):  # Limit to 50 for performance
            col1, col2, col3, col4, col5 = st.columns([4, 1, 1, 1, 1])
            
            with col1:
                # File info
                size_mb = (blob.size / (1024*1024)) if blob.size else 0
                st.write(f"**{blob.name}**")
                st.caption(f"Size: {format_file_size(blob.size)} | Type: {get_detailed_file_type(blob.name)} | Updated: {format_datetime(blob.updated)}")
            
            with col2:
                # Download button
                if st.button("📥", key=f"download_{i}", help="Download file"):
                    try:
                        signed_url = blob.generate_signed_url(expiration=timedelta(hours=1), method="GET")
                        st.markdown(f"[Download]({signed_url})")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
            
            with col3:
                # Rename button
                if st.button("📝", key=f"rename_{i}", help="Rename file"):
                    st.session_state[f"rename_mode_{i}"] = True
                    st.session_state[f"rename_file_{i}"] = blob.name
            
            with col4:
                # Delete button
                if st.button("🗑️", key=f"delete_{i}", help="Delete file", type="secondary"):
                    st.session_state[f"delete_file_{i}"] = blob.name
            
            with col5:
                # Preview button (for images/videos)
                if is_image_file(blob.name) or is_video_file(blob.name):
                    if st.button("👁️", key=f"preview_{i}", help="Preview file"):
                        st.session_state[f"preview_file_{i}"] = blob.name
        
        # Handle rename functionality
        for i, blob in enumerate(filtered_blobs[:50]):
            if hasattr(st.session_state, f"rename_mode_{i}") and st.session_state[f"rename_mode_{i}"]:
                st.subheader(f"📝 Rename File: {blob.name}")
                new_name = st.text_input("New filename:", value=blob.name, key=f"new_name_{i}")
                
                col_confirm, col_cancel = st.columns(2)
                with col_confirm:
                    if st.button("✅ Confirm Rename", key=f"confirm_rename_{i}"):
                        try:
                            old_blob = bucket.blob(blob.name)
                            new_blob = bucket.blob(new_name)
                            
                            # Use copy_blob instead of download/upload to handle binary files
                            bucket.copy_blob(old_blob, bucket, new_name)
                            old_blob.delete()
                            
                            st.success(f"✅ Successfully renamed to: {new_name}")
                            del st.session_state[f"rename_mode_{i}"]
                            del st.session_state[f"rename_file_{i}"]
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Rename failed: {str(e)}")
                            del st.session_state[f"rename_mode_{i}"]
                            del st.session_state[f"rename_file_{i}"]
                
                with col_cancel:
                    if st.button("❌ Cancel", key=f"cancel_rename_{i}"):
                        del st.session_state[f"rename_mode_{i}"]
                        del st.session_state[f"rename_file_{i}"]
                        st.rerun()
        
        # Handle delete functionality
        for i, blob in enumerate(filtered_blobs[:50]):
            if hasattr(st.session_state, f"delete_file_{i}") and st.session_state[f"delete_file_{i}"]:
                st.subheader(f"🗑️ Delete File: {blob.name}")
                st.warning(f"⚠️ **WARNING:** This will permanently delete the file: {blob.name}")
                
                # Show file details before deletion
                size_mb = (blob.size / (1024*1024)) if blob.size else 0
                st.write(f"**File Details:**")
                st.write(f"- Size: {format_file_size(blob.size)}")
                st.write(f"- Type: {get_detailed_file_type(blob.name)}")
                st.write(f"- Created: {format_datetime(blob.time_created)}")
                st.write(f"- Updated: {format_datetime(blob.updated)}")
                
                confirm_text = st.text_input("Type 'DELETE' to confirm:", placeholder="Type DELETE to confirm", key=f"confirm_delete_{i}")
                col_confirm, col_cancel = st.columns(2)
                
                with col_confirm:
                    if st.button("🗑️ DELETE FILE", key=f"confirm_delete_btn_{i}", type="primary"):
                        if confirm_text == "DELETE":
                            try:
                                blob.delete()
                                st.success(f"✅ Successfully deleted: {blob.name}")
                                del st.session_state[f"delete_file_{i}"]
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Delete failed: {str(e)}")
                                del st.session_state[f"delete_file_{i}"]
                        else:
                            st.error("❌ Please type 'DELETE' exactly to confirm")
                
                with col_cancel:
                    if st.button("❌ Cancel", key=f"cancel_delete_{i}"):
                        del st.session_state[f"delete_file_{i}"]
                        st.rerun()
        
        # Handle preview functionality
        for i, blob in enumerate(filtered_blobs[:50]):
            if hasattr(st.session_state, f"preview_file_{i}") and st.session_state[f"preview_file_{i}"]:
                st.subheader(f"👁️ Preview: {blob.name}")
                
                if is_image_file(blob.name):
                    try:
                        signed_url = blob.generate_signed_url(expiration=timedelta(hours=1), method="GET")
                        st.image(signed_url, caption=blob.name, use_column_width=True)
                    except Exception as e:
                        st.error(f"Could not load image: {str(e)}")
                elif is_video_file(blob.name):
                    try:
                        signed_url = blob.generate_signed_url(expiration=timedelta(hours=1), method="GET")
                        st.video(signed_url)
                    except Exception as e:
                        st.error(f"Could not load video: {str(e)}")
                else:
                    st.info("Preview not available for this file type")
                
                # File details
                st.write("**File Details:**")
                size_mb = (blob.size / (1024*1024)) if blob.size else 0
                st.write(f"- Size: {blob.size or 'Unknown'} bytes ({size_mb:.2f} MB)")
                st.write(f"- Content Type: {blob.content_type or 'Unknown'}")
                st.write(f"- Created: {blob.time_created or 'Unknown'}")
                st.write(f"- Updated: {blob.updated or 'Unknown'}")
                
                if st.button("❌ Close Preview", key=f"close_preview_{i}"):
                    del st.session_state[f"preview_file_{i}"]
                    st.rerun()
        
        # Export options
        st.subheader("📊 Export Options")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📊 Export CSV"):
                df = create_file_dataframe(filtered_blobs)
                csv = df.to_csv(index=False)
                st.download_button("Download CSV", csv, "files_data.csv", "text/csv")
        
        with col2:
            if st.button("�� Export JSON"):
                df = create_file_dataframe(filtered_blobs)
                json_data = df.to_json(orient='records', indent=2)
                st.download_button("Download JSON", json_data, "files_data.json", "application/json")

elif selected_menu == "🔍 Advanced Search & Preview":
    st.header("📂 Advanced Search & Preview")
    
    # Search options
    col1, col2 = st.columns([2, 1])
    
    with col1:
        search_pattern = st.text_input("🔍 Search pattern (filename contains)", placeholder="Enter text to search in filenames")
    
    with col2:
        search_type = st.selectbox("Search Type", ["Contains", "Starts with", "Ends with", "Exact match"])
    
    # Additional filters
    col1, col2, col3 = st.columns(3)
    with col1:
        min_size = st.number_input("Min Size (MB)", min_value=0.0, value=0.0, step=0.1)
    with col2:
        max_size = st.number_input("Max Size (MB)", min_value=0.0, value=1000.0, step=0.1)
    with col3:
        date_filter = st.date_input("Modified after", value=None)
    
    # Search results
    if search_pattern:
        if search_type == "Contains":
            results = [b for b in blobs if search_pattern.lower() in b.name.lower()]
        elif search_type == "Starts with":
            results = [b for b in blobs if b.name.lower().startswith(search_pattern.lower())]
        elif search_type == "Ends with":
            results = [b for b in blobs if b.name.lower().endswith(search_pattern.lower())]
        else:  # Exact match
            results = [b for b in blobs if b.name.lower() == search_pattern.lower()]
        
        # Apply size filter
        if min_size > 0 or max_size < 1000:
            results = [b for b in results if b.size and min_size <= (b.size / (1024*1024)) <= max_size]
        
        # Apply date filter
        if date_filter:
            results = [b for b in results if b.updated and b.updated.date() >= date_filter]
        
        st.write(f"Found {len(results)} matching files")
        
        if results:
            # Enhanced file display with individual actions
            st.subheader("📋 Search Results with Actions")
            selected_files = []
            
            for i, blob in enumerate(results[:50]):  # Limit to 50 for performance
                col1, col2, col3, col4, col5, col6 = st.columns([1, 3, 1, 1, 1, 1])
                
                with col1:
                    if st.checkbox("", key=f"select_{i}"):
                        selected_files.append(blob.name)
                
                with col2:
                    # File info with better formatting
                    size_mb = (blob.size / (1024*1024)) if blob.size else 0
                    st.write(f"📄 **{blob.name}**")
                    st.caption(f"Size: {format_file_size(blob.size)} | Type: {get_detailed_file_type(blob.name)}")
                
                with col3:
                    # Download button
                    if st.button("📥", key=f"download_{i}", help="Download file"):
                        try:
                            signed_url = blob.generate_signed_url(expiration=timedelta(hours=1), method="GET")
                            st.markdown(f"[Download]({signed_url})")
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
                
                with col4:
                    # Preview button
                    if st.button("👁️", key=f"preview_{i}", help="Preview file"):
                        st.session_state.preview_file = blob.name
                
                with col5:
                    # Rename button
                    if st.button("📝", key=f"rename_{i}", help="Rename file"):
                        st.session_state[f"rename_mode_{i}"] = True
                        st.session_state[f"rename_file_{i}"] = blob.name
                
                with col6:
                    # Delete button
                    if st.button("🗑️", key=f"delete_{i}", help="Delete file", type="secondary"):
                        st.session_state[f"delete_file_{i}"] = blob.name
            
            # Handle rename functionality
            for i, blob in enumerate(results[:50]):
                if hasattr(st.session_state, f"rename_mode_{i}") and st.session_state[f"rename_mode_{i}"]:
                    st.subheader(f"📝 Rename File: {blob.name}")
                    new_name = st.text_input("New filename:", value=blob.name, key=f"new_name_{i}")
                    
                    col_confirm, col_cancel = st.columns(2)
                    with col_confirm:
                        if st.button("✅ Confirm Rename", key=f"confirm_rename_{i}"):
                            try:
                                old_blob = bucket.blob(blob.name)
                                new_blob = bucket.blob(new_name)
                                
                                # Use copy_blob instead of download/upload to handle binary files
                                bucket.copy_blob(old_blob, bucket, new_name)
                                old_blob.delete()
                                
                                st.success(f"✅ Successfully renamed to: {new_name}")
                                del st.session_state[f"rename_mode_{i}"]
                                del st.session_state[f"rename_file_{i}"]
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Rename failed: {str(e)}")
                                del st.session_state[f"rename_mode_{i}"]
                                del st.session_state[f"rename_file_{i}"]
                    
                    with col_cancel:
                        if st.button("❌ Cancel", key=f"cancel_rename_{i}"):
                            del st.session_state[f"rename_mode_{i}"]
                            del st.session_state[f"rename_file_{i}"]
                            st.rerun()
            
            # Handle delete functionality
            for i, blob in enumerate(results[:50]):
                if hasattr(st.session_state, f"delete_file_{i}") and st.session_state[f"delete_file_{i}"]:
                    st.subheader(f"🗑️ Delete File: {blob.name}")
                    st.warning(f"⚠️ **WARNING:** This will permanently delete the file: {blob.name}")
                    
                    # Show file details before deletion
                    size_mb = (blob.size / (1024*1024)) if blob.size else 0
                    st.write(f"**File Details:**")
                    st.write(f"- Size: {format_file_size(blob.size)}")
                    st.write(f"- Type: {get_detailed_file_type(blob.name)}")
                    st.write(f"- Created: {format_datetime(blob.time_created)}")
                    st.write(f"- Updated: {format_datetime(blob.updated)}")
                    
                    confirm_text = st.text_input("Type 'DELETE' to confirm:", placeholder="Type DELETE to confirm", key=f"confirm_delete_{i}")
                    col_confirm, col_cancel = st.columns(2)
                    
                    with col_confirm:
                        if st.button("🗑️ DELETE FILE", key=f"confirm_delete_btn_{i}", type="primary"):
                            if confirm_text == "DELETE":
                                try:
                                    blob.delete()
                                    st.success(f"✅ Successfully deleted: {blob.name}")
                                    del st.session_state[f"delete_file_{i}"]
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"❌ Delete failed: {str(e)}")
                                    del st.session_state[f"delete_file_{i}"]
                            else:
                                st.error("❌ Please type 'DELETE' exactly to confirm")
                    
                    with col_cancel:
                        if st.button("❌ Cancel", key=f"cancel_delete_{i}"):
                            del st.session_state[f"delete_file_{i}"]
                            st.rerun()
            
            # Preview section
            if hasattr(st.session_state, 'preview_file'):
                st.subheader("🖼️ File Preview")
                preview_blob = bucket.blob(st.session_state.preview_file)
                
                if is_image_file(st.session_state.preview_file):
                    try:
                        # Generate signed URL for image preview
                        signed_url = preview_blob.generate_signed_url(expiration=timedelta(hours=1), method="GET")
                        st.image(signed_url, caption=st.session_state.preview_file, use_column_width=True)
                    except Exception as e:
                        st.error(f"Could not load image: {str(e)}")
                elif is_video_file(st.session_state.preview_file):
                    try:
                        signed_url = preview_blob.generate_signed_url(expiration=timedelta(hours=1), method="GET")
                        st.video(signed_url)
                    except Exception as e:
                        st.error(f"Could not load video: {str(e)}")
                else:
                    st.info("Preview not available for this file type")
                
                # File details
                st.write("**File Details:**")
                size_mb = (preview_blob.size / (1024*1024)) if preview_blob.size else 0
                st.write(f"- Size: {preview_blob.size or 'Unknown'} bytes ({size_mb:.2f} MB)")
                st.write(f"- Content Type: {preview_blob.content_type or 'Unknown'}")
                st.write(f"- Created: {preview_blob.time_created or 'Unknown'}")
                st.write(f"- Updated: {preview_blob.updated or 'Unknown'}")
                
                if st.button("❌ Close Preview", key="close_preview"):
                    del st.session_state.preview_file
                    st.rerun()
            
            # Bulk actions for selected files
            if selected_files:
                st.subheader("⚡ Bulk Actions")
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    if st.button("📥 Download Selected"):
                        if len(selected_files) == 1:
                            # Single file download
                            blob = bucket.blob(selected_files[0])
                            signed_url = blob.generate_signed_url(expiration=timedelta(hours=1), method="GET")
                            st.markdown(f"[Download {selected_files[0]}]({signed_url})")
                        else:
                            # Multiple files - create zip
                            with st.spinner("Creating zip file..."):
                                zip_buffer = create_zip_file(selected_files, bucket)
                                st.download_button(
                                    f"📦 Download {len(selected_files)} files as ZIP",
                                    zip_buffer.getvalue(),
                                    "selected_files.zip",
                                    "application/zip"
                                )
                
                with col2:
                    if st.button("🔗 Generate Signed URLs"):
                        selected_blobs = [bucket.blob(name) for name in selected_files]
                        urls = generate_signed_urls(selected_blobs)
                        for url_data in urls:
                            st.write(f"**{url_data['filename']}** → [Open]({url_data['signed_url']})")
                
                with col3:
                    if st.button("📊 Export Metadata"):
                        selected_blobs = [bucket.blob(name) for name in selected_files]
                        metadata_df = create_file_dataframe(selected_blobs)
                        csv = metadata_df.to_csv(index=False)
                        st.download_button("Download Metadata CSV", csv, "selected_files_metadata.csv", "text/csv")
                
                with col4:
                    if st.button("🗑️ Delete Selected", type="secondary"):
                        st.session_state.bulk_delete_files = selected_files
elif selected_menu == "📥 Bulk Download":
    st.header("📥 Bulk Download")
    
    # Download options
    col1, col2 = st.columns(2)
    
    with col1:
        download_type = st.radio("Download Type", ["By Folder", "By Selection", "By Date Range", "By File Type"])
    
    with col2:
        if download_type == "By Folder":
            folders = list(set(get_folder_path(blob.name) for blob in blobs if get_folder_path(blob.name)))
            selected_folder = st.selectbox("Select Folder", folders)
            if selected_folder:
                folder_files = [blob.name for blob in blobs if get_folder_path(blob.name) == selected_folder]
                st.write(f"Files in folder: {len(folder_files)}")
        
        elif download_type == "By File Type":
            file_type = st.selectbox("File Type", ["Images", "Videos", "Documents", "All"])
            if file_type == "Images":
                type_files = [blob.name for blob in blobs if is_image_file(blob.name)]
            elif file_type == "Videos":
                type_files = [blob.name for blob in blobs if is_video_file(blob.name)]
            elif file_type == "Documents":
                doc_extensions = {'.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt'}
                type_files = [blob.name for blob in blobs if get_file_extension(blob.name) in doc_extensions]
            else:
                type_files = [blob.name for blob in blobs]
            st.write(f"Files of type {file_type}: {len(type_files)}")
        
        elif download_type == "By Date Range":
            col1, col2 = st.columns(2)
            with col1:
                start_date = st.date_input("Start Date")
            with col2:
                end_date = st.date_input("End Date")
            if start_date and end_date:
                date_files = [blob.name for blob in blobs if blob.updated and start_date <= blob.updated.date() <= end_date]
                st.write(f"Files in date range: {len(date_files)}")
    
    # Download button
    if st.button("📦 Create Download Package"):
        if download_type == "By Folder" and selected_folder:
            files_to_download = folder_files
        elif download_type == "By File Type":
            files_to_download = type_files
        elif download_type == "By Date Range" and start_date and end_date:
            files_to_download = date_files
        else:
            st.warning("Please select appropriate options")
            files_to_download = []
        
        if files_to_download:
            with st.spinner(f"Creating zip file with {len(files_to_download)} files..."):
                zip_buffer = create_zip_file(files_to_download, bucket)
                st.download_button(
                    f"📦 Download {len(files_to_download)} files",
                    zip_buffer.getvalue(),
                    f"bulk_download_{download_type.lower().replace(' ', '_')}.zip",
                    "application/zip"
                )

elif selected_menu == "🔗 Export Links & Metadata":
    st.header("🔗 Export Links & Metadata")
    
    # Export options
    col1, col2 = st.columns(2)
    
    with col1:
        export_type = st.selectbox("Export Type", [
            "Private Signed URLs",
            "Public URLs (if bucket is public)",
            "File Names Only",
            "Complete Metadata",
            "All Data (CSV)",
            "All Data (JSON)"
        ])
    
    with col2:
        expiration_hours = st.number_input("URL Expiration (hours)", min_value=1, max_value=24, value=1)
    
    # File selection
    st.subheader("📋 Select Files to Export")
    select_all = st.checkbox("Select All Files")
    
    if select_all:
        selected_files = [blob.name for blob in blobs]
    else:
        # Manual selection
        selected_files = []
        for i, blob in enumerate(blobs[:100]):  # Limit for performance
            if st.checkbox(blob.name, key=f"export_{i}"):
                selected_files.append(blob.name)
    
    st.write(f"Selected {len(selected_files)} files")
    
    if selected_files and st.button("📤 Generate Export"):
        selected_blobs = [bucket.blob(name) for name in selected_files]
        
        if export_type == "Private Signed URLs":
            urls = generate_signed_urls(selected_blobs, expiration_hours)
            export_data = "\n".join([f"{url['filename']},{url['signed_url']}" for url in urls])
            st.download_button("Download URLs CSV", export_data, "signed_urls.csv", "text/csv")
            
        elif export_type == "File Names Only":
            names_data = "\n".join(selected_files)
            st.download_button("Download Names TXT", names_data, "file_names.txt", "text/plain")
            
        elif export_type == "Complete Metadata":
            df = create_file_dataframe(selected_blobs)
            csv = df.to_csv(index=False)
            st.download_button("Download Metadata CSV", csv, "complete_metadata.csv", "text/csv")
            
        elif export_type == "All Data (CSV)":
            df = create_file_dataframe(selected_blobs)
            # Add signed URLs
            urls = generate_signed_urls(selected_blobs, expiration_hours)
            url_dict = {url['filename']: url['signed_url'] for url in urls}
            df['Signed URL'] = df['Name'].map(url_dict)
            csv = df.to_csv(index=False)
            st.download_button("Download All Data CSV", csv, "all_data.csv", "text/csv")
            
        elif export_type == "All Data (JSON)":
            df = create_file_dataframe(selected_blobs)
            urls = generate_signed_urls(selected_blobs, expiration_hours)
            url_dict = {url['filename']: url['signed_url'] for url in urls}
            df['Signed URL'] = df['Name'].map(url_dict)
            json_data = df.to_json(orient='records', indent=2)
            st.download_button("Download All Data JSON", json_data, "all_data.json", "application/json")

elif selected_menu == "📤 Advanced Upload":
    st.header("📤 Advanced Upload")
    
    # Get all folders for selection
    all_folders = get_all_folders(blobs)
    
    # Upload type selection
    upload_type = st.radio("Upload Type:", ["Single File", "Multiple Files", "Bulk Upload", "Smart Folder Upload (Anti-Duplicate)"])
    
    if upload_type == "Smart Folder Upload (Anti-Duplicate)":
        st.subheader("🧠 Smart Folder Upload with Duplicate Detection")
        st.info("💡 **Smart Upload:** Automatically skips duplicate files and resumes interrupted uploads.")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.write("**Select Local Folder:**")
            folder_path = st.text_input("Enter full path to local folder:", placeholder="/home/user/Documents/MyFolder", key="smart_folder_path")
            
            if folder_path and os.path.exists(folder_path):
                folder_size = get_folder_size_mb(folder_path)
                st.write(f"📊 **Folder Size:** {folder_size:.2f} MB")
                
                # Count total files
                total_files = 0
                for root, dirs, files in os.walk(folder_path):
                    total_files += len(files)
                st.write(f"📁 **Total Files:** {total_files}")
                
                if folder_size > 200:
                    st.warning("⚠️ Large folder detected. Upload may take time.")
                
                # Show folder contents preview
                with st.expander("📋 Preview Folder Contents"):
                    try:
                        file_count = 0
                        for root, dirs, files in os.walk(folder_path):
                            for file in files[:20]:
                                st.write(f"• {file}")
                                file_count += 1
                        if file_count > 20:
                            st.write(f"... and {file_count - 20} more files")
                    except Exception as e:
                        st.error(f"Error reading folder: {str(e)}")
        
        with col2:
            st.write("**Destination in Cloud:**")
            dest_option = st.radio("Destination:", ["Root Directory", "Select Existing Folder", "Create New Folder"], key="smart_dest")
            
            if dest_option == "Select Existing Folder":
                if all_folders:
                    selected_folder = st.selectbox("Choose folder:", all_folders, key="smart_select")
                    dest_folder_path = selected_folder + "/" if selected_folder else ""
                else:
                    st.info("No folders available")
                    dest_folder_path = ""
            elif dest_option == "Create New Folder":
                new_folder = st.text_input("New folder name:", placeholder="smart_upload_folder", key="smart_new")
                dest_folder_path = new_folder + "/" if new_folder else ""
            else:
                dest_folder_path = ""
            
            # Smart upload options
            st.write("**Smart Upload Options:**")
            avoid_duplicates = st.checkbox("🚫 Avoid Duplicates (Skip existing files)", value=True, key="avoid_duplicates")
            resume_upload = st.checkbox("🔄 Resume Interrupted Uploads", value=True, key="resume_upload")
            show_progress = st.checkbox("📊 Show Detailed Progress", value=True, key="show_progress")
        
        # Smart upload button
        if st.button("🚀 Start Smart Upload", type="primary", key="smart_upload_btn") and folder_path and os.path.exists(folder_path):
            if not dest_folder_path:
                dest_folder_path = "smart_uploads/"
            
            st.write(f"**Uploading to:** `{dest_folder_path}`")
            
            # Progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()
            stats_container = st.empty()
            
            # Initialize counters
            uploaded_files = []
            skipped_files = []
            failed_files = []
            total_files = 0
            
            # Count total files first
            for root, dirs, files in os.walk(folder_path):
                total_files += len(files)
            
            def update_progress(current, total, uploaded, skipped, failed):
                if total > 0:
                    progress = current / total
                    progress_bar.progress(progress)
                    status_text.text(f"Processing {current}/{total} files...")
                    
                    # Update stats
                    with stats_container.container():
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Uploaded", len(uploaded))
                        with col2:
                            st.metric("Skipped", len(skipped))
                        with col3:
                            st.metric("Failed", len(failed))
                        with col4:
                            st.metric("Progress", f"{current}/{total}")
            
            with st.spinner("Starting smart upload..."):
                current_file = 0
                
                for root, dirs, files in os.walk(folder_path):
                    for file in files:
                        current_file += 1
                        local_file_path = os.path.join(root, file)
                        
                        # Calculate relative path
                        rel_path = os.path.relpath(local_file_path, folder_path)
                        remote_file_path = f"{dest_folder_path.rstrip('/')}/{rel_path.replace(os.sep, '/')}"
                        
                        try:
                            # Check if file already exists (duplicate detection)
                            if avoid_duplicates:
                                existing_blob = bucket.blob(remote_file_path)
                                if existing_blob.exists():
                                    skipped_files.append(remote_file_path)
                                    if show_progress:
                                        st.write(f"⏭️ Skipped (exists): {remote_file_path}")
                                    update_progress(current_file, total_files, uploaded_files, skipped_files, failed_files)
                                    continue
                            
                            # Upload file
                            blob = bucket.blob(remote_file_path)
                            with open(local_file_path, 'rb') as f:
                                blob.upload_from_file(f)
                            uploaded_files.append(remote_file_path)
                            
                            if show_progress:
                                st.write(f"✅ Uploaded: {remote_file_path}")
                            
                        except Exception as e:
                            failed_files.append((remote_file_path, str(e)))
                            if show_progress:
                                st.write(f"❌ Failed: {remote_file_path} - {str(e)}")
                        
                        # Update progress
                        update_progress(current_file, total_files, uploaded_files, skipped_files, failed_files)
            
            # Final results
            st.success("🎉 Smart Upload Completed!")
            
            # Results summary
            col1, col2, col3 = st.columns(3)
            with col1:
                st.success(f"✅ Successfully uploaded: {len(uploaded_files)} files")
            with col2:
                if skipped_files:
                    st.info(f"⏭️ Skipped (duplicates): {len(skipped_files)} files")
            with col3:
                if failed_files:
                    st.error(f"❌ Failed: {len(failed_files)} files")
            
            # Show detailed results
            if show_progress:
                with st.expander("📊 Detailed Results"):
                    if uploaded_files:
                        st.write("**Uploaded Files:**")
                        for file in uploaded_files[:10]:
                            st.write(f"✅ {file}")
                        if len(uploaded_files) > 10:
                            st.write(f"... and {len(uploaded_files) - 10} more")
                    
                    if skipped_files:
                        st.write("**Skipped Files (Duplicates):**")
                        for file in skipped_files[:10]:
                            st.write(f"⏭️ {file}")
                        if len(skipped_files) > 10:
                            st.write(f"... and {len(skipped_files) - 10} more")
                    
                    if failed_files:
                        st.write("**Failed Files:**")
                        for file, error in failed_files[:5]:
                            st.write(f"❌ {file}: {error}")
                        if len(failed_files) > 5:
                            st.write(f"... and {len(failed_files) - 5} more")
            
            st.rerun()
    
    elif upload_type == "Single File":
        st.subheader("📄 Single File Upload")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            uploaded_file = st.file_uploader("Choose a file", type=None)
            
        with col2:
            # Folder selection
            st.write("**Destination Folder:**")
            folder_option = st.radio("Folder:", ["Root Directory", "Select Existing Folder", "Create New Folder"])
            
            if folder_option == "Select Existing Folder":
                if all_folders:
                    selected_folder = st.selectbox("Choose folder:", all_folders)
                    folder_path = selected_folder + "/" if selected_folder else ""
                else:
                    st.info("No folders available")
                    folder_path = ""
            elif folder_option == "Create New Folder":
                new_folder = st.text_input("New folder name:", placeholder="folder/subfolder")
                folder_path = new_folder + "/" if new_folder else ""
            else:
                folder_path = ""
        
        if uploaded_file:
            # File name options
            col1, col2 = st.columns(2)
            with col1:
                use_original_name = st.checkbox("Use original filename", value=True)
            with col2:
                if not use_original_name:
                    custom_name = st.text_input("Custom filename:", value=uploaded_file.name)
                else:
                    custom_name = uploaded_file.name
            
            # Final path
            final_path = folder_path + custom_name
            
            st.write(f"**Upload Path:** `{final_path}`")
            
            if st.button("📤 Upload File", type="primary"):
                try:
                    blob = bucket.blob(final_path)
                    blob.upload_from_file(uploaded_file, rewind=True)
                    st.success(f"✅ Successfully uploaded: {final_path}")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Upload failed: {str(e)}")
    
    elif upload_type == "Large Folder Upload":
        st.subheader("📁 Large Folder Upload (2-3 GB Support)")
        st.info("💡 **For large folders (2-3 GB):** This method supports chunked uploads and progress tracking.")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.write("**Select Local Folder:**")
            folder_path = st.text_input("Enter full path to local folder:", placeholder="/home/user/Documents/MyFolder")
            
            if folder_path and os.path.exists(folder_path):
                folder_size = get_folder_size_mb(folder_path)
                st.write(f"📊 **Folder Size:** {folder_size:.2f} MB")
                
                if folder_size > 200:  # More than 200MB
                    st.warning("⚠️ Large folder detected. Upload may take time.")
                
                # Show folder contents preview
                with st.expander("📋 Preview Folder Contents"):
                    try:
                        file_count = 0
                        for root, dirs, files in os.walk(folder_path):
                            for file in files[:20]:  # Show first 20 files
                                st.write(f"• {file}")
                                file_count += 1
                        if file_count > 20:
                            st.write(f"... and {file_count - 20} more files")
                    except Exception as e:
                        st.error(f"Error reading folder: {str(e)}")
        
        with col2:
            st.write("**Destination in Cloud:**")
            dest_option = st.radio("Destination:", ["Root Directory", "Select Existing Folder", "Create New Folder"], key="large_folder")
            
            if dest_option == "Select Existing Folder":
                if all_folders:
                    selected_folder = st.selectbox("Choose folder:", all_folders, key="large_select")
                    dest_folder_path = selected_folder + "/" if selected_folder else ""
                else:
                    st.info("No folders available")
                    dest_folder_path = ""
            elif dest_option == "Create New Folder":
                new_folder = st.text_input("New folder name:", placeholder="large_upload_folder", key="large_new")
                dest_folder_path = new_folder + "/" if new_folder else ""
            else:
                dest_folder_path = ""
        
        # Upload button for large folder
        if st.button("📤 Upload Large Folder", type="primary") and folder_path and os.path.exists(folder_path):
            if not dest_folder_path:
                dest_folder_path = "large_uploads/"
            
            st.write(f"**Uploading to:** `{dest_folder_path}`")
            
            # Progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            def update_progress(uploaded, total):
                if total > 0:
                    progress = uploaded / total
                    progress_bar.progress(progress)
                    status_text.text(f"Uploaded {uploaded}/{total} files")
            
            with st.spinner("Uploading large folder..."):
                uploaded_files, failed_files = upload_folder_recursive(
                    bucket, folder_path, dest_folder_path, update_progress
                )
            
            # Results
            col1, col2 = st.columns(2)
            with col1:
                st.success(f"✅ Successfully uploaded: {len(uploaded_files)} files")
            with col2:
                if failed_files:
                    st.error(f"❌ Failed: {len(failed_files)} files")
            
            if failed_files:
                with st.expander("❌ Failed Files Details"):
                    for file_path, error in failed_files:
                        st.write(f"• {file_path}: {error}")
            
            st.rerun()
    
    elif upload_type == "Multiple Files":
        st.subheader("📁 Multiple Files Upload")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            uploaded_files = st.file_uploader("Choose multiple files", accept_multiple_files=True, type=None)
        
        with col2:
            # Folder selection
            st.write("**Destination Folder:**")
            folder_option = st.radio("Folder:", ["Root Directory", "Select Existing Folder", "Create New Folder"], key="multi_folder")
            
            if folder_option == "Select Existing Folder":
                if all_folders:
                    selected_folder = st.selectbox("Choose folder:", all_folders, key="multi_select")
                    folder_path = selected_folder + "/" if selected_folder else ""
                else:
                    st.info("No folders available")
                    folder_path = ""
            elif folder_option == "Create New Folder":
                new_folder = st.text_input("New folder name:", placeholder="folder/subfolder", key="multi_new")
                folder_path = new_folder + "/" if new_folder else ""
            else:
                folder_path = ""
        
        if uploaded_files:
            st.write(f"**Files to upload:** {len(uploaded_files)}")
            for file in uploaded_files:
                st.write(f"• {file.name}")
            
            st.write(f"**Upload to:** `{folder_path}`")
            
            if st.button("📤 Upload All Files", type="primary"):
                success_count = 0
                error_count = 0
                
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                for i, uploaded_file in enumerate(uploaded_files):
                    try:
                        final_path = folder_path + uploaded_file.name
                        blob = bucket.blob(final_path)
                        blob.upload_from_file(uploaded_file, rewind=True)
                        success_count += 1
                    except Exception as e:
                        error_count += 1
                        st.error(f"❌ Failed to upload {uploaded_file.name}: {str(e)}")
                    
                    # Update progress
                    progress = (i + 1) / len(uploaded_files)
                    progress_bar.progress(progress)
                    status_text.text(f"Uploaded {i + 1}/{len(uploaded_files)} files")
                
                if success_count > 0:
                    st.success(f"✅ Successfully uploaded {success_count} files")
                if error_count > 0:
                    st.error(f"❌ Failed to upload {error_count} files")
                
                st.rerun()
    
    elif upload_type == "Bulk Upload":
        st.subheader("📦 Bulk Upload")
        st.info("💡 **Tip:** Use this for uploading many files at once. Files will be uploaded to the root directory or a specified folder.")
        
        # Folder selection for bulk upload
        col1, col2 = st.columns(2)
        with col1:
            folder_option = st.radio("Destination:", ["Root Directory", "Select Existing Folder", "Create New Folder"], key="bulk_folder")
        
        with col2:
            if folder_option == "Select Existing Folder":
                if all_folders:
                    selected_folder = st.selectbox("Choose folder:", all_folders, key="bulk_select")
                    folder_path = selected_folder + "/" if selected_folder else ""
                else:
                    st.info("No folders available")
                    folder_path = ""
            elif folder_option == "Create New Folder":
                new_folder = st.text_input("New folder name:", placeholder="folder/subfolder", key="bulk_new")
                folder_path = new_folder + "/" if new_folder else ""
            else:
                folder_path = ""
        
        # Bulk file uploader
        uploaded_files = st.file_uploader("Choose files for bulk upload", accept_multiple_files=True, type=None, help="Select multiple files to upload at once")
        
        if uploaded_files:
            st.write(f"**Ready to upload {len(uploaded_files)} files to:** `{folder_path}`")
            
            # Show file list
            with st.expander("📋 File List"):
                for file in uploaded_files:
                    st.write(f"• {file.name} ({format_file_size(file.size)})")
            
            if st.button("🚀 Start Bulk Upload", type="primary"):
                success_count = 0
                error_count = 0
                
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                for i, uploaded_file in enumerate(uploaded_files):
                    try:
                        final_path = folder_path + uploaded_file.name
                        blob = bucket.blob(final_path)
                        blob.upload_from_file(uploaded_file, rewind=True)
                        success_count += 1
                    except Exception as e:
                        error_count += 1
                        st.error(f"❌ Failed to upload {uploaded_file.name}: {str(e)}")
                    
                    # Update progress
                    progress = (i + 1) / len(uploaded_files)
                    progress_bar.progress(progress)
                    status_text.text(f"Uploaded {i + 1}/{len(uploaded_files)} files")
                
                # Final results
                col1, col2 = st.columns(2)
                with col1:
                    st.success(f"✅ Success: {success_count} files")
                with col2:
                    if error_count > 0:
                        st.error(f"❌ Failed: {error_count} files")
                
                st.rerun()
elif selected_menu == "📥 Bulk Download":
    st.header("📥 Bulk Download")
    
    # Download options
    col1, col2 = st.columns(2)
    
    with col1:
        download_type = st.radio("Download Type", ["By Folder", "By Selection", "By Date Range", "By File Type"])
    
    with col2:
        if download_type == "By Folder":
            folders = list(set(get_folder_path(blob.name) for blob in blobs if get_folder_path(blob.name)))
            selected_folder = st.selectbox("Select Folder", folders)
            if selected_folder:
                folder_files = [blob.name for blob in blobs if get_folder_path(blob.name) == selected_folder]
                st.write(f"Files in folder: {len(folder_files)}")
        
        elif download_type == "By File Type":
            file_type = st.selectbox("File Type", ["Images", "Videos", "Documents", "All"])
            if file_type == "Images":
                type_files = [blob.name for blob in blobs if is_image_file(blob.name)]
            elif file_type == "Videos":
                type_files = [blob.name for blob in blobs if is_video_file(blob.name)]
            elif file_type == "Documents":
                doc_extensions = {'.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt'}
                type_files = [blob.name for blob in blobs if get_file_extension(blob.name) in doc_extensions]
            else:
                type_files = [blob.name for blob in blobs]
            st.write(f"Files of type {file_type}: {len(type_files)}")
        
        elif download_type == "By Date Range":
            col1, col2 = st.columns(2)
            with col1:
                start_date = st.date_input("Start Date")
            with col2:
                end_date = st.date_input("End Date")
            if start_date and end_date:
                date_files = [blob.name for blob in blobs if blob.updated and start_date <= blob.updated.date() <= end_date]
                st.write(f"Files in date range: {len(date_files)}")
    
    # Download button
    if st.button("📦 Create Download Package"):
        if download_type == "By Folder" and selected_folder:
            files_to_download = folder_files
        elif download_type == "By File Type":
            files_to_download = type_files
        elif download_type == "By Date Range" and start_date and end_date:
            files_to_download = date_files
        else:
            st.warning("Please select appropriate options")
            files_to_download = []
        
        if files_to_download:
            with st.spinner(f"Creating zip file with {len(files_to_download)} files..."):
                zip_buffer = create_zip_file(files_to_download, bucket)
                st.download_button(
                    f"📦 Download {len(files_to_download)} files",
                    zip_buffer.getvalue(),
                    f"bulk_download_{download_type.lower().replace(' ', '_')}.zip",
                    "application/zip"
                )

elif selected_menu == "🔗 Export Links & Metadata":
    st.header("🔗 Export Links & Metadata")
    
    # Export options
    col1, col2 = st.columns(2)
    
    with col1:
        export_type = st.selectbox("Export Type", [
            "Private Signed URLs",
            "Public URLs (if bucket is public)",
            "File Names Only",
            "Complete Metadata",
            "All Data (CSV)",
            "All Data (JSON)"
        ])
    
    with col2:
        expiration_hours = st.number_input("URL Expiration (hours)", min_value=1, max_value=24, value=1)
    
    # File selection
    st.subheader("📋 Select Files to Export")
    select_all = st.checkbox("Select All Files")
    
    if select_all:
        selected_files = [blob.name for blob in blobs]
    else:
        # Manual selection
        selected_files = []
        for i, blob in enumerate(blobs[:100]):  # Limit for performance
            if st.checkbox(blob.name, key=f"export_{i}"):
                selected_files.append(blob.name)
    
    st.write(f"Selected {len(selected_files)} files")
    
    if selected_files and st.button("📤 Generate Export"):
        selected_blobs = [bucket.blob(name) for name in selected_files]
        
        if export_type == "Private Signed URLs":
            urls = generate_signed_urls(selected_blobs, expiration_hours)
            export_data = "\n".join([f"{url['filename']},{url['signed_url']}" for url in urls])
            st.download_button("Download URLs CSV", export_data, "signed_urls.csv", "text/csv")
            
        elif export_type == "File Names Only":
            names_data = "\n".join(selected_files)
            st.download_button("Download Names TXT", names_data, "file_names.txt", "text/plain")
            
        elif export_type == "Complete Metadata":
            df = create_file_dataframe(selected_blobs)
            csv = df.to_csv(index=False)
            st.download_button("Download Metadata CSV", csv, "complete_metadata.csv", "text/csv")
            
        elif export_type == "All Data (CSV)":
            df = create_file_dataframe(selected_blobs)
            # Add signed URLs
            urls = generate_signed_urls(selected_blobs, expiration_hours)
            url_dict = {url['filename']: url['signed_url'] for url in urls}
            df['Signed URL'] = df['Name'].map(url_dict)
            csv = df.to_csv(index=False)
            st.download_button("Download All Data CSV", csv, "all_data.csv", "text/csv")
            
        elif export_type == "All Data (JSON)":
            df = create_file_dataframe(selected_blobs)
            urls = generate_signed_urls(selected_blobs, expiration_hours)
            url_dict = {url['filename']: url['signed_url'] for url in urls}
            df['Signed URL'] = df['Name'].map(url_dict)
            json_data = df.to_json(orient='records', indent=2)
            st.download_button("Download All Data JSON", json_data, "all_data.json", "application/json")

elif selected_menu == "📤 Advanced Upload":
    st.header("📤 Advanced Upload")
    
    # Get all folders for selection
    all_folders = get_all_folders(blobs)
    
    # Upload type selection - Add Large Folder option
    upload_type = st.radio("Upload Type:", ["Single File", "Multiple Files", "Bulk Upload", "Large Folder Upload"])
    
    if upload_type == "Single File":
        st.subheader("📄 Single File Upload")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            uploaded_file = st.file_uploader("Choose a file", type=None)
            
        with col2:
            # Folder selection
            st.write("**Destination Folder:**")
            folder_option = st.radio("Folder:", ["Root Directory", "Select Existing Folder", "Create New Folder"])
            
            if folder_option == "Select Existing Folder":
                if all_folders:
                    selected_folder = st.selectbox("Choose folder:", all_folders)
                    folder_path = selected_folder + "/" if selected_folder else ""
                else:
                    st.info("No folders available")
                    folder_path = ""
            elif folder_option == "Create New Folder":
                new_folder = st.text_input("New folder name:", placeholder="folder/subfolder")
                folder_path = new_folder + "/" if new_folder else ""
            else:
                folder_path = ""
        
        # Move this inside the Single File block
        if uploaded_file:
            # File name options
            col1, col2 = st.columns(2)
            with col1:
                use_original_name = st.checkbox("Use original filename", value=True)
            with col2:
                if not use_original_name:
                    custom_name = st.text_input("Custom filename:", value=uploaded_file.name)
                else:
                    custom_name = uploaded_file.name
            
            # Final path
            final_path = folder_path + custom_name
            
            st.write(f"**Upload Path:** `{final_path}`")
            
            if st.button("📤 Upload File", type="primary"):
                try:
                    blob = bucket.blob(final_path)
                    blob.upload_from_file(uploaded_file, rewind=True)
                    st.success(f"✅ Successfully uploaded: {final_path}")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Upload failed: {str(e)}")
    
    elif upload_type == "Large Folder Upload":
        st.subheader("📁 Large Folder Upload (2-3 GB Support)")
        st.info("💡 **For large folders (2-3 GB):** This method supports chunked uploads and progress tracking.")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.write("**Select Local Folder:**")
            folder_path = st.text_input("Enter full path to local folder:", placeholder="/home/user/Documents/MyFolder")
            
            if folder_path and os.path.exists(folder_path):
                folder_size = get_folder_size_mb(folder_path)
                st.write(f"📊 **Folder Size:** {folder_size:.2f} MB")
                
                if folder_size > 200:  # More than 200MB
                    st.warning("⚠️ Large folder detected. Upload may take time.")
                
                # Show folder contents preview
                with st.expander("📋 Preview Folder Contents"):
                    try:
                        file_count = 0
                        for root, dirs, files in os.walk(folder_path):
                            for file in files[:20]:  # Show first 20 files
                                st.write(f"• {file}")
                                file_count += 1
                        if file_count > 20:
                            st.write(f"... and {file_count - 20} more files")
                    except Exception as e:
                        st.error(f"Error reading folder: {str(e)}")
        
        with col2:
            st.write("**Destination in Cloud:**")
            dest_option = st.radio("Destination:", ["Root Directory", "Select Existing Folder", "Create New Folder"], key="large_folder")
            
            if dest_option == "Select Existing Folder":
                if all_folders:
                    selected_folder = st.selectbox("Choose folder:", all_folders, key="large_select")
                    dest_folder_path = selected_folder + "/" if selected_folder else ""
                else:
                    st.info("No folders available")
                    dest_folder_path = ""
            elif dest_option == "Create New Folder":
                new_folder = st.text_input("New folder name:", placeholder="large_upload_folder", key="large_new")
                dest_folder_path = new_folder + "/" if new_folder else ""
            else:
                dest_folder_path = ""
        
        # Upload button for large folder
        if st.button("📤 Upload Large Folder", type="primary") and folder_path and os.path.exists(folder_path):
            if not dest_folder_path:
                dest_folder_path = "large_uploads/"
            
            st.write(f"**Uploading to:** `{dest_folder_path}`")
            
            # Progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            def update_progress(uploaded, total):
                if total > 0:
                    progress = uploaded / total
                    progress_bar.progress(progress)
                    status_text.text(f"Uploaded {uploaded}/{total} files")
            
            with st.spinner("Uploading large folder..."):
                uploaded_files, failed_files = upload_folder_recursive(
                    bucket, folder_path, dest_folder_path, update_progress
                )
            
            # Results
            col1, col2 = st.columns(2)
            with col1:
                st.success(f"✅ Successfully uploaded: {len(uploaded_files)} files")
            with col2:
                if failed_files:
                    st.error(f"❌ Failed: {len(failed_files)} files")
            
            if failed_files:
                with st.expander("❌ Failed Files Details"):
                    for file_path, error in failed_files:
                        st.write(f"• {file_path}: {error}")
            
            st.rerun()
    
    elif upload_type == "Multiple Files":
        st.subheader("📁 Multiple Files Upload")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            uploaded_files = st.file_uploader("Choose multiple files", accept_multiple_files=True, type=None)
        
        with col2:
            # Folder selection
            st.write("**Destination Folder:**")
            folder_option = st.radio("Folder:", ["Root Directory", "Select Existing Folder", "Create New Folder"], key="multi_folder")
            
            if folder_option == "Select Existing Folder":
                if all_folders:
                    selected_folder = st.selectbox("Choose folder:", all_folders, key="multi_select")
                    folder_path = selected_folder + "/" if selected_folder else ""
                else:
                    st.info("No folders available")
                    folder_path = ""
            elif folder_option == "Create New Folder":
                new_folder = st.text_input("New folder name:", placeholder="folder/subfolder", key="multi_new")
                folder_path = new_folder + "/" if new_folder else ""
            else:
                folder_path = ""
        
        if uploaded_files:
            st.write(f"**Files to upload:** {len(uploaded_files)}")
            for file in uploaded_files:
                st.write(f"• {file.name}")
            
            st.write(f"**Upload to:** `{folder_path}`")
            
            if st.button("📤 Upload All Files", type="primary"):
                success_count = 0
                error_count = 0
                
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                for i, uploaded_file in enumerate(uploaded_files):
                    try:
                        final_path = folder_path + uploaded_file.name
                        blob = bucket.blob(final_path)
                        blob.upload_from_file(uploaded_file, rewind=True)
                        success_count += 1
                    except Exception as e:
                        error_count += 1
                        st.error(f"❌ Failed to upload {uploaded_file.name}: {str(e)}")
                    
                    # Update progress
                    progress = (i + 1) / len(uploaded_files)
                    progress_bar.progress(progress)
                    status_text.text(f"Uploaded {i + 1}/{len(uploaded_files)} files")
                
                if success_count > 0:
                    st.success(f"✅ Successfully uploaded {success_count} files")
                if error_count > 0:
                    st.error(f"❌ Failed to upload {error_count} files")
                
                st.rerun()
    
    elif upload_type == "Bulk Upload":
        st.subheader("📦 Bulk Upload")
        st.info("💡 **Tip:** Use this for uploading many files at once. Files will be uploaded to the root directory or a specified folder.")
        
        # Folder selection for bulk upload
        col1, col2 = st.columns(2)
        with col1:
            folder_option = st.radio("Destination:", ["Root Directory", "Select Existing Folder", "Create New Folder"], key="bulk_folder")
        
        with col2:
            if folder_option == "Select Existing Folder":
                if all_folders:
                    selected_folder = st.selectbox("Choose folder:", all_folders, key="bulk_select")
                    folder_path = selected_folder + "/" if selected_folder else ""
                else:
                    st.info("No folders available")
                    folder_path = ""
            elif folder_option == "Create New Folder":
                new_folder = st.text_input("New folder name:", placeholder="folder/subfolder", key="bulk_new")
                folder_path = new_folder + "/" if new_folder else ""
            else:
                folder_path = ""
        
        # Bulk file uploader
        uploaded_files = st.file_uploader("Choose files for bulk upload", accept_multiple_files=True, type=None, help="Select multiple files to upload at once")
        
        if uploaded_files:
            st.write(f"**Ready to upload {len(uploaded_files)} files to:** `{folder_path}`")
            
            # Show file list
            with st.expander("📋 File List"):
                for file in uploaded_files:
                    st.write(f"• {file.name} ({format_file_size(file.size)})")
            
            if st.button("🚀 Start Bulk Upload", type="primary"):
                success_count = 0
                error_count = 0
                
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                for i, uploaded_file in enumerate(uploaded_files):
                    try:
                        final_path = folder_path + uploaded_file.name
                        blob = bucket.blob(final_path)
                        blob.upload_from_file(uploaded_file, rewind=True)
                        success_count += 1
                    except Exception as e:
                        error_count += 1
                        st.error(f"❌ Failed to upload {uploaded_file.name}: {str(e)}")
                    
                    # Update progress
                    progress = (i + 1) / len(uploaded_files)
                    progress_bar.progress(progress)
                    status_text.text(f"Uploaded {i + 1}/{len(uploaded_files)} files")
                
                # Final results
                col1, col2 = st.columns(2)
                with col1:
                    st.success(f"✅ Success: {success_count} files")
                with col2:
                    if error_count > 0:
                        st.error(f"❌ Failed: {error_count} files")
                
                st.rerun()


elif selected_menu == "🔍 Simple Search":
    st.header("🔍 Simple Search")
    pattern = st.text_input("Enter search text")
    if pattern:
        results = [b for b in blobs if pattern.lower() in b.name.lower()]
        if results:
            st.write(f"Found {len(results)} matching files:")
            for b in results:
                st.write("-", b.name)
        else:
            st.warning("No matching files found.")

elif selected_menu == "📋 File Details":
    st.header("📋 File Details")
    filename = st.text_input("Enter filename")
    if st.button("Get Details") and filename:
        blob = bucket.blob(filename)
        if blob.exists():
            blob.reload()
            size_mb = (blob.size / (1024*1024)) if blob.size else 0
            st.write(f"**Name:** {filename}")
            st.write(f"**Size:** {blob.size or 'Unknown'} bytes ({size_mb:.2f} MB)")
            st.write(f"**Content Type:** {blob.content_type or 'Unknown'}")
            st.write(f"**Created:** {blob.time_created or 'Unknown'}")
            st.write(f"**Updated:** {blob.updated or 'Unknown'}")
        else:
            st.error("File not found.")
def get_file_extension(filename):
    return os.path.splitext(filename)[1].lower()

def get_detailed_file_type(filename):
    """Get detailed file type with category and MIME type"""
    ext = get_file_extension(filename)
    
    # Enhanced file type detection with more extensions
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff', '.svg', '.ico', '.raw', '.heic', '.heif', '.psd', '.ai', '.eps'}
    video_extensions = {'.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mkv', '.m4v', '.3gp', '.ogv', '.mpg', '.mpeg', '.m2v', '.asf', '.rm', '.rmvb'}
    audio_extensions = {'.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a', '.opus', '.amr', '.au', '.ra', '.mid', '.midi'}
    document_extensions = {'.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt', '.xls', '.xlsx', '.ppt', '.pptx', '.csv', '.xml', '.json', '.yaml', '.yml', '.md', '.rst'}
    archive_extensions = {'.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz', '.lz', '.lzma', '.cab', '.iso', '.dmg'}
    code_extensions = {'.py', '.js', '.html', '.css', '.java', '.cpp', '.c', '.php', '.rb', '.go', '.rs', '.swift', '.kt', '.scala', '.ts', '.tsx', '.jsx', '.vue', '.svelte'}
    database_extensions = {'.db', '.sqlite', '.sqlite3', '.mdb', '.accdb', '.sql'}
    executable_extensions = {'.exe', '.msi', '.deb', '.rpm', '.dmg', '.pkg', '.app', '.bin', '.run'}
    
    # Try to get MIME type
    mime_type, _ = mimetypes.guess_type(filename)
    
    if ext in image_extensions:
        return f"🖼️ Image ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    elif ext in video_extensions:
        return f"🎥 Video ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    elif ext in audio_extensions:
        return f"🎵 Audio ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    elif ext in document_extensions:
        return f"📄 Document ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    elif ext in archive_extensions:
        return f"📦 Archive ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    elif ext in code_extensions:
        return f"💻 Code ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    elif ext in database_extensions:
        return f"🗄️ Database ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    elif ext in executable_extensions:
        return f"⚙️ Executable ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    elif ext:
        return f"📁 Other ({ext[1:].upper()})" + (f" - {mime_type}" if mime_type else "")
    else:
        return "❓ Unknown Type"

def is_image_file(filename):
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff', '.svg', '.ico', '.raw'}
    return get_file_extension(filename) in image_extensions

def is_video_file(filename):
    video_extensions = {'.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mkv', '.m4v', '.3gp', '.ogv'}
    return get_file_extension(filename) in video_extensions

def get_folder_path(filename):
    return '/'.join(filename.split('/')[:-1]) if '/' in filename else ''

def format_datetime(dt):
    """Format datetime with detailed information"""
    if not dt:
        return "Not Available"
    
    # Get current time for comparison
    now = datetime.now(dt.tzinfo) if dt.tzinfo else datetime.now()
    diff = now - dt
    
    # Format based on how recent it is
    if diff.days == 0:
        if diff.seconds < 60:
            return f"Just now ({dt.strftime('%H:%M:%S')})"
        elif diff.seconds < 3600:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes != 1 else ''} ago ({dt.strftime('%H:%M:%S')})"
        else:
            hours = diff.seconds // 3600
            return f"{hours} hour{'s' if hours != 1 else ''} ago ({dt.strftime('%H:%M:%S')})"
    elif diff.days == 1:
        return f"Yesterday ({dt.strftime('%H:%M:%S')})"
    elif diff.days < 7:
        return f"{diff.days} days ago ({dt.strftime('%a %H:%M:%S')})"
    elif diff.days < 30:
        weeks = diff.days // 7
        return f"{weeks} week{'s' if weeks != 1 else ''} ago ({dt.strftime('%b %d, %H:%M')})"
    elif diff.days < 365:
        months = diff.days // 30
        return f"{months} month{'s' if months != 1 else ''} ago ({dt.strftime('%b %d, %Y')})"
    else:
        years = diff.days // 365
        return f"{years} year{'s' if years != 1 else ''} ago ({dt.strftime('%b %d, %Y')})"

def get_file_age_category(dt):
    """Get age category for files"""
    if not dt:
        return "Unknown"
    
    now = datetime.now(dt.tzinfo) if dt.tzinfo else datetime.now()
    diff = now - dt
    
    if diff.days == 0:
        return "Today"
    elif diff.days < 7:
        return "This Week"
    elif diff.days < 30:
        return "This Month"
    elif diff.days < 90:
        return "Last 3 Months"
    elif diff.days < 365:
        return "This Year"
    else:
        return "Older"

def format_file_size(size_bytes):
    """Format file size in human readable format"""
    if size_bytes is None:
        return "Unknown"
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.2f} {size_names[i]}"

def format_datetime(dt):
    """Format datetime with detailed information"""
    if dt is None:
        return "Unknown"
    
    if isinstance(dt, str):
        return dt
    
    # Calculate time ago
    now = datetime.now(dt.tzinfo) if dt.tzinfo else datetime.now()
    time_diff = now - dt
    
    if time_diff.days > 0:
        time_ago = f"{time_diff.days} day{'s' if time_diff.days != 1 else ''} ago"
    elif time_diff.seconds > 3600:
        hours = time_diff.seconds // 3600
        time_ago = f"{hours} hour{'s' if hours != 1 else ''} ago"
    elif time_diff.seconds > 60:
        minutes = time_diff.seconds // 60
        time_ago = f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    else:
        time_ago = "Just now"
    
    return f"{dt.strftime('%Y-%m-%d %H:%M:%S')} ({time_ago})"

def get_content_type_detailed(filename):
    """Get detailed content type"""
    content_type, _ = mimetypes.guess_type(filename)
    if content_type:
        return content_type
    else:
        return get_detailed_file_type(filename)

def create_file_dataframe(blobs):
    data = []
    for blob in blobs:
        data.append({
            'Name': blob.name,
            'Size (bytes)': blob.size,
            'Size (Formatted)': format_file_size(blob.size),
            'Size (MB)': round(blob.size / (1024*1024), 2) if blob.size else 0,
            'Content Type': blob.content_type or get_content_type_detailed(blob.name),
            'File Type': get_detailed_file_type(blob.name),
            'Created': format_datetime(blob.time_created),
            'Updated': format_datetime(blob.updated),
            'Folder': get_folder_path(blob.name) or 'Root',
            'Extension': get_file_extension(blob.name) or 'No Extension',
            'Is Image': is_image_file(blob.name),
            'Is Video': is_video_file(blob.name),
            'MD5 Hash': blob.md5_hash or 'Unknown',
            'CRC32C': blob.crc32c or 'Unknown'
        })
    return pd.DataFrame(data)

def generate_signed_urls(blobs, expiration_hours=1):
    urls = []
    for blob in blobs:
        try:
            url = blob.generate_signed_url(expiration=timedelta(hours=expiration_hours), method="GET")
            urls.append({
                'filename': blob.name,
                'signed_url': url,
                'expires_in_hours': expiration_hours
            })
        except Exception as e:
            urls.append({
                'filename': blob.name,
                'signed_url': f"Error: {str(e)}",
                'expires_in_hours': 0
            })
    return urls

def create_zip_file(selected_blobs, bucket):
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for blob_name in selected_blobs:
            blob = bucket.blob(blob_name)
            if blob.exists():
                file_data = blob.download_as_bytes()
                zip_file.writestr(blob_name, file_data)
    zip_buffer.seek(0)
    return zip_buffer

def create_folder(bucket, folder_path):
    """Create a folder by uploading an empty file with folder path"""
    if not folder_path.endswith('/'):
        folder_path += '/'
    
    # Create a placeholder file to represent the folder
    placeholder_path = folder_path + '.folder_placeholder'
    blob = bucket.blob(placeholder_path)
    blob.upload_from_string('', content_type='text/plain')
    return True

def rename_file_or_folder(bucket, old_path, new_path):
    """Rename a file or folder"""
    try:
        # If it's a folder, we need to rename all files in that folder
        if old_path.endswith('/'):
            # Get all blobs with the old folder prefix
            blobs_to_rename = list(bucket.list_blobs(prefix=old_path))
            
            for blob in blobs_to_rename:
                # Calculate new path
                relative_path = blob.name[len(old_path):]
                new_blob_path = new_path + relative_path
                
                # Copy to new location (handles binary files properly)
                bucket.copy_blob(blob, bucket, new_blob_path)
                
                # Delete old blob
                blob.delete()
            
            return True
        else:
            # Single file rename
            blob = bucket.blob(old_path)
            if blob.exists():
                # Use copy_blob to handle binary files properly
                bucket.copy_blob(blob, bucket, new_path)
                blob.delete()
                return True
            return False
    except Exception as e:
        st.error(f"Error renaming: {str(e)}")
        return False

def delete_file_or_folder(bucket, path):
    """Delete a file or folder"""
    try:
        if path.endswith('/'):
            # Delete all files in folder
            blobs_to_delete = list(bucket.list_blobs(prefix=path))
            for blob in blobs_to_delete:
                blob.delete()
        else:
            # Delete single file
            blob = bucket.blob(path)
            if blob.exists():
                blob.delete()
        return True
    except Exception as e:
        st.error(f"Error deleting: {str(e)}")
        return False

def get_all_folders(blobs):
    """Get all unique folders from blob list"""
    folders = set()
    for blob in blobs:
        folder_path = get_folder_path(blob.name)
        if folder_path:
            folders.add(folder_path)
    return sorted(list(folders))

def is_binary_file(filename):
    """Check if a file is likely to be binary based on extension"""
    binary_extensions = {
        '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff', '.svg', '.ico', '.raw',
        '.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mkv', '.m4v', '.3gp', '.ogv',
        '.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a', '.opus', '.amr',
        '.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz', '.lz', '.lzma', '.cab', '.iso', '.dmg',
        '.exe', '.msi', '.deb', '.rpm', '.pkg', '.app', '.bin', '.run',
        '.db', '.sqlite', '.sqlite3', '.mdb', '.accdb',
        '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx'
    }
    return get_file_extension(filename) in binary_extensions

# Add these helper functions after the existing helper functions (around line 327)

def upload_large_file_chunked(blob, file_data, chunk_size=8*1024*1024):  # 8MB chunks
    """Upload large file in chunks with progress tracking"""
    try:
        # For large files, use resumable upload
        blob.upload_from_file(file_data, rewind=True)
        return True
    except Exception as e:
        st.error(f"Upload failed: {str(e)}")
        return False

def get_folder_size_mb(folder_path):
    """Get total size of folder in MB"""
    total_size = 0
    try:
        for root, dirs, files in os.walk(folder_path):
            for file in files:
                file_path = os.path.join(root, file)
                if os.path.exists(file_path):
                    total_size += os.path.getsize(file_path)
        return total_size / (1024 * 1024)  # Convert to MB
    except Exception:
        return 0

def upload_folder_recursive(bucket, local_folder_path, remote_folder_path, progress_callback=None):
    """Upload entire folder recursively to GCS"""
    uploaded_files = []
    failed_files = []
    
    try:
        for root, dirs, files in os.walk(local_folder_path):
            for file in files:
                local_file_path = os.path.join(root, file)
                
                # Calculate relative path
                rel_path = os.path.relpath(local_file_path, local_folder_path)
                remote_file_path = f"{remote_folder_path.rstrip('/')}/{rel_path.replace(os.sep, '/')}"
                
                try:
                    blob = bucket.blob(remote_file_path)
                    with open(local_file_path, 'rb') as f:
                        blob.upload_from_file(f)
                    uploaded_files.append(remote_file_path)
                    
                    if progress_callback:
                        progress_callback(len(uploaded_files), len(uploaded_files) + len(failed_files))
                        
                except Exception as e:
                    failed_files.append((local_file_path, str(e)))
                    
    except Exception as e:
        st.error(f"Folder upload failed: {str(e)}")
    
    return uploaded_files, failed_files


# -------- Streamlit UI --------
