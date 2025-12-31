/**
 * Free Voice Service using Browser Web Speech API
 * Uses SpeechRecognition for STT and speechSynthesis for TTS
 * No API keys or paid services required!
 */

export class WebSpeechService {
  constructor() {
    this.recognition = null;
    this.synthesis = window.speechSynthesis;
    this.isSupported = this.checkSupport();
    this.initializeRecognition();
  }

  /**
   * Check if Web Speech API is supported
   */
  checkSupport() {
    const hasRecognition = 'SpeechRecognition' in window || 'webkitSpeechRecognition' in window;
    const hasSynthesis = 'speechSynthesis' in window;
    return hasRecognition && hasSynthesis;
  }

  /**
   * Initialize SpeechRecognition
   */
  initializeRecognition() {
    if (!this.isSupported) return;

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    this.recognition = new SpeechRecognition();
    
    // Configuration
    this.recognition.continuous = true; // Keep listening until stopped
    this.recognition.interimResults = true; // Show interim results
    this.recognition.lang = 'en-US'; // Language
    
    return this.recognition;
  }

  /**
   * Start speech recognition
   * @param {Function} onResult - Callback for results (interim and final)
   * @param {Function} onError - Callback for errors
   * @param {Function} onEnd - Callback when recognition ends
   */
  startListening(onResult, onError, onEnd) {
    if (!this.isSupported) {
      onError(new Error('Web Speech API is not supported in this browser. Please use Chrome or Edge.'));
      return;
    }

    if (!this.recognition) {
      this.initializeRecognition();
    }

    // Clear previous handlers
    this.recognition.onresult = null;
    this.recognition.onerror = null;
    this.recognition.onend = null;

    // Set up handlers
    this.recognition.onresult = (event) => {
      let interimTranscript = '';
      let finalTranscript = '';

      for (let i = event.resultIndex; i < event.results.length; i++) {
        const transcript = event.results[i][0].transcript;
        if (event.results[i].isFinal) {
          finalTranscript += transcript + ' ';
        } else {
          interimTranscript += transcript;
        }
      }

      onResult({
        interim: interimTranscript,
        final: finalTranscript.trim()
      });
    };

    this.recognition.onerror = (event) => {
      let errorMessage = 'Speech recognition error';
      
      switch (event.error) {
        case 'no-speech':
          errorMessage = 'No speech detected. Please try again.';
          break;
        case 'audio-capture':
          errorMessage = 'No microphone found. Please check your microphone.';
          break;
        case 'not-allowed':
          errorMessage = 'Microphone permission denied. Please allow microphone access.';
          break;
        case 'network':
          errorMessage = 'Network error. Please check your connection.';
          break;
        default:
          errorMessage = `Recognition error: ${event.error}`;
      }
      
      onError(new Error(errorMessage));
    };

    this.recognition.onend = () => {
      onEnd();
    };

    // Start recognition
    try {
      this.recognition.start();
    } catch (error) {
      onError(new Error('Failed to start recognition: ' + error.message));
    }
  }

  /**
   * Stop speech recognition
   */
  stopListening() {
    if (this.recognition) {
      this.recognition.stop();
    }
  }

  /**
   * Check if currently listening
   */
  isListening() {
    return this.recognition && this.recognition.state === 'listening';
  }

  /**
   * Speak text using browser TTS
   * @param {string} text - Text to speak
   * @param {Object} options - Speech options (rate, pitch, volume, voice)
   */
  speak(text, options = {}) {
    if (!this.isSupported) {
      console.warn('Speech synthesis not supported');
      return null;
    }

    // Cancel any ongoing speech
    this.synthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    
    // Set options
    utterance.rate = options.rate || 1.0; // 0.1 to 10
    utterance.pitch = options.pitch || 1.0; // 0 to 2
    utterance.volume = options.volume || 1.0; // 0 to 1
    utterance.lang = options.lang || 'en-US';

    // Try to use a natural-sounding voice
    const voices = this.synthesis.getVoices();
    const preferredVoices = voices.filter(v => 
      v.lang.startsWith('en') && 
      (v.name.includes('Natural') || v.name.includes('Neural') || v.name.includes('Google'))
    );
    
    if (preferredVoices.length > 0) {
      utterance.voice = preferredVoices[0];
    } else if (voices.length > 0) {
      // Fallback to first English voice
      const englishVoices = voices.filter(v => v.lang.startsWith('en'));
      utterance.voice = englishVoices[0] || voices[0];
    }

    // Speak
    this.synthesis.speak(utterance);

    return utterance;
  }

  /**
   * Stop speaking
   */
  stopSpeaking() {
    this.synthesis.cancel();
  }

  /**
   * Check if currently speaking
   */
  isSpeaking() {
    return this.synthesis.speaking;
  }

  /**
   * Get available voices
   */
  getVoices() {
    return this.synthesis.getVoices();
  }
}

// Export singleton instance
export default new WebSpeechService();
