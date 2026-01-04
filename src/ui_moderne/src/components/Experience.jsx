import { Environment, OrbitControls } from "@react-three/drei";
import { useThree } from "@react-three/fiber";
import { useEffect, useRef } from "react";
import * as THREE from "three";
import { Avatar } from "./Avatar";

export const Experience = ({ ttsClip }) => {
  const camera = useThree((state) => state.camera);
  const scene = useThree((state) => state.scene);
  const controlsRef = useRef(null);
  useEffect(() => {
    if (camera) {
      camera.position.set(0, 2.6, 8);
    }
    if (controlsRef.current) {
      controlsRef.current.target.set(0, 1.4, 0);
      controlsRef.current.enableDamping = false;
      controlsRef.current.enableZoom = false;
      controlsRef.current.enableRotate = false;
      controlsRef.current.enablePan = false;
      controlsRef.current.update();
    }
  }, [camera]);

  useEffect(() => {
    if (!scene) return;
    scene.background = new THREE.Color("#03040b");
    scene.fog = new THREE.Fog("#03040b", 6, 18);
  }, [scene]);

  return (
    <>
      <OrbitControls
        ref={controlsRef}
        enableZoom={false}
        enableRotate={false}
        enablePan={false}
      />
      <ambientLight intensity={0.3} />
      <directionalLight
        position={[6, 6, 2]}
        intensity={0.5}
        castShadow
        shadow-bias={-0.002}
        shadow-mapSize-width={2048}
        shadow-mapSize-height={2048}
      />
      <spotLight
        position={[-4, 5, 4]}
        color="#ffbdb8"
        intensity={0.6}
        angle={0.35}
        penumbra={0.5}
        castShadow
      />
      <rectAreaLight
        width={3.5}
        height={1.3}
        intensity={1}
        color="#ffe6d4"
        position={[-1.6, 2.5, 2.6]}
        rotation={[0, Math.PI / 8, 0]}
      />
      <Avatar position={[-1.56, -1.2, 5]} scale={2.3} externalClip={ttsClip} />
      <Environment preset="sunset" />
    </>
  );
};
