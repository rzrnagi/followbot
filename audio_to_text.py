#!/usr/bin/env python3
"""
Audio to Text Converter with Folder Monitoring
Monitors the 'listen' folder for audio files and converts them to text using OpenAI Whisper.
"""

import os
import time
import whisper
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class AudioFileHandler(FileSystemEventHandler):
    """Handle audio file events in the monitored folder"""
    
    def __init__(self, output_dir="transcripts", model_size="base"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Load Whisper model
        logger.info(f"Loading Whisper model: {model_size}")
        self.model = whisper.load_model(model_size)
        
        # Supported audio formats
        self.supported_formats = {'.wav', '.flac', '.aiff', '.aif', '.mp3', '.m4a', '.ogg', '.wma'}
        
    def on_created(self, event):
        """Process new audio files"""
        if event.is_directory:
            return
            
        file_path = Path(event.src_path)
        if file_path.suffix.lower() in self.supported_formats:
            logger.info(f"New audio file detected: {file_path.name}")
            # Add small delay to ensure file is fully written
            time.sleep(1)
            self.convert_audio_to_text(file_path)
    
    def convert_audio_to_text(self, audio_file_path):
        """Convert audio file to text using OpenAI Whisper"""
        try:
            logger.info(f"Processing: {audio_file_path.name}")
            
            # Transcribe audio using Whisper
            result = self.model.transcribe(str(audio_file_path))
            text = result["text"].strip()
            
            # Save transcript
            output_file = self.output_dir / f"{audio_file_path.stem}_transcript.txt"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(f"Transcript for: {audio_file_path.name}\n")
                f.write(f"Generated on: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Model: {self.model.__class__.__name__}\n")
                f.write("-" * 50 + "\n\n")
                f.write(text)
            
            logger.info(f"Transcript saved: {output_file}")
            logger.info(f"Text: {text[:100]}...")
            
        except Exception as e:
            logger.error(f"Error processing {audio_file_path.name}: {e}")

def main():
    """Main function to start folder monitoring"""
    listen_folder = Path("listen")
    
    # Create listen folder if it doesn't exist
    listen_folder.mkdir(exist_ok=True)
    
    # Create event handler and observer
    event_handler = AudioFileHandler()
    observer = Observer()
    observer.schedule(event_handler, str(listen_folder), recursive=False)
    
    # Start monitoring
    observer.start()
    logger.info(f"Started monitoring folder: {listen_folder.absolute()}")
    logger.info(f"Supported formats: {', '.join(event_handler.supported_formats)}")
    logger.info("Press Ctrl+C to stop...")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Stopping folder monitoring...")
        observer.stop()
    
    observer.join()
    logger.info("Folder monitoring stopped.")

if __name__ == "__main__":
    main()