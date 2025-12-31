import React, { useState, useEffect, useRef } from 'react';
import { notesAPI, todosAPI } from '../services/api';
import webSpeechService from '../services/voice';

const VoiceInterface = () => {
  const [isListening, setIsListening] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [interimTranscript, setInterimTranscript] = useState('');
  const [response, setResponse] = useState('');
  const [module, setModule] = useState('memory');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [isSupported, setIsSupported] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const finalTranscriptRef = useRef('');

  useEffect(() => {
    // Check browser support
    setIsSupported(webSpeechService.checkSupport());
    
    // Load voices (needed for Chrome)
    if (webSpeechService.isSupported) {
      // Chrome needs voices to be loaded
      const loadVoices = () => {
        const voices = webSpeechService.getVoices();
        if (voices.length === 0) {
          setTimeout(loadVoices, 100);
        }
      };
      loadVoices();
      
      // Also listen for voiceschanged event
      window.speechSynthesis.onvoiceschanged = loadVoices;
    }

    return () => {
      // Cleanup
      webSpeechService.stopListening();
      webSpeechService.stopSpeaking();
    };
  }, []);

  const handleStartListening = () => {
    if (!isSupported) {
      setError('Web Speech API is not supported in this browser. Please use Chrome, Edge, or Safari.');
      return;
    }

    setError('');
    setTranscript('');
    setInterimTranscript('');
    setResponse('');
    finalTranscriptRef.current = '';
    setIsListening(true);

    webSpeechService.startListening(
      // onResult callback
      (result) => {
        setInterimTranscript(result.interim);
        if (result.final) {
          finalTranscriptRef.current = result.final;
          setTranscript(result.final);
        }
      },
      // onError callback
      (err) => {
        setError(err.message);
        setIsListening(false);
      },
      // onEnd callback
      () => {
        setIsListening(false);
        // Process the final transcript if we have one
        if (finalTranscriptRef.current.trim()) {
          processQuery(finalTranscriptRef.current.trim());
        }
      }
    );
  };

  const handleStopListening = () => {
    webSpeechService.stopListening();
    setIsListening(false);
    
    // Process the transcript if we have one
    const finalText = finalTranscriptRef.current.trim() || transcript.trim();
    if (finalText) {
      processQuery(finalText);
    }
  };

  const processQuery = async (queryText) => {
    if (!queryText.trim()) {
      return;
    }

    setLoading(true);
    setError('');
    setTranscript(queryText);
    setInterimTranscript('');

    try {
      let result;
      
      if (module === 'memory') {
        result = await notesAPI.query(queryText);
      } else {
        result = await todosAPI.query(queryText);
      }

      const responseText = result.data.response || 'I received your query but got no response.';
      setResponse(responseText);

      // Automatically speak the response
      if (responseText && isSupported) {
        speakResponse(responseText);
      }
    } catch (err) {
      const errorMsg = err.response?.data?.detail || err.message || 'Failed to process query';
      setError(errorMsg);
      setResponse(`Error: ${errorMsg}`);
    } finally {
      setLoading(false);
    }
  };

  const speakResponse = (text) => {
    if (!isSupported) {
      setError('Text-to-speech not supported');
      return;
    }

    setIsSpeaking(true);
    
    const utterance = webSpeechService.speak(text, {
      rate: 1.0,
      pitch: 1.0,
      volume: 1.0,
      lang: 'en-US'
    });

    if (utterance) {
      utterance.onend = () => {
        setIsSpeaking(false);
      };

      utterance.onerror = (event) => {
        console.error('Speech synthesis error:', event);
        setIsSpeaking(false);
        setError('Failed to speak response');
      };
    }
  };

  const handleStopSpeaking = () => {
    webSpeechService.stopSpeaking();
    setIsSpeaking(false);
  };

  if (!isSupported) {
    return (
      <div className="voice-interface">
        <h2>Voice Interaction</h2>
        <div className="error" style={{ padding: '20px', textAlign: 'center' }}>
          <h3>⚠️ Browser Not Supported</h3>
          <p>
            Web Speech API is not supported in your browser.
          </p>
          <p>
            <strong>Please use one of these browsers:</strong>
          </p>
          <ul style={{ textAlign: 'left', display: 'inline-block', marginTop: '10px' }}>
            <li>Google Chrome (recommended)</li>
            <li>Microsoft Edge</li>
            <li>Safari (macOS/iOS)</li>
          </ul>
          <p style={{ marginTop: '20px', fontSize: '0.9em', color: '#666' }}>
            Note: Voice features require HTTPS or localhost for security reasons.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="voice-interface">
      <h2>Voice Interaction (Free - Browser Based)</h2>
      
      <div style={{ 
        marginBottom: '20px', 
        padding: '10px', 
        background: '#e8f5e9', 
        borderRadius: '8px',
        fontSize: '0.9em',
        color: '#2e7d32'
      }}>
        ✓ Using free Web Speech API - No API keys required!
      </div>
      
      <div style={{ marginBottom: '20px' }}>
        <label>Module: </label>
        <select
          value={module}
          onChange={(e) => setModule(e.target.value)}
          disabled={isListening || loading}
          style={{ padding: '8px', marginLeft: '10px', borderRadius: '8px', border: '2px solid #ddd' }}
        >
          <option value="memory">Memory (Notes)</option>
          <option value="todo">Todo (Tasks)</option>
        </select>
      </div>

      {error && <div className="error">{error}</div>}

      <div>
        {!isListening ? (
          <button
            className="voice-button"
            onClick={handleStartListening}
            disabled={loading || isSpeaking}
            title="Click to start listening"
          >
            🎤
          </button>
        ) : (
          <button
            className="voice-button recording"
            onClick={handleStopListening}
            title="Click to stop listening"
          >
            ⏹️
          </button>
        )}
      </div>

      <p style={{ marginTop: '20px', color: '#666' }}>
        {isListening ? (
          <>
            <span style={{ color: '#e74c3c', fontWeight: 'bold' }}>● Listening...</span>
            <br />
            <span style={{ fontSize: '0.9em' }}>Speak now or click to stop</span>
          </>
        ) : isSpeaking ? (
          <>
            <span style={{ color: '#667eea', fontWeight: 'bold' }}>🔊 Speaking...</span>
            <br />
            <button
              onClick={handleStopSpeaking}
              className="button button-secondary"
              style={{ marginTop: '10px', fontSize: '0.9em', padding: '6px 12px' }}
            >
              Stop Speaking
            </button>
          </>
        ) : loading ? (
          'Processing your request...'
        ) : (
          'Click the microphone to start voice interaction'
        )}
      </p>

      {loading && <div className="loading">Processing your request...</div>}

      {/* Live transcription */}
      {(interimTranscript || transcript) && (
        <div className="voice-transcript">
          <strong>You said:</strong>
          <p>
            {transcript}
            {interimTranscript && (
              <span style={{ color: '#999', fontStyle: 'italic' }}>
                {interimTranscript}
              </span>
            )}
          </p>
        </div>
      )}

      {/* Response */}
      {response && (
        <div className="voice-response">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
            <strong>Assistant:</strong>
            {!isSpeaking && (
              <button
                className="button button-secondary"
                onClick={() => speakResponse(response)}
                disabled={loading}
                style={{ fontSize: '0.9em', padding: '8px 16px' }}
              >
                🔊 Speak Again
              </button>
            )}
          </div>
          <p>{response}</p>
        </div>
      )}

      {/* Instructions */}
      <div style={{ 
        marginTop: '30px', 
        padding: '15px', 
        background: '#f8f9fa', 
        borderRadius: '8px',
        fontSize: '0.85em',
        color: '#666'
      }}>
        <strong>💡 Tips:</strong>
        <ul style={{ marginTop: '10px', paddingLeft: '20px' }}>
          <li>Speak clearly and wait for the response</li>
          <li>Click the microphone again to stop listening</li>
          <li>Responses are automatically read aloud</li>
          <li>Works best in Chrome browser</li>
          <li>Requires microphone permission</li>
        </ul>
      </div>
    </div>
  );
};

export default VoiceInterface;
