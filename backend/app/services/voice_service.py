"""
Voice service for Speech-to-Text (STT) and Text-to-Speech (TTS).
Supports Whisper, Google STT, Google TTS, and OpenAI TTS.
"""
from openai import OpenAI
from app.config import settings
from typing import Optional, BinaryIO
import os


class VoiceService:
    """Service for voice input/output processing."""
    
    def __init__(self):
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.whisper_enabled = settings.WHISPER_ENABLED
        self.google_stt_enabled = settings.GOOGLE_STT_ENABLED
        self.google_tts_enabled = settings.GOOGLE_TTS_ENABLED
    
    def speech_to_text(self, audio_file: BinaryIO, use_whisper: bool = True) -> str:
        """
        Convert speech to text.
        Priority: Whisper if enabled, else Google STT.
        """
        if use_whisper and self.whisper_enabled:
            return self._whisper_stt(audio_file)
        elif self.google_stt_enabled:
            return self._google_stt(audio_file)
        else:
            raise Exception("No STT service available. Enable Whisper or Google STT.")
    
    def _whisper_stt(self, audio_file: BinaryIO) -> str:
        """Convert speech to text using OpenAI Whisper."""
        try:
            audio_file.seek(0)
            transcript = self.openai_client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="text"
            )
            return transcript.strip()
        except Exception as e:
            raise Exception(f"Whisper STT failed: {str(e)}")
    
    def _google_stt(self, audio_file: BinaryIO) -> str:
        """Convert speech to text using Google Speech-to-Text."""
        try:
            from google.cloud import speech
            
            if not settings.GOOGLE_APPLICATION_CREDENTIALS:
                raise Exception("Google credentials not configured")
            
            client = speech.SpeechClient()
            audio_file.seek(0)
            audio_content = audio_file.read()
            
            audio = speech.RecognitionAudio(content=audio_content)
            config = speech.RecognitionConfig(
                encoding=speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
                sample_rate_hertz=16000,
                language_code="en-US",
            )
            
            response = client.recognize(config=config, audio=audio)
            
            if response.results:
                return response.results[0].alternatives[0].transcript
            else:
                return ""
        except ImportError:
            raise Exception("Google Cloud Speech library not installed. Install with: pip install google-cloud-speech")
        except Exception as e:
            raise Exception(f"Google STT failed: {str(e)}")
    
    def text_to_speech(self, text: str, use_openai: bool = True) -> bytes:
        """
        Convert text to speech.
        Priority: OpenAI TTS if enabled, else Google TTS.
        """
        if use_openai:
            return self._openai_tts(text)
        elif self.google_tts_enabled:
            return self._google_tts(text)
        else:
            raise Exception("No TTS service available. Enable OpenAI TTS or Google TTS.")
    
    def _openai_tts(self, text: str) -> bytes:
        """Convert text to speech using OpenAI TTS."""
        try:
            response = self.openai_client.audio.speech.create(
                model="tts-1",
                voice="alloy",
                input=text
            )
            return response.content
        except Exception as e:
            raise Exception(f"OpenAI TTS failed: {str(e)}")
    
    def _google_tts(self, text: str) -> bytes:
        """Convert text to speech using Google Text-to-Speech."""
        try:
            from google.cloud import texttospeech
            
            if not settings.GOOGLE_APPLICATION_CREDENTIALS:
                raise Exception("Google credentials not configured")
            
            client = texttospeech.TextToSpeechClient()
            
            synthesis_input = texttospeech.SynthesisInput(text=text)
            voice = texttospeech.VoiceSelectionParams(
                language_code="en-US",
                ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL
            )
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3
            )
            
            response = client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config
            )
            
            return response.audio_content
        except ImportError:
            raise Exception("Google Cloud TTS library not installed. Install with: pip install google-cloud-texttospeech")
        except Exception as e:
            raise Exception(f"Google TTS failed: {str(e)}")

