import React from 'react';
import {AbsoluteFill} from 'remotion';
import {useBrand} from './BrandContext';
import {MONO, SANS} from './fonts';

export const SAFE_AREA = {top: 170, bottom: 300, side: 80} as const;

// Keeps content inside the safe area (extra room at the bottom for the platform UI) and draws
// the watermark and optional source tag, so no template has to. Content is left-aligned and
// vertically centred, like an editorial page (approved style A).
export const Stage: React.FC<{
  sourceLabel?: string;
  children: React.ReactNode;
}> = ({sourceLabel, children}) => {
  const {palette, watermark_text: watermark} = useBrand();
  return (
    <AbsoluteFill style={{background: palette.bg}}>
      <AbsoluteFill
        style={{
          padding: `${SAFE_AREA.top}px ${SAFE_AREA.side}px ${SAFE_AREA.bottom}px`,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'flex-start',
          justifyContent: 'center',
          fontFamily: SANS,
          color: palette.text,
          textAlign: 'left',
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
            textAlign: 'left',
          }}
        >
          {`Source: ${sourceLabel}`}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
