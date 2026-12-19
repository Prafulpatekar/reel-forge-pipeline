import React from 'react';
import {Composition, Folder} from 'remotion';
import {asRenderProps, fixtures, longWordFixtures} from './fixtures';
import type {BrandProps, Scene} from './schema/render-props';
import {validateRenderProps} from './schema/validate';
import {TemplateScene} from './templates';
import {BrandProvider} from './theme/BrandContext';
import {ProgressBar} from './theme/ProgressBar';
import {Stage} from './theme/Stage';
import {Reel, calculateReelMetadata} from './Reel';

type PreviewProps = {brand: BrandProps; scene: Scene};

// Previews show the fixture's source IDs in the source line, so its placement can be checked.
const TemplatePreview: React.FC<PreviewProps> = ({brand, scene}) => (
  <BrandProvider brand={brand}>
    <Stage sourceLabel={scene.source_ids.join(' · ')}>
      <TemplateScene scene={scene} />
    </Stage>
    <ProgressBar />
  </BrandProvider>
);

// Fixtures go through the same validation as a real render, so Studio never shows a scene the
// schema would reject.
const previews = Object.entries({...fixtures, ...longWordFixtures}).map(([name, fixture]) => {
  const props = validateRenderProps(asRenderProps(fixture));
  return {
    id: `${name.charAt(0).toUpperCase()}${name.slice(1)}`,
    props: {brand: props.brand, scene: props.scenes[0].scene},
  };
});

// Placeholder props for Studio; real renders pass props.json with `--props`.
const hookFixture = fixtures.hook;
if (!hookFixture) {
  throw new Error('Missing hook fixture');
}
const reelDefaults = {...validateRenderProps(asRenderProps(hookFixture))};

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="Reel"
      component={Reel}
      defaultProps={reelDefaults}
      calculateMetadata={calculateReelMetadata}
      width={1080}
      height={1920}
      fps={30}
      durationInFrames={150}
    />
    <Folder name="Templates">
      {previews.map(({id, props}) => (
        <Composition
          key={id}
          id={id}
          component={TemplatePreview}
          defaultProps={props}
          width={1080}
          height={1920}
          fps={30}
          durationInFrames={150}
        />
      ))}
    </Folder>
  </>
);
