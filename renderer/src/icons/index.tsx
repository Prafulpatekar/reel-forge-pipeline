import React from 'react';
import type {IssueScene} from '../schema/render-props';

export type IconName = IssueScene['icon'];

// Line icons on a 64 x 64 grid. Strokes use the `color` prop; small solid details use `fill`.
const SHAPES: Record<IconName, (color: string) => React.ReactNode> = {
  alert: (color) => (
    <>
      <path d="M32 6 L60 56 H4 Z" />
      <path d="M32 24 V38" />
      <circle cx="32" cy="47" r="3" fill={color} stroke="none" />
    </>
  ),
  bug: () => (
    <>
      <ellipse cx="32" cy="38" rx="14" ry="18" />
      <circle cx="32" cy="15" r="7" />
      <path d="M32 22 V56 M18 30 H8 M18 40 H6 M18 50 H8 M46 30 H56 M46 40 H58 M46 50 H56" />
      <path d="M28 9 L23 3 M36 9 L41 3" />
    </>
  ),
  clock: () => (
    <>
      <circle cx="32" cy="32" r="26" />
      <path d="M32 18 V32 L42 38" />
    </>
  ),
  door: (color) => (
    <>
      <rect x="16" y="6" width="32" height="52" rx="2" />
      <path d="M8 58 H56" />
      <circle cx="40" cy="34" r="3" fill={color} stroke="none" />
    </>
  ),
  globe: () => (
    <>
      <circle cx="32" cy="32" r="26" />
      <ellipse cx="32" cy="32" rx="11" ry="26" />
      <path d="M6 32 H58 M10 19 H54 M10 45 H54" />
    </>
  ),
  key: () => (
    <>
      <circle cx="18" cy="32" r="11" />
      <path d="M29 32 H58 M50 32 V43 M41 32 V40" />
    </>
  ),
  lock: (color) => (
    <>
      <rect x="12" y="28" width="40" height="30" rx="6" />
      <path d="M20 28 V20 A12 12 0 0 1 44 20 V28" />
      <circle cx="32" cy="42" r="4" fill={color} stroke="none" />
    </>
  ),
  memory: () => (
    <>
      <rect x="14" y="14" width="36" height="36" rx="4" />
      <rect x="24" y="24" width="16" height="16" rx="2" />
      <path d="M22 6 V14 M32 6 V14 M42 6 V14 M22 50 V58 M32 50 V58 M42 50 V58" />
      <path d="M6 22 H14 M6 32 H14 M6 42 H14 M50 22 H58 M50 32 H58 M50 42 H58" />
    </>
  ),
  server: (color) => (
    <>
      <rect x="8" y="8" width="48" height="20" rx="4" />
      <rect x="8" y="36" width="48" height="20" rx="4" />
      <circle cx="18" cy="18" r="3" fill={color} stroke="none" />
      <circle cx="18" cy="46" r="3" fill={color} stroke="none" />
      <path d="M30 18 H48 M30 46 H48" />
    </>
  ),
  shield: () => (
    <>
      <path d="M32 4 L56 14 V34 C56 50 45 58 32 62 C19 58 8 50 8 34 V14 Z" />
      <path d="M22 33 L30 41 L44 24" />
    </>
  ),
};

export const Icon: React.FC<{name: IconName; size: number; color: string}> = ({
  name,
  size,
  color,
}) => (
  <svg
    width={size}
    height={size}
    viewBox="0 0 64 64"
    fill="none"
    stroke={color}
    strokeWidth={5}
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    {SHAPES[name](color)}
  </svg>
);
