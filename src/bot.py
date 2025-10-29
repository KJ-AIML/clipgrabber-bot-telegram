from telegram.ext import Application, CommandHandler, MessageHandler, filters
import re
import os
from urllib.parse import urlparse

from config import settings
from yt_dl import download_video_from_youtube
from file_server import file_server

# Telegram bot Configuration

#help
async def help(update, context):
    await update.message.reply_text("""
    /start - Start the bot
    /help - Show this help message
    
    Simply send a YouTube video link and I'll download it for you!
    
    Supported formats:
    - youtube.com/watch?v=...
    - youtu.be/...
    - youtube.com/shorts/...
    
    Videos will be downloaded in full resolution MP4 format.
    """)

#start
async def start(update, context):
    await update.message.reply_text(f"Hello! I am {settings.APP_NAME}")

async def handle_message(update, context):
    user_message = update.message
    message_text = user_message.text

    print(f"Message Data: {user_message}")

    # Check if the message contains a YouTube URL
    youtube_urls = extract_youtube_urls(message_text)
    
    if youtube_urls:
        # Process the first YouTube URL found
        youtube_url = youtube_urls[0]
        
        # Send a message that we're processing the video
        processing_message = await update.message.reply_text("📥 Downloading video... This may take a moment.")
        
        # Download the video with compression enabled for large files
        video_path = download_video_from_youtube(youtube_url, compress_if_large=True)
        
        if video_path and os.path.exists(video_path):
            # Check file size
            file_size_mb = os.path.getsize(video_path) / (1024 * 1024)  # Convert to MB
            
            try:
                # Send the video back to the user
                with open(video_path, 'rb') as video_file:
                    await update.message.reply_video(
                        video=video_file,
                        caption=f"Here's your downloaded video! 🎬\nSize: {file_size_mb:.2f} MB"
                    )
                
                # Delete the processing message
                await processing_message.delete()
            except Exception as e:
                print(f"Error sending video: {e}")
                
                # If the file is too large, provide an alternative download method
                if file_size_mb > 50:
                    # Get the filename from the path
                    filename = os.path.basename(video_path)
                    
                    # Get a download URL from the file server
                    download_url = file_server.get_download_url(filename)
                    
                    await processing_message.edit_text(
                        f"⚠️ The video is too large ({file_size_mb:.2f} MB) for Telegram's 50MB limit.\n\n"
                        f"The video has been downloaded and will be available for 24 hours.\n"
                        f"You can download it directly from our server using this link:\n\n"
                        f"[Download Video]({download_url})\n\n"
                        f"Note: This is a temporary link and will expire after 24 hours.",
                        parse_mode='Markdown'
                    )
                else:
                    await processing_message.edit_text("❌ Error sending the video. Please try again later.")
        else:
            await processing_message.edit_text("❌ Failed to download the video. Please check the URL and try again.")
    else:
        # Not a YouTube URL, just echo the message or handle differently
        await update.message.reply_text("Please send a YouTube video link to download.")

def extract_youtube_urls(text):
    """
    Extract YouTube URLs from text.
    Returns a list of YouTube URLs found in the text.
    """
    # Regular expression to match YouTube URLs
    youtube_regex = r'(https?://)?(www\.)?(youtube\.com/(watch\?v=|embed/|v/)|youtu\.be/|youtube\.com/shorts/)([a-zA-Z0-9_-]{11})'
    
    # Find all matches
    matches = re.findall(youtube_regex, text)
    
    # Reconstruct the URLs
    urls = []
    for match in matches:
        protocol = match[0] or "https://"
        domain = match[1] or ""
        path = match[2]
        video_id = match[4]
        
        if "youtu.be" in path:
            url = f"{protocol}youtu.be/{video_id}"
        elif "shorts" in path:
            url = f"{protocol}www.youtube.com/shorts/{video_id}"
        else:
            url = f"{protocol}www.youtube.com/watch?v={video_id}"
        
        urls.append(url)
    
    return urls

def telegram_bot():
    # Start the file server
    file_server.start()
    
    app = Application.builder().token(settings.TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    try:
        app.run_polling()
    finally:
        # Stop the file server when the bot stops
        file_server.stop()