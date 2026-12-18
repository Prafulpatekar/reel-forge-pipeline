import {describe, expect, it} from 'vitest';
import {validateRenderProps} from './validate';

const brand = {
  name: 'Bytes Explained',
  handle: '@bytesexplained.ai',
  tagline: 'Complex tech, explained in 60 seconds',
  watermark_text: '@bytesexplained.ai',
  palette: {
    bg: '#0A0E17',
    panel: '#131A2A',
    line: '#24304A',
    text: '#F5F7FB',
    muted: '#8D97AD',
    accent: '#FFB020',
    alert: '#FF4757',
    secondary: '#8892D6',
  },
};

// Mirrors tests/scenes/fixtures/minimal_reel.json, wrapped the way Python emits render props.
const minimalProps = () => ({
  fps: 30,
  width: 1080,
  height: 1920,
  brand,
  scenes: [
    {
      scene: {
        id: 's1',
        template: 'hook',
        narration: 'PHP 8.1 is about to lose security support.',
        source_ids: ['php-net'],
        kicker: 'HEADS UP',
        headline: 'PHP 8.1 is almost dead',
        accent: 'almost dead',
      },
      audio_src: 'audio/s1.wav',
      duration_frames: 90,
      source_label: 'PHP.net',
    },
    {
      scene: {
        id: 's2',
        template: 'outro',
        narration: 'Follow for more.',
        source_ids: [],
        cta: 'Follow for more',
      },
      audio_src: 'audio/s2.wav',
      duration_frames: 60,
      source_label: '',
    },
  ],
});

describe('validateRenderProps', () => {
  it('accepts the minimal fixture', () => {
    const props = validateRenderProps(minimalProps());
    expect(props.scenes).toHaveLength(2);
    expect(props.brand.handle).toBe('@bytesexplained.ai');
  });

  it('rejects an unknown template with its path', () => {
    const props = minimalProps();
    props.scenes[0]!.scene.template = 'carousel';
    expect(() => validateRenderProps(props)).toThrow(/\/scenes\/0\/scene/);
  });

  it('rejects a headline over 60 chars', () => {
    const props = minimalProps();
    (props.scenes[0]!.scene as {headline: string}).headline = 'x'.repeat(61);
    expect(() => validateRenderProps(props)).toThrow(
      /\/scenes\/0\/scene\/headline: must NOT have more than 60 characters/,
    );
  });

  it('does not inject schema defaults into the input', () => {
    const props = minimalProps();
    const hook = props.scenes[0]!.scene as {accent?: string | null};
    delete hook.accent;
    validateRenderProps(props);
    expect('accent' in hook).toBe(false);
  });
});
