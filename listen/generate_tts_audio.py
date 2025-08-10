#!/usr/bin/env python3
"""
Text-to-Speech Generator
Generates audio files from text content for testing the audio-to-text converter.
"""

import pyttsx3
import os
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def generate_tts_audio(text, filename="test_audio.wav", voice_rate=200, voice_volume=0.9):
    """
    Generate TTS audio file from text
    
    Args:
        text (str): Text to convert to speech
        filename (str): Output filename
        voice_rate (int): Speech rate (words per minute)
        voice_volume (float): Voice volume (0.0 to 1.0)
    """
    try:
        # Initialize TTS engine
        engine = pyttsx3.init()
        
        # Configure voice properties
        engine.setProperty('rate', voice_rate)
        engine.setProperty('volume', voice_volume)
        
        # Get available voices
        voices = engine.getProperty('voices')
        if voices:
            # Use first available voice
            engine.setProperty('voice', voices[0].id)
            logger.info(f"Using voice: {voices[0].name}")
        
        # Generate audio file
        output_path = Path(filename)
        logger.info(f"Generating audio: {output_path.name}")
        logger.info(f"Text: {text[:100]}...")
        
        engine.save_to_file(text, str(output_path))
        engine.runAndWait()
        
        logger.info(f"Audio file saved: {output_path.absolute()}")
        return True
        
    except Exception as e:
        logger.error(f"Error generating TTS audio: {e}")
        return False

def main():
    """Main function with sample texts for testing"""
    
    # Sample texts for testing
    test_texts = [
        "Hello, this is a test of the speech recognition system. The quick brown fox jumps over the lazy dog.",
        "This is another test sentence with numbers like one, two, three, and dates like January 1st, 2024.",
        "Testing different punctuation marks! How are you? I'm fine, thank you. Let's see... will this work correctly?"
    ]
    
    logger.info("Generating TTS audio files for testing...")
    
    for i, text in enumerate(test_texts, 1):
        filename = f"test_audio_{i}.wav"
        success = generate_tts_audio(text, filename)
        if success:
            logger.info(f"✓ Generated: {filename}")
        else:
            logger.error(f"✗ Failed to generate: {filename}")
    
    # Interactive mode
    print("\n" + "="*50)
    print("Interactive TTS Generator")
    print("="*50)
    print("Enter text to convert to speech (or 'quit' to exit):")
    
    while True:
        try:
            user_text = input("\nText: ").strip()
            
            if user_text.lower() in ['quit', 'exit', 'q']:
                break
                
            if not user_text:
                print("Please enter some text.")
                continue
            
            # Generate filename based on first few words
            words = user_text.split()[:3]
            safe_filename = "_".join(word.lower().replace(",", "").replace(".", "") 
                                   for word in words if word.isalnum())
            filename = f"custom_{safe_filename}.wav"
            
            success = generate_tts_audio(user_text, filename)
            if success:
                print(f"✓ Audio saved as: {filename}")
            else:
                print("✗ Failed to generate audio")
                
        except KeyboardInterrupt:
            break
        except Exception as e:
            logger.error(f"Error in interactive mode: {e}")
    
    print("\nGoodbye!")

if __name__ == "__main__":
    main()