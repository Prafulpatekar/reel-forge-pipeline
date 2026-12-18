// List and steps items enter one after another, this many frames apart.
export const STAGGER_FRAMES = 12;
export const FIRST_ITEM = 12;

export const itemStart = (index: number): number => FIRST_ITEM + index * STAGGER_FRAMES;
