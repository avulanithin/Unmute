import React from 'react';
import Webcam from 'react-webcam';

const videoConstraints = {
  width: 640,
  height: 480,
  facingMode: 'user',
};

const WebcamPreview = () => {
  return (
    <div>
      <Webcam
        audio={false}
        mirrored
        screenshotFormat="image/jpeg"
        videoConstraints={videoConstraints}
        style={{ width: 640, height: 480, background: '#000' }}
      />
    </div>
  );
};

export default WebcamPreview;
