import os
import http.server
import socketserver
import threading
from urllib.parse import quote
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class FileServer:
    def __init__(self, port=8000, directory="downloads"):
        self.port = port
        self.directory = directory
        self.server = None
        self.server_thread = None
        
    def start(self):
        """Start the file server in a separate thread"""
        if self.server_thread and self.server_thread.is_alive():
            logger.info("File server is already running")
            return
            
        # Ensure the downloads directory exists
        os.makedirs(self.directory, exist_ok=True)
        
        # Store the current directory to restore later
        original_dir = os.getcwd()
        
        try:
            # Change to the downloads directory
            os.chdir(self.directory)
            
            # Create a custom handler that sets proper headers for video files
            handler = self._create_handler()
            
            # Create the server
            self.server = socketserver.TCPServer(("", self.port), handler)
            
            # Start the server in a separate thread
            self.server_thread = threading.Thread(target=self.server.serve_forever)
            self.server_thread.daemon = True
            self.server_thread.start()
            
            logger.info(f"File server started on port {self.port}")
        finally:
            # Restore the original directory
            os.chdir(original_dir)
        
    def stop(self):
        """Stop the file server"""
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            logger.info("File server stopped")
            
    def _create_handler(self):
        """Create a custom request handler"""
        class CustomHandler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory=".", **kwargs)
                
            def end_headers(self):
                # Set headers to allow cross-origin requests
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
                self.send_header('Access-Control-Allow-Headers', 'X-Requested-With, Content-Type')
                
                # Set content type for video files
                if self.path.endswith('.mp4'):
                    self.send_header('Content-Type', 'video/mp4')
                    
                super().end_headers()
                
            def do_OPTIONS(self):
                self.send_response(200)
                self.end_headers()
                
        return CustomHandler
        
    def get_download_url(self, filename):
        """Get a download URL for a file"""
        # Get the server's public IP or use localhost
        # In a production environment, you would use your actual domain/IP
        server_url = f"http://localhost:{self.port}"
        
        # URL encode the filename
        encoded_filename = quote(filename)
        
        return f"{server_url}/{encoded_filename}"

# Create a global file server instance
file_server = FileServer()