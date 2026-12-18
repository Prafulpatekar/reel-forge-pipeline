import React from 'react';
import {AbsoluteFill} from 'remotion';
import {useBrand} from './BrandContext';
import {MONO, SANS} from './fonts';

export const SAFE_AREA = {top: 170, bottom: 300, side: 80} as const;

const Backdrop: React.FC<{glow: string}> = ({glow}) => {
  const {palette} = useBrand();
  return (
    <AbsoluteFill style={{background: palette.bg}}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(900px 760px at 50% 40%, ${glow}30, transparent 70%)`,
        }}
      />
      <svg width="1080" height="1920" style={{position: 'absolute', inset: 0, opacity: 0.55}}>
        <defs>
          <pattern id="grid" width="60" height="60" patternUnits="userSpaceOnUse">
            <path d="M60 0H0V60" fill="none" stroke={palette.line} strokeWidth="1.5" />
          </pattern>
        </defs>
        <rect width="1080" height="1920" fill="url(#grid)" />
      </svg>
    </AbsoluteFill>
  );
};

// Keeps content inside the safe area (extra room at the bottom for the platform UI) and draws
// the watermark and optional source tag, so no template has to.
export const Stage: React.FC<{
  glow?: string;
  sourceLabel?: string;
  children: React.ReactNode;
}> = ({glow, sourceLabel, children}) => {
  const {palette, watermark_text: watermark} = useBrand();
  return (
    <AbsoluteFill>
      <Backdrop glow={glow ?? palette.alert} />
      <AbsoluteFill
        style={{
          padding: `${SAFE_AREA.top}px ${SAFE_AREA.side}px ${SAFE_AREA.bottom}px`,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          fontFamily: SANS,
          color: palette.text,
          textAlign: 'center',
        }}
      >
        {children}
      </AbsoluteFill>
      <div
        style={{
          position: 'absolute',
          top: SAFE_AREA.top,
          right: SAFE_AREA.side,
          fontFamily: SANS,
          fontWeight: 600,
          fontSize: 34,
          color: palette.muted,
        }}
      >
        {watermark}
      </div>
      {sourceLabel ? (
        <div
          style={{
            position: 'absolute',
            left: SAFE_AREA.side,
            right: SAFE_AREA.side,
            bottom: SAFE_AREA.bottom + 24,
            fontFamily: MONO,
            fontWeight: 500,
            fontSize: 30,
            color: palette.muted,
            textAlign: 'center',
          }}
        >
          {`Source: ${sourceLabel}`}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
