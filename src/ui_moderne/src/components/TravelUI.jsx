import React, { useEffect, useMemo, useRef, useState } from "react";
import { MapContainer, Marker, Popup, TileLayer, Polyline } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import L from "leaflet";
import locationPinIconUrl from "../assets/location-pin.svg";

const languages = [
  { code: "en", label: "English" },
  { code: "fr", label: "French" },
  { code: "ar", label: "Arabic" },
];

const coordinateIcon = new L.Icon({
  iconUrl: "https://unpkg.com/leaflet@1.9.3/dist/images/marker-icon.png",
  iconRetinaUrl: "https://unpkg.com/leaflet@1.9.3/dist/images/marker-icon-2x.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.3/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

const locationPinIcon = new L.Icon({
  iconUrl: locationPinIconUrl,
  iconSize: [40, 40],
  iconAnchor: [20, 38],
  popupAnchor: [0, -34],
});

const messengerIcon = new L.Icon({
  iconUrl:
    "https://upload.wikimedia.org/wikipedia/commons/7/7c/201408_universal.svg",
  iconSize: [24, 24],
  iconAnchor: [12, 24],
});

export function TravelUI({ 
  onClipReady, 
  onStopSpeaking, 
  onSpeechEnd, 
  isSpeaking, 
  audioRef,
  avatarMode: avatarModeProp,
  setAvatarMode: setAvatarModeProp
}) {
  // Use relative path by default to leverage Vite proxy
  const apiBaseUrl = (
    import.meta.env.VITE_API_BASE_URL ?? ""
  ).replace(/\/$/, "");
  
  const buildApiUrl = (path) =>
    `${apiBaseUrl}${path.startsWith("/") ? path : `/${path}`}`;

  const [text, setText] = useState("");
  const [language, setLanguage] = useState("en");
  const [messages, setMessages] = useState([
    {
      id: "init",
      role: "assistant",
      text: "🏆 Welcome to CAN 2025 Morocco! I'm your AI Travel Guide. Ask me about stadiums, match schedules, fan zones, monuments, or anything about visiting Morocco during the Africa Cup of Nations!",
      time: new Date().toLocaleTimeString(),
    },
  ]);
  const [markers, setMarkers] = useState([
    { id: "rabat-stadium", label: "Complexe Moulay Abdellah - Rabat", position: [33.9716, -6.8498] },
    { id: "casablanca-stadium", label: "Complexe Mohammed V - Casablanca", position: [33.5731, -7.5898] },
    { id: "tanger-stadium", label: "Stade Ibn Batouta - Tanger", position: [35.7595, -5.8340] },
    { id: "marrakech-stadium", label: "Grand Stade - Marrakech", position: [31.6295, -8.0089] },
    { id: "agadir-stadium", label: "Stade Adrar - Agadir", position: [30.4278, -9.5981] },
    { id: "fes-stadium", label: "Complexe Sportif - Fès", position: [34.0181, -5.0078] },
  ]);
  const [preview, setPreview] = useState(null);
  const [selectedImage, setSelectedImage] = useState(null);
  const [uploadName, setUploadName] = useState("");
  const previewRef = useRef(null);
  const messageImageUrlsRef = useRef([]);
  const recordingStreamRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const recordedChunksRef = useRef([]);
  const recordingTimeoutRef = useRef(null);
  const [isRecording, setIsRecording] = useState(false);
  const [recordingError, setRecordingError] = useState("");
  const [recordingStatus, setRecordingStatus] = useState("Tap record to speak");
  const [recordedAudioUrl, setRecordedAudioUrl] = useState(null);
  const [transcribing, setTranscribing] = useState(false);
  const [coordinatePoint, setCoordinatePoint] = useState(null);
  const [userLocation, setUserLocation] = useState(null);
  const [locationPermission, setLocationPermission] = useState("prompt"); // 'prompt', 'granted', 'denied'
  const [routePolyline, setRoutePolyline] = useState([]); // Pour tracer la route
  const [itineraryDetails, setItineraryDetails] = useState(null); // Détails de l'itinéraire
  
  // Use props if provided, otherwise local state
  const avatarMode = avatarModeProp !== undefined ? avatarModeProp : true;
  const setAvatarMode = setAvatarModeProp || (() => {});

  // Request user's geolocation
  useEffect(() => {
    if ("geolocation" in navigator) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const location = {
            lat: position.coords.latitude,
            lng: position.coords.longitude
          };
          setUserLocation(location);
          setLocationPermission("granted");
          console.log("User location obtained:", location);
        },
        (error) => {
          console.warn("Geolocation error:", error);
          setLocationPermission("denied");
        },
        {
          enableHighAccuracy: true,
          timeout: 5000,
          maximumAge: 300000 // 5 minutes cache
        }
      );
    }
  }, []);

  const center = useMemo(
    () => markers.length && markers[markers.length - 1].position,
    [markers]
  );
  // Morocco center (Rabat area) for CAN 2025
  const mapCenter = coordinatePoint
    ? [coordinatePoint.lat, coordinatePoint.lng]
    : center || [32.0, -6.5];
  const coordinateMarker = coordinatePoint
    ? {
        id: "coordinate-marker",
        label: "Location",
        position: [coordinatePoint.lat, coordinatePoint.lng],
        isCoordinate: true,
      }
    : null;
  const mapMarkers = coordinateMarker
    ? [...markers, coordinateMarker]
    : markers;
  const mapRef = useRef(null);
  const [mapReady, setMapReady] = useState(false);

  useEffect(() => {
    if (!mapRef.current || !mapReady || !coordinatePoint) return;
    mapRef.current.setView(
      [coordinatePoint.lat, coordinatePoint.lng],
      mapRef.current.getZoom(),
      { animate: true }
    );
  }, [coordinatePoint, mapReady]);

  // Ajuster la vue pour afficher tous les marqueurs de l'itinéraire
  useEffect(() => {
    if (!mapRef.current || !mapReady || markers.length === 0) return;
    
    // Si on a plusieurs marqueurs (itinéraire), ajuster les bounds
    if (markers.length > 1) {
      console.log("Adjusting map bounds for markers:", markers.length);
      const bounds = markers.map(m => m.position);
      mapRef.current.fitBounds(bounds, { padding: [50, 50], animate: true });
    } else if (markers.length === 1) {
      // Un seul marqueur, centrer dessus
      console.log("Centering on single marker");
      mapRef.current.setView(markers[0].position, 12, { animate: true });
    }
  }, [markers, mapReady]);

  // Debug: surveiller les changements de routePolyline
  useEffect(() => {
    console.log("Route polyline state updated:", routePolyline.length, "points", routePolyline);
  }, [routePolyline]);

  const cleanupUploadedImage = () => {
    if (previewRef.current) {
      URL.revokeObjectURL(previewRef.current);
      previewRef.current = null;
    }
    setPreview(null);
    setUploadName("");
    setSelectedImage(null);
  };

  const cleanupRecordedAudio = () => {
    if (recordedAudioUrl) {
      URL.revokeObjectURL(recordedAudioUrl);
      setRecordedAudioUrl(null);
    }
  };

  const formatCoordinateLabel = (point) => {
    if (!point) return "";
    return `${point.lat.toFixed(4)}, ${point.lng.toFixed(4)}`;
  };

  const extractCoordinatesFromText = (input) => {
    if (!input) return null;

    const normalized = input
      .normalize("NFKD")
      .replace(/\p{Diacritic}/gu, "")
      .replace(/[^\x00-\x7F]/g, "");

    const match = normalized.match(
      /(?:coordonn[a-z]{0,10}|coordinates)\s*:\s*([+-]?\d+(?:\.\d+)?)\s*,\s*([+-]?\d+(?:\.\d+)?)/i
    );

    if (!match) return null;
    const lat = Number.parseFloat(match[1]);
    const lng = Number.parseFloat(match[2]);
    if (!Number.isFinite(lat) || !Number.isFinite(lng)) return null;
    return { lat, lng };
  };

  const stripCoordinatesLine = (input) => {
    if (!input) return input;
    return input
      .replace(
        /(?:^|\r?\n)\s*(?:Coordonn[^\n:]{0,12}|Coordinates)\s*:\s*[+-]?\d+(?:\.\d+)?\s*,\s*[+-]?\d+(?:\.\d+)?\s*(?=\r?\n|$)/i,
        ""
      )
      .replace(/[\s,]+$/, "")
      .trim();
  };

  const handleCopyCoordinates = () => {
    if (!coordinatePoint || !navigator.clipboard?.writeText) return;
    navigator.clipboard.writeText(formatCoordinateLabel(coordinatePoint));
  };

  useEffect(() => {
    return () => {
      cleanupUploadedImage();
      messageImageUrlsRef.current.forEach((url) => {
        URL.revokeObjectURL(url);
      });
      messageImageUrlsRef.current = [];
      cleanupRecordedAudio();
      if (recordingStreamRef.current) {
        recordingStreamRef.current.getTracks().forEach((track) => track.stop());
      }
      if (recordingTimeoutRef.current) {
        clearTimeout(recordingTimeoutRef.current);
      }
    };
  }, []);

  const smoothMouthTimeline = (cues, duration) => {
    if (!cues.length) return [];
    const fade = Math.min(0.25, duration * 0.15);
    return cues.map((cue, index) => {
      const nextCue = cues[index + 1];
      const baseStart = cue.start ?? cue.time ?? 0;
      const baseEnd = cue.end ?? nextCue?.start ?? duration;
      const start = Math.max(0, baseStart - fade);
      const end = Math.min(duration, baseEnd + fade);
      const weight = Math.min(1, (cue.weight ?? 1) + 0.05);
      return {
        ...cue,
        start,
        end,
        weight,
      };
    });
  };

  const decodeAudioBase64 = (base64) => {
    if (!base64) return null;
    const binary = atob(base64);
    const length = binary.length;
    const bytes = new Uint8Array(length);
    for (let i = 0; i < length; i++) {
      bytes[i] = binary.charCodeAt(i);
    }
    return new Blob([bytes], { type: "audio/wav" });
  };

  const convertVisemesToMouthCues = (data) => {
    const visemes = data?.visemes || [];
    const duration = data?.duration_s ?? 0.12;
    if (!visemes.length) return [];

    const cues = visemes.map((entry, index) => {
      const nextTime = visemes[index + 1]?.time ?? duration;
      const start = entry.time ?? entry.start ?? 0;
      return {
        start,
        end: Math.max(nextTime, start + 0.02),
        value: entry.id ?? entry.value,
        weight: entry.weight ?? 1,
      };
    });

    const smoothed = smoothMouthTimeline(cues, duration);
    if (smoothed.length) {
      smoothed[0].start = 0;
      smoothed[smoothed.length - 1].end = duration;
    }
    return smoothed;
  };

  const handleSend = async ({ forceImageOnly = false } = {}) => {
    const trimmedText = forceImageOnly ? "" : text.trim();
    const hasText = trimmedText.length > 0;
    const includeImage =
      Boolean(selectedImage) && (forceImageOnly || !hasText);
    if (!hasText && !includeImage) return;
    const messageImageUrl = includeImage
      ? URL.createObjectURL(selectedImage)
      : undefined;
    if (messageImageUrl) {
      messageImageUrlsRef.current.push(messageImageUrl);
    }

    const userContent = hasText
      ? trimmedText
      : includeImage
        ? `Image: ${uploadName || "uploaded image"}`
        : "";

    const userMsg = {
      id: `user-${Date.now()}`,
      role: "user",
      text: userContent,
      time: new Date().toLocaleTimeString(),
      ...(messageImageUrl ? { imageUrl: messageImageUrl } : {}),
    };

    const assistantPlaceholder = {
      id: `assistant-${Date.now()}`,
      role: "assistant",
      text: "Searching for travel ideas...",
      time: new Date().toLocaleTimeString(),
    };

    setMessages((prev) => [...prev, userMsg, assistantPlaceholder]);

    if (hasText) {
      setText("");
    }

    const formData = new FormData();
    if (hasText) {
      formData.append("text", trimmedText);
    }
    if (includeImage) {
      formData.append("image", selectedImage);
    }
    formData.append("language", language);
    formData.append("voice", "male");
    
    // Send user location if available
    if (userLocation) {
      const contextData = {
        user_location: [userLocation.lat, userLocation.lng]
      };
      formData.append("context", JSON.stringify(contextData));
    }

    try {
      const nextMarkerIndex = markers.length + 1;
      const newMarker = {
        id: `marker-${nextMarkerIndex}`,
        label: `Suggested spot ${nextMarkerIndex}`,
        position: [
          48.85 + Math.random() * 0.1,
          2.29 + Math.random() * 0.1 * (markers.length % 2 ? -1 : 1),
        ],
      };

      const resp = await fetch(buildApiUrl("/dialogue/chat"), {
        method: "POST",
        body: formData,
      });
      if (!resp.ok) throw new Error("Travel chat request failed");

      const parsed = await resp.json();
      console.log("Dialogue response", parsed);
      const result = parsed?.data || {};
      let resultText = result.text || "Je n'ai pas de réponse pour le moment.";
      const coordMatch = resultText.match(
        /Coordonn(?:e|é)es\s*:\s*([+-]?\d+(?:\.\d+)?),\s*([+-]?\d+(?:\.\d+)?)/i
      );
      if (coordMatch) {
        resultText = resultText
          .replace(coordMatch[0], "")
          .replace(/[\s,]+$/, "")
          .trim();
        setCoordinatePoint({
          lat: parseFloat(coordMatch[1]),
          lng: parseFloat(coordMatch[2]),
        });
      } else {
        setCoordinatePoint(null);
      }
      const visemePayload = result.viseme_data || {};
      console.log("Viseme payload", visemePayload);
      const mouthCues = convertVisemesToMouthCues(visemePayload);

      let clipUrl = null;
      if (result.audio_b64) {
        const audioBlob = decodeAudioBase64(result.audio_b64);
        if (audioBlob) {
          clipUrl = URL.createObjectURL(audioBlob);
          // Play audio and set up end callback only if avatar mode is enabled
          if (avatarMode && audioRef?.current) {
            audioRef.current.src = clipUrl;
            audioRef.current.onended = () => onSpeechEnd?.();
            audioRef.current.play().catch(console.error);
          }
        }
      }

      console.log("Mouth cues", mouthCues);
      
      // Only trigger avatar animation if avatar mode is enabled
      if (avatarMode && clipUrl) {
        onClipReady?.({
          audioUrl: clipUrl,
          mouthCues,
          mapping: visemePayload?.mapping || {},
        });
      }

      const mapData = result.map_data;
      console.log("Map data received:", mapData);
      console.log("Map points:", mapData?.map_points);
      console.log("User location for route:", userLocation);
      
      // Construire la polyline de la route
      if (mapData?.map_points?.length) {
        let routePoints = [];
        
        // Ajouter la position utilisateur si disponible
        if (userLocation && Array.isArray(userLocation) && userLocation.length === 2) {
          routePoints.push([userLocation[0], userLocation[1]]);
          console.log("Added user location to route:", userLocation);
        }
        
        // Ajouter tous les monuments dans l'ordre
        mapData.map_points.forEach(point => {
          if (point.coords && Array.isArray(point.coords) && point.coords.length === 2) {
            routePoints.push([point.coords[0], point.coords[1]]);
          }
        });
        
        console.log("Route polyline created with", routePoints.length, "points:", routePoints);
        setRoutePolyline(routePoints);
      } else {
        console.log("No map points to create route");
        setRoutePolyline([]);
      }
      
      // Stocker les détails de l'itinéraire pour affichage
      if (mapData?.itinerary) {
        setItineraryDetails(mapData);
        console.log("Itinerary details stored:", mapData.itinerary);
      }
      
      setMarkers((prev) => {
        if (mapData?.map_points?.length) {
          console.log("Setting markers from map_points:", mapData.map_points.length);
          return mapData.map_points.map((point, index) => ({
            id: `map-point-${index}-${point.name}`,
            label: point.name,
            position: point.coords,
            order: point.order || index + 1,
          }));
        }
        console.log("No map_points found, keeping prev markers");
        return [...prev, newMarker];
      });

      setMessages((prev) => [
        ...prev.filter((m) => m.id !== assistantPlaceholder.id),
        {
          id: `assistant-${Date.now()}`,
          role: "assistant",
          text: resultText,
          time: new Date().toLocaleTimeString(),
          map_data: mapData,
        },
      ]);
    } catch (error) {
      console.error("Travel chat request failed", error);
      setMessages((prev) => [
        ...prev.filter((m) => m.id !== assistantPlaceholder.id),
        {
          id: `assistant-error-${Date.now()}`,
          role: "assistant",
          text: "The travel audio request failed. Try again.",
          time: new Date().toLocaleTimeString(),
        },
      ]);
    } finally {
      if (includeImage) {
        cleanupUploadedImage();
      }
    }
  };

  const handleFileChange = (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    if (previewRef.current) {
      URL.revokeObjectURL(previewRef.current);
    }
    setUploadName(file.name);
    const url = URL.createObjectURL(file);
    previewRef.current = url;
    setPreview(url);
    setSelectedImage(file);
  };

  const handleIdentify = () => {
    if (!selectedImage) return;
    handleSend({ forceImageOnly: true });
  };

  const finishRecording = () => {
    if (!recordedChunksRef.current.length) {
      setRecordingStatus("No audio was captured. Tap record again.");
      return;
    }
    const blob = new Blob(recordedChunksRef.current, {
      type: recordedChunksRef.current[0]?.type || "audio/webm",
    });
    recordedChunksRef.current = [];
    cleanupRecordedAudio();
    const url = URL.createObjectURL(blob);
    setRecordedAudioUrl(url);
    setRecordingStatus("Uploading audio...");
    transcribeAudio(blob);
  };

  const stopRecording = () => {
    if (recordingTimeoutRef.current) {
      clearTimeout(recordingTimeoutRef.current);
      recordingTimeoutRef.current = null;
    }
    const recorder = mediaRecorderRef.current;
    if (recorder && recorder.state !== "inactive") {
      recorder.stop();
    } else {
      finishRecording();
    }
    setIsRecording(false);
  };

  const transcribeAudio = async (blob) => {
    setTranscribing(true);
    setRecordingStatus("Transcribing...");
    const formData = new FormData();
    formData.append("audio", blob, "voice_input.webm");
    formData.append("language", language);
    formData.append("task", "transcribe");
    try {
      const resp = await fetch(buildApiUrl("/stt/transcribe"), {
        method: "POST",
        body: formData,
      });
      if (!resp.ok) {
        throw new Error("STT request failed");
      }
      const payload = await resp.json();
      const transcript = payload.text?.trim();
      if (transcript) {
        setText(transcript);
        setRecordingStatus("Transcription ready. Tap send when ready.");
      } else {
        setRecordingStatus("No speech detected. Try again.");
      }
    } catch (error) {
      console.error("STT error", error);
      setRecordingError("Unable to transcribe audio right now.");
      setRecordingStatus("Audio transcription failed. Try again later.");
    } finally {
      setTranscribing(false);
    }
  };

  const handleStartRecording = async () => {
    if (!navigator.mediaDevices?.getUserMedia) {
      setRecordingError("Microphone access is not supported in this browser.");
      return;
    }

    try {
      cleanupRecordedAudio();
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      recordingStreamRef.current = stream;
      const recorder = new MediaRecorder(stream);
      mediaRecorderRef.current = recorder;
      recordedChunksRef.current = [];
      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          recordedChunksRef.current.push(event.data);
        }
      };
      recorder.onstop = () => {
        stream.getTracks().forEach((track) => track.stop());
        recordingStreamRef.current = null;
        mediaRecorderRef.current = null;
        finishRecording();
      };
      recorder.onerror = (event) => {
        console.error("Recording error", event);
        setRecordingError(event.error?.message || "Recording failed.");
        stopRecording();
      };
      recorder.start();
      setIsRecording(true);
      setRecordingError("");
      setRecordingStatus("Recording...");
      if (recordingTimeoutRef.current) {
        clearTimeout(recordingTimeoutRef.current);
      }
      recordingTimeoutRef.current = setTimeout(stopRecording, 14000);
    } catch (error) {
      console.error("Media capture error", error);
      setRecordingError("Unable to access microphone.");
    }
  };
  return (
    <div className="travel-ui">
      {/* Hidden audio element for TTS playback */}
      <audio ref={audioRef} style={{ display: 'none' }} />
      
      <section className="panel-card chat-card large-chat">
        <div className="panel-header">
          <h3>Football Guide Chat</h3>
          <span className="panel-subtitle">Ask about the competition</span>
        </div>
        <div className="chat-panel">
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`chat-row ${msg.role === "assistant" ? "assistant" : "user"}`}
            >
              <div className="chat-message">
                <p>{msg.text}</p>
                <span>{msg.time}</span>
              </div>
              {msg.imageUrl && (
                <div className="chat-media">
                  <img src={msg.imageUrl} alt="Uploaded content" />
                </div>
              )}
            </div>
          ))}
        </div>
      </section>

      <div className="right-column">
        <section className="panel-card travel-card">
          <div className="panel-header">
            <h3>Ask about the competition</h3>
            <p>Ask about matches, stadiums, or tourist spots.</p>
          </div>
          
          {/* Mode Toggle */}
          <div className="mode-toggle-container">
            <label className="mode-toggle">
              <input
                type="checkbox"
                checked={avatarMode}
                onChange={(e) => setAvatarMode(e.target.checked)}
              />
              <span className="mode-toggle-slider"></span>
            </label>
            <span className="mode-toggle-label">
              {avatarMode ? "🎭 Avatar Mode (Voice + Animation)" : "💬 Text-Only Chat"}
            </span>
          </div>
          
          <textarea
            className="travel-text"
            rows={3}
            placeholder="Describe your question or request..."
            value={text}
            onChange={(event) => setText(event.target.value)}
          />
          <div className="travel-controls">
            <label className="travel-label">
              Language
              <select
                value={language}
                onChange={(event) => setLanguage(event.target.value)}
              >
                {languages.map((option) => (
                  <option value={option.code} key={option.code}>
                    {option.label}
                  </option>
                ))}
              </select>
            </label>
            <button className="travel-button" onClick={handleSend}>
              Send
            </button>
            {isSpeaking && (
              <button className="travel-button stop-button" onClick={onStopSpeaking}>
                ⏹ Stop Avatar
              </button>
            )}
            {/* Location Status Indicator */}
            <div className="location-status">
              {locationPermission === "granted" && userLocation && (
                <span className="location-enabled" title="Localisation activée">
                  📍 Position: {userLocation.lat.toFixed(4)}, {userLocation.lng.toFixed(4)}
                </span>
              )}
              {locationPermission === "denied" && (
                <span className="location-disabled" title="Autoriser la localisation pour des itinéraires personnalisés">
                  📍 Localisation désactivée
                </span>
              )}
              {locationPermission === "prompt" && (
                <span className="location-prompt">
                  📍 Obtention localisation...
                </span>
              )}
            </div>
          </div>
        </section>

        <section className="panel-card audio-card">
          <div className="panel-header">
            <h3>Voice input</h3>
            <p>Record a quick question and let the STT engine handle it.</p>
          </div>
          <div className="audio-controls">
            <button
              className="travel-button"
              onClick={isRecording ? stopRecording : handleStartRecording}
            >
              {isRecording ? "Stop recording" : "Record voice"}
            </button>
            <span className="audio-status">
              {transcribing ? "Transcribing..." : recordingStatus}
            </span>
          </div>
          {recordingError && (
            <p className="error-message">{recordingError}</p>
          )}
          {recordedAudioUrl && (
            <div className="recorded-preview">
              <p className="preview-name">Last clip</p>
              <audio controls src={recordedAudioUrl} className="chat-audio" />
            </div>
          )}
        </section>
      </div>

      <section className="panel-card map-card">
        <div className="panel-header">
          <h3>Stadiums & Venues</h3>
          <span className="panel-subtitle">Interactive map of locations</span>
        </div>
      <div className="leaflet-wrapper">
        <MapContainer
          center={mapCenter}
          zoom={13}
          scrollWheelZoom={false}
          whenCreated={(mapInstance) => {
            mapRef.current = mapInstance;
            setMapReady(true);
            mapInstance.setView(mapCenter, mapInstance.getZoom(), {
              animate: false,
            });
          }}
        >
            <TileLayer
              attribution='&copy; OpenStreetMap contributors'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            
            {/* Tracer la route si disponible */}
            {routePolyline.length > 1 ? (
              <>
                {console.log("Rendering Polyline with", routePolyline.length, "points")}
                <Polyline
                  positions={routePolyline}
                  color="#FF4444"
                  weight={5}
                  opacity={0.8}
                  dashArray="10, 5"
                />
              </>
            ) : (
              console.log("Not rendering Polyline - only", routePolyline.length, "point(s)")
            )}
            
            {/* Marqueur de position utilisateur */}
            {userLocation && (
              <Marker
                position={userLocation}
                icon={locationPinIcon}
              >
                <Popup>Votre position</Popup>
              </Marker>
            )}
            
            {/* Marqueurs des monuments/lieux */}
            {mapMarkers.map((marker) => (
              <Marker
                key={marker.id}
                position={marker.position}
                icon={marker.isCoordinate ? locationPinIcon : messengerIcon}
              >
                <Popup>
                  <strong>{marker.order && `${marker.order}. `}{marker.label}</strong>
                </Popup>
              </Marker>
            ))}
          </MapContainer>
        </div>
        
        {/* Panneau des détails de l'itinéraire */}
        {itineraryDetails && (
          <div className="itinerary-details">
            <h4>📍 Itinéraire</h4>
            {itineraryDetails.summary && (
              <div className="itinerary-summary">
                <p><strong>{itineraryDetails.summary.total_monuments}</strong> monuments · <strong>{itineraryDetails.summary.total_distance_km}</strong> km</p>
                <p>⏱️ Durée totale: <strong>{itineraryDetails.summary.total_duration_hours}</strong> heures</p>
                <p>🚗 Trajet: {itineraryDetails.summary.total_travel_hours}h · 👁️ Visites: {itineraryDetails.summary.total_visit_hours}h</p>
              </div>
            )}
            {itineraryDetails.itinerary && itineraryDetails.itinerary[0]?.activities && (
              <div className="itinerary-steps">
                <h5>Étapes:</h5>
                {itineraryDetails.itinerary[0].activities.map((activity, idx) => (
                  <div key={idx} className={`itinerary-step ${activity.type}`}>
                    {activity.type === "travel" ? (
                      <p>🚗 <strong>{activity.distance_km} km</strong> ({activity.duration_minutes} min)</p>
                    ) : (
                      <p>📍 <strong>{activity.name}</strong> - {activity.duration_minutes} min
                        <br/><small>{activity.description}</small>
                      </p>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </section>

      <section className="panel-card upload-card">
        <div className="panel-header">
          <h3>Identify Landmark/Stadium</h3>
          <span className="panel-subtitle">Upload a photo to identify it.</span>
        </div>
        <div className="upload-actions">
          <label htmlFor="file-input" className="upload-button">
            Choose file
          </label>
          <span className="upload-status">
            {uploadName || "No file chosen"}
          </span>
        </div>
        <input
          id="file-input"
          type="file"
          accept="image/png,image/jpeg"
          onChange={handleFileChange}
        />
        {preview && (
          <div className="preview">
            <img src={preview} alt="Upload preview" />
            <p>{uploadName}</p>
          </div>
        )}
        <button className="travel-button" onClick={handleIdentify}>
          Identify
        </button>
      </section>
    </div>
  );
}
