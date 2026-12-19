import React from 'react';
import {Audio, Series, staticFile} from 'remotion';
import type {CalculateMetadataFunction} from 'remotion';
import type {RenderProps} from './schema/render-props';
import {validateRenderProps} from './schema/validate';
import {TemplateScene} from './templates';
import {BrandProvider} from './theme/BrandContext';
import {ProgressBar} from './theme/ProgressBar';
import {Stage} from './theme/Stage';

// Remotion requires props to be an object type with an index signature; the generated
// `RenderProps` interface has none.
export type ReelProps = RenderProps & Record<string, unknown>;

// Scene lengths are measured from the audio in Python; this only sums them so timing logic
// lives in one tested place.
export const calculateReelMetadata: CalculateMetadataFunction<ReelProps> = ({props}) => {
  const valid = validateRenderProps(props);
  return {
    durationInFrames: valid.scenes.reduce((total, scene) => total + scene.duration_frames, 0),
    fps: valid.fps,
    width: valid.width,
    height: valid.height,
    props: {...valid},
  };
};

export const Reel: React.FC<ReelProps> = ({brand, scenes}) => (
  <BrandProvider brand={brand}>
    <Series>
      {scenes.map((entry) => (
        <Series.Sequence key={entry.audio_src} durationInFrames={entry.duration_frames}>
          <Stage sourceLabel={entry.source_label}>
            <TemplateScene scene={entry.scene} />
          </Stage>
          <Audio src={staticFile(entry.audio_src)} />
        </Series.Sequence>
      ))}
    </Series>
    <ProgressBar />
  </BrandProvider>
);
