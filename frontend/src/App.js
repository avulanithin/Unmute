import React from 'react';
import WebcamPreview from './components/WebcamPreview';

function App() {
  const handleCaptureClick = () => {
    // For Phase 1, just log to the console
    console.log('Capture frame clicked');
  };

  return (
    <div style={{ fontFamily: 'system-ui, sans-serif', padding: 16 }}>
      <h1>Unmute (Prototype)</h1>
      <p>Live webcam preview is below. Click the button to simulate a capture.</p>
      <div style={{ marginBottom: 12 }}>
        <button onClick={handleCaptureClick}>Capture Frame</button>
      </div>
      <WebcamPreview />
    </div>
  );
}

export default App;
