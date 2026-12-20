import React from 'react';
import {AbsoluteFill, interpolate, Sequence, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/google-fonts/NotoSansBengali';
import {SceneTree} from './scenes/SceneTree';
import {SceneShop} from './scenes/SceneShop';
import {SceneDastarkhwan} from './scenes/SceneDastarkhwan';
import {SceneNight} from './scenes/SceneNight';

const {fontFamily} = loadFont();

export type Shot = {
  id: string;
  from: number; // frames at 30fps
  durationInFrames: number;
  scene: 'tree' | 'shop' | 'dastarkhwan' | 'night';
  camera: {startScale: number; endScale: number; startX: number; endX: number};
  subtitle: string;
};

// 5 minutes = 9000 frames @ 30fps (no background audio attached)
export const SHOTS: Shot[] = [
  {
    id: 's1_tree_wide',
    from: 0,
    durationInFrames: 900,
    scene: 'tree',
    camera: {startScale: 1.0, endScale: 1.12, startX: 0, endX: -40},
    subtitle: 'বলটা গাছের ডালে আটকায়া গেছে! কেমনে নামামু?',
  },
  {
    id: 's2_shop_handover',
    from: 900,
    durationInFrames: 1800,
    scene: 'shop',
    camera: {startScale: 1.04, endScale: 1.15, startX: 30, endX: -20},
    subtitle: 'আমানত ফিরাইয়া দিলে দোকানদার চাচা খুশি হইলো।',
  },
  {
    id: 's3_dastarkhwan',
    from: 2700,
    durationInFrames: 2700,
    scene: 'dastarkhwan',
    camera: {startScale: 1.02, endScale: 1.1, startX: -20, endX: 25},
    subtitle: 'বিসমিল্লাহ কইয়া ডান হাত দিয়া খাওনের আদব।',
  },
  {
    id: 's4_night_window',
    from: 5400,
    durationInFrames: 3600,
    scene: 'night',
    camera: {startScale: 1.05, endScale: 1.18, startX: 0, endX: 0},
    subtitle: 'ভালো কথা, সৎ কাম আর সুন্দর ব্যবহারই আসল বড়ত্ব।',
  },
];

const SCENES = {
  tree: SceneTree,
  shop: SceneShop,
  dastarkhwan: SceneDastarkhwan,
  night: SceneNight,
};

const ShotView: React.FC<{shot: Shot}> = ({shot}) => {
  const frame = useCurrentFrame();
  const progress = Math.min(Math.max(frame / shot.durationInFrames, 0), 1);

  const scale = interpolate(progress, [0, 1], [shot.camera.startScale, shot.camera.endScale]);
  const translateX = interpolate(progress, [0, 1], [shot.camera.startX, shot.camera.endX]);
  const bobY = Math.sin(frame / 10) * 6;

  const Scene = SCENES[shot.scene];

  return (
    <AbsoluteFill style={{backgroundColor: '#14171c', overflow: 'hidden'}}>
      <div
        style={{
          width: '100%',
          height: '100%',
          transform: `translate3d(${translateX}px, ${bobY}px, 0) scale(${scale})`,
          transformOrigin: 'center center',
        }}
      >
        <Scene />
      </div>

      <div
        style={{
          position: 'absolute',
          bottom: 56,
          left: '50%',
          transform: 'translateX(-50%)',
          background: 'rgba(0, 0, 0, 0.72)',
          color: '#fff',
          padding: '18px 36px',
          borderRadius: 14,
          fontSize: 52,
          fontFamily,
          maxWidth: '86%',
          textAlign: 'center',
        }}
      >
        {shot.subtitle}
      </div>
    </AbsoluteFill>
  );
};

export const IslamicCartoon1080p: React.FC = () => {
  return (
    <AbsoluteFill>
      {SHOTS.map((shot) => (
        <Sequence key={shot.id} from={shot.from} durationInFrames={shot.durationInFrames} name={shot.id}>
          <ShotView shot={shot} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
