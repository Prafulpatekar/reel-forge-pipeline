import React from 'react';
import type {Scene} from '../schema/render-props';
import {Code} from './Code';
import {Compare} from './Compare';
import {Headline} from './Headline';
import {Hook} from './Hook';
import {Issue} from './Issue';
import {List} from './List';
import {Outro} from './Outro';
import {Stat} from './Stat';
import {Steps} from './Steps';

type TemplateName = Scene['template'];

export type Templates = {
  [Name in TemplateName]: React.FC<{scene: Extract<Scene, {template: Name}>}>;
};

export const templates: Templates = {
  hook: Hook,
  headline: Headline,
  stat: Stat,
  issue: Issue,
  list: List,
  compare: Compare,
  code: Code,
  steps: Steps,
  outro: Outro,
};

// Picks the template for a validated scene. The cast is safe because `templates` is keyed by the
// same `template` discriminator that narrows the scene type.
export const TemplateScene: React.FC<{scene: Scene}> = ({scene}) => {
  const Component = templates[scene.template] as React.FC<{scene: Scene}>;
  return React.createElement(Component, {scene});
};
