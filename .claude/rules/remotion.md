---
paths:
  - "renderer/**"
---

# Remotion / TypeScript rules

- Scenes are **fixed, tested templates** that take typed props. The LLM supplies data (scene JSON) only; it never writes or alters components.
- Template props are validated against the generated JSON Schema (Ajv); types are generated from it; never hand-edit `render-props.ts`. The reel's scene list is validated before render. Invalid input fails the render with a clear error.
- Durations come from measured audio: `calculateMetadata` computes each scene's frames from the audio length plus configured padding. No hardcoded per-story frame counts.
- Text must fit: templates define max lengths per field and use auto-fit or line clamping. Long text is rejected at validation, not clipped silently on screen.
- Keep content inside the safe area (top 170 px, bottom 300 px for platform UI), as in the existing `Stage` component.
- Brand name, handle, watermark and palette come from the brand config passed as props/input. Never hardcode a personal or brand name.
- Deterministic: no `Math.random()`, `Date.now()` or network fetches inside components. Assets are loaded with `staticFile()` or passed-in URLs, and fonts via `@remotion/google-fonts`.
- Render text as React children (escaped). Never `dangerouslySetInnerHTML`.
- `strict` TypeScript, ESLint and Prettier pass. Each template has a Studio composition with fixture props.
