import React from 'react';
import {Composition} from 'remotion';
import {IslamicCartoon1080p} from './IslamicCartoon';

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="IslamicCartoon1080p"
      component={IslamicCartoon1080p}
      durationInFrames={9000}
      fps={30}
      width={1920}
      height={1080}
    />
  );
};
