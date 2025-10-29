import os
import yt_dlp
from pathlib import Path
import tempfile
import logging
from datetime import datetime, timedelta
import threading
import subprocess
import stat

logger = logging.getLogger(__name__)

# Dictionary to track downloaded files for cleanup
downloaded_files = {}

def cleanup_old_files():
    """Remove files older than 24 hours"""
    now = datetime.now()
    files_to_remove = []
    
    for file_path, download_time in downloaded_files.items():
        if now - download_time > timedelta(hours=24):
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    logger.info(f"Removed old file: {file_path}")
                files_to_remove.append(file_path)
            except Exception as e:
                logger.error(f"Error removing file {file_path}: {e}")
    
    # Remove from tracking dictionary
    for file_path in files_to_remove:
        downloaded_files.pop(file_path, None)

def schedule_cleanup():
    """Schedule cleanup to run every hour"""
    cleanup_old_files()
    # Schedule next cleanup
    timer = threading.Timer(3600, schedule_cleanup)  # 1 hour
    timer.daemon = True
    timer.start()

def get_file_size_mb(file_path):
    """Get file size in MB"""
    if os.path.exists(file_path):
        return os.path.getsize(file_path) / (1024 * 1024)  # Convert to MB
    return 0

def compress_video(input_path, output_path, target_size_mb=45):
    """
    Compress video to target size using ffmpeg
    Returns the path to the compressed file or None if compression fails
    """
    try:
        # Calculate bitrate based on target size and video duration
        cmd = [
            'ffprobe', '-v', 'error', '-show_entries', 'format=duration', 
            '-of', 'default=noprint_wrappers=1:nokey=1', input_path
        ]
        duration_str = subprocess.check_output(cmd).decode('utf-8').strip()
        duration = float(duration_str) if duration_str else 60.0  # Default to 60s if can't get duration
        
        # Calculate target bitrate (in kbps)
        target_bitrate = int((target_size_mb * 8 * 1024) / duration * 0.95)  # 95% to account for overhead
        
        # Compress the video
        cmd = [
            'ffmpeg', '-i', input_path, '-c:v', 'libx264', '-b:v', f'{target_bitrate}k',
            '-c:a', 'aac', '-b:a', '128k', '-preset', 'medium', '-crf', '23',
            '-y', output_path
        ]
        
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        if os.path.exists(output_path):
            logger.info(f"Successfully compressed video to: {output_path}")
            return output_path
        else:
            logger.error("Compression failed - output file not created")
            return None
            
    except Exception as e:
        logger.error(f"Error compressing video: {e}")
        return None

def download_video_from_youtube(youtube_url, output_dir="downloads", compress_if_large=True):
    """
    Downloads video from a YouTube URL in full resolution MP4 format.
    If compress_if_large is True and the video is larger than 50MB, it will be compressed.
    Returns the path to the downloaded file (original or compressed).
    """
    # Create output directory if it doesn't exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Generate a unique filename based on timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_template = os.path.join(output_dir, f"video_{timestamp}.%(ext)s")
    
    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': output_template,
        'merge_output_format': 'mp4',
        'postprocessors': [{
            'key': 'FFmpegVideoConvertor',
            'preferedformat': 'mp4',
        }],
    }
    
    downloaded_file_path = None
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info_dict = ydl.extract_info(youtube_url, download=True)
            
            # Get the actual filename after download
            video_title = info_dict.get('title', 'video').replace('/', '_').replace('\\', '_')
            expected_filename = os.path.join(output_dir, f"video_{timestamp}.mp4")
            
            # Check if the expected file exists
            if os.path.exists(expected_filename):
                downloaded_file_path = expected_filename
            else:
                # Try to find any mp4 file with our timestamp
                for file in os.listdir(output_dir):
                    if f"video_{timestamp}" in file and file.endswith(".mp4"):
                        downloaded_file_path = os.path.join(output_dir, file)
                        break
            
            if downloaded_file_path:
                # Track the file for cleanup
                downloaded_files[downloaded_file_path] = datetime.now()
                logger.info(f"Successfully downloaded video to: {downloaded_file_path}")
                
                # Check file size and compress if needed
                if compress_if_large:
                    file_size_mb = get_file_size_mb(downloaded_file_path)
                    logger.info(f"Video size: {file_size_mb:.2f} MB")
                    
                    # Telegram has a 50MB limit for videos
                    if file_size_mb > 50:
                        logger.info(f"Video is too large ({file_size_mb:.2f} MB), compressing...")
                        
                        # Create compressed filename
                        compressed_path = downloaded_file_path.replace('.mp4', '_compressed.mp4')
                        
                        # Compress the video
                        compressed_file = compress_video(downloaded_file_path, compressed_path)
                        
                        if compressed_file:
                            # Track the compressed file for cleanup
                            downloaded_files[compressed_file] = datetime.now()
                            
                            # Check if compression was successful
                            compressed_size = get_file_size_mb(compressed_file)
                            if compressed_size < 50:
                                logger.info(f"Successfully compressed video to {compressed_size:.2f} MB")
                                return compressed_file
                            else:
                                logger.warning(f"Compressed video is still too large ({compressed_size:.2f} MB)")
                                # Return the compressed file anyway, as it's smaller than the original
                                return compressed_file
                        else:
                            logger.error("Failed to compress video, returning original")
                            return downloaded_file_path
                    else:
                        return downloaded_file_path
                else:
                    return downloaded_file_path
            else:
                logger.error(f"Could not find the downloaded video file.")
                return None
                
    except Exception as e:
        logger.error(f"Error downloading video: {e}")
        return None

# Start the cleanup scheduler
schedule_cleanup()