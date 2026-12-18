import React from 'react';
import {AbsoluteFill, Composition} from 'remotion';

// Phase 0 placeholder so tooling has something to check. Phase 1 replaces it with the
// scene templates and the data-driven Reel composition.
const Placeholder: React.FC = () => <AbsoluteFill style={{backgroundColor: '#0A0E17'}} />;

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Placeholder"
    component={Placeholder}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={30}
  />
);
