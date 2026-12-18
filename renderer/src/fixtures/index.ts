import code from './code.json';
import compare from './compare.json';
import headline from './headline.json';
import hookLongWord from './hook-long-word.json';
import hook from './hook.json';
import issue from './issue.json';
import list from './list.json';
import outroLongWord from './outro-long-word.json';
import outro from './outro.json';
import statLongWord from './stat-long-word.json';
import stat from './stat.json';
import steps from './steps.json';

export type Fixture = {brand: unknown; scene: unknown};

// Studio fixtures, one per template, with every on-screen field at its schema maximum.
export const fixtures: Record<string, Fixture> = {
  hook,
  headline,
  stat,
  issue,
  list,
  compare,
  code,
  steps,
  outro,
};

// Long single words ("Unauthenticated", "UNPATCHABLE!") at the schema maximum, to check by eye
// that no word splits mid-word or leaves the safe area.
export const longWordFixtures: Record<string, Fixture> = {
  hookLongWord,
  outroLongWord,
  statLongWord,
};

// Wraps a fixture as a one-scene reel so it goes through the same validation as a real render.
export const asRenderProps = (fixture: Fixture) => ({
  fps: 30,
  width: 1080,
  height: 1920,
  brand: fixture.brand,
  scenes: [
    {scene: fixture.scene, audio_src: 'audio/s1.wav', duration_frames: 150, source_label: ''},
  ],
});
