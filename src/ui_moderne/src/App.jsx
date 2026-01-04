import { Canvas } from "@react-three/fiber";
import { useEffect, useRef, useState, useCallback } from "react";
import { Experience } from "./components/Experience";
import { TravelUI } from "./components/TravelUI";

function App() {
  const [ttsClip, setTtsClip] = useState(null);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [avatarMode, setAvatarMode] = useState(true);
  const previousUrlRef = useRef(null);
  const audioRef = useRef(null);

  useEffect(() => {
    return () => {
      if (previousUrlRef.current && previousUrlRef.current.startsWith("blob:")) {
        URL.revokeObjectURL(previousUrlRef.current);
      }
    };
  }, []);

  const handleClipReady = (clip) => {
    if (
      previousUrlRef.current &&
      previousUrlRef.current !== clip.audioUrl &&
      previousUrlRef.current.startsWith("blob:")
    ) {
      URL.revokeObjectURL(previousUrlRef.current);
    }
    previousUrlRef.current = clip.audioUrl;
    setTtsClip(clip);
    setIsSpeaking(true);
  };

  const handleStopSpeaking = useCallback(() => {
    // Stop audio playback
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.currentTime = 0;
    }
    // Clear the TTS clip to stop avatar animation
    setTtsClip(null);
    setIsSpeaking(false);
  }, []);

  const handleSpeechEnd = useCallback(() => {
    setIsSpeaking(false);
  }, []);

  return (
    <div className="layout">
      {/* CAN 2025 Branding Badge */}
      <div className="can-badge">
        🏆 CAN 2025 • Dec 21 - Jan 18
      </div>
      
      {/* App Title with CAN 2025 theme */}
      <div className="app-title">
        AI Travel Avatar
      </div>
      
      {/* 3D Canvas - Only show in avatar mode */}
      {avatarMode && (
        <div className="canvas-wrapper">
          <Canvas shadows camera={{ position: [-2, 0, 8], fov: 42 }}>
            <color attach="background" args={["#1a3d2e"]} />
            <fog attach="fog" args={["#1a3d2e", 10, 30]} />
            <Experience ttsClip={ttsClip} />
          </Canvas>
        </div>
      )}
      
      {/* UI Panel */}
      <div className={`panel-wrapper ${!avatarMode ? 'full-width' : ''}`}>
        <TravelUI 
          onClipReady={handleClipReady} 
          onStopSpeaking={handleStopSpeaking}
          onSpeechEnd={handleSpeechEnd}
          isSpeaking={isSpeaking}
          audioRef={audioRef}
          avatarMode={avatarMode}
          setAvatarMode={setAvatarMode}
        />
      </div>
    </div>
  );
}

export default App;
