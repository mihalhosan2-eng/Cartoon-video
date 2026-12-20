import React from 'react';
import {useCurrentFrame} from 'remotion';

const STARS = [
  {x: 120, y: 120, r: 3}, {x: 300, y: 220, r: 2.5}, {x: 480, y: 90, r: 3.5}, {x: 650, y: 180, r: 2},
  {x: 820, y: 110, r: 3}, {x: 1000, y: 200, r: 2.5}, {x: 1180, y: 80, r: 3}, {x: 1350, y: 190, r: 2},
  {x: 1520, y: 120, r: 3.5}, {x: 1750, y: 210, r: 2.5}, {x: 1860, y: 100, r: 3}, {x: 200, y: 350, r: 2},
  {x: 560, y: 320, r: 2.5}, {x: 900, y: 350, r: 2}, {x: 1280, y: 330, r: 3}, {x: 1660, y: 360, r: 2},
];

export const SceneNight: React.FC = () => {
  const frame = useCurrentFrame();
  const shooting = (frame % 300) / 300;
  const shootingVisible = frame % 300 < 40;

  return (
    <svg viewBox="0 0 1920 1080" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
      <defs>
        <linearGradient id="nightSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#0b1026" />
          <stop offset="100%" stopColor="#1b2a4a" />
        </linearGradient>
        <radialGradient id="windowGlow">
          <stop offset="0%" stopColor="#ffd969" stopOpacity={0.55} />
          <stop offset="100%" stopColor="#ffd969" stopOpacity={0} />
        </radialGradient>
      </defs>
      <rect width={1920} height={1080} fill="url(#nightSky)" />

      {STARS.map((s, i) => (
        <circle key={i} cx={s.x} cy={s.y} r={s.r} fill="#fff" opacity={0.35 + 0.65 * Math.abs(Math.sin(frame / 12 + i * 1.7))} />
      ))}

      <g transform="translate(1560 200)">
        <circle r={90} fill="#f4f6e8" />
        <circle cx={-34} cy={-20} r={90} fill="#0b1026" />
        <circle r={130} fill="#f4f6e8" opacity={0.08} />
      </g>

      {shootingVisible && (
        <g opacity={1 - shooting * 2.5}>
          <path d={`M ${200 + shooting * 900} ${120 + shooting * 200} l -90 -40`} stroke="#fff" strokeWidth={4} strokeLinecap="round" />
          <circle cx={200 + shooting * 900} cy={120 + shooting * 200} r={5} fill="#fff" />
        </g>
      )}

      <path d="M 0 820 Q 480 760 960 800 Q 1440 840 1920 780 L 1920 1080 L 0 1080 Z" fill="#0d1526" />

      <g>
        <rect x={560} y={480} width={800} height={420} fill="#141d33" />
        <path d="M 520 480 L 960 300 L 1400 480 Z" fill="#0d1526" />
        <rect x={1180} y={330} width={70} height={140} fill="#141d33" />
        <rect x={1170} y={318} width={90} height={20} rx={6} fill="#0d1526" />
      </g>

      <g>
        <circle cx={960} cy={700} r={330} fill="url(#windowGlow)" />
        <rect x={790} y={560} width={340} height={280} rx={10} fill="#ffd969" />
        <g fill="#3a2c14">
          <circle cx={880} cy={680} r={34} />
          <path d="M 830 840 L 840 740 Q 880 706 920 740 L 930 840 Z" />
          <circle cx={1040} cy={700} r={30} />
          <path d="M 996 840 L 1004 756 Q 1040 726 1076 756 L 1084 840 Z" />
          <circle cx={960} cy={740} r={24} />
          <path d="M 924 840 L 930 790 Q 960 764 990 790 L 996 840 Z" />
        </g>
        <rect x={790} y={560} width={340} height={280} rx={10} fill="none" stroke="#3a2c14" strokeWidth={16} />
        <line x1={960} y1={560} x2={960} y2={840} stroke="#3a2c14" strokeWidth={12} />
        <line x1={790} y1={700} x2={1130} y2={700} stroke="#3a2c14" strokeWidth={12} />
      </g>

      <g fill="#0d1526">
        <ellipse cx={300} cy={960} rx={220} ry={60} />
        <ellipse cx={1650} cy={980} rx={260} ry={70} />
      </g>
      <g transform="translate(330 940)">
        <circle cx={0} cy={-150} r={44} fill="#0d1526" />
        <path d="M -40 -110 Q 0 -130 40 -110 L 52 0 L -52 0 Z" fill="#0d1526" />
        <path d="M 40 -96 L 96 -150" stroke="#0d1526" strokeWidth={20} strokeLinecap="round" />
      </g>
    </svg>
  );
};
