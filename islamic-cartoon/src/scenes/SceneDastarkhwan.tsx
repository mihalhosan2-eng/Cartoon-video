import React from 'react';
import {useCurrentFrame} from 'remotion';
import {SeatedPerson} from '../characters';

const Steam: React.FC<{x: number; y: number; frame: number; offset?: number}> = ({x, y, frame, offset = 0}) => {
  const t = (frame / 40 + offset) % 1;
  return (
    <path
      d={`M ${x} ${y} q -12 -20 0 -40 q 12 -20 0 -40`}
      stroke="#ffffff"
      strokeWidth={7}
      fill="none"
      strokeLinecap="round"
      opacity={(1 - t) * 0.7}
      transform={`translate(0 ${-t * 50})`}
    />
  );
};

const Plate: React.FC<{x: number; y: number; rx?: number}> = ({x, y, rx = 80}) => (
  <g>
    <ellipse cx={x} cy={y} rx={rx} ry={rx * 0.32} fill="#ecf0f1" />
    <ellipse cx={x} cy={y - 6} rx={rx * 0.8} ry={rx * 0.24} fill="#ffffff" />
    <ellipse cx={x} cy={y - 12} rx={rx * 0.45} ry={rx * 0.16} fill="#f5e1a4" />
    <circle cx={x - 14} cy={y - 16} r={7} fill="#e67e22" />
    <circle cx={x + 12} cy={y - 12} r={6} fill="#27ae60" />
  </g>
);

export const SceneDastarkhwan: React.FC = () => {
  const frame = useCurrentFrame();
  const eatCycle = (Math.sin(frame / 18) + 1) / 2;
  const kidArm = 20 + eatCycle * 115;
  const lanternFlicker = 0.85 + Math.sin(frame / 6) * 0.1;

  return (
    <svg viewBox="0 0 1920 1080" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
      <defs>
        <linearGradient id="duskSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#5b2c6f" />
          <stop offset="55%" stopColor="#b95c50" />
          <stop offset="100%" stopColor="#f0a35e" />
        </linearGradient>
        <radialGradient id="lanternGlow">
          <stop offset="0%" stopColor="#ffdf6b" stopOpacity={0.8} />
          <stop offset="100%" stopColor="#ffdf6b" stopOpacity={0} />
        </radialGradient>
      </defs>
      <rect width={1920} height={1080} fill="url(#duskSky)" />
      <circle cx={1600} cy={150} r={60} fill="#f8f9f9" opacity={0.9} />
      <circle cx={1580} cy={140} r={60} fill="#5b2c6f" opacity={0.35} />
      {[220, 420, 700, 950, 1250].map((x, i) => (
        <circle key={x} cx={x} cy={90 + (i % 3) * 60} r={3.5} fill="#fff" opacity={0.4 + 0.6 * Math.abs(Math.sin(frame / 15 + i * 2))} />
      ))}

      <path d="M 0 640 Q 480 560 960 620 Q 1440 680 1920 600 L 1920 1080 L 0 1080 Z" fill="#3d2b1f" />
      <path d="M 0 700 Q 480 630 960 680 Q 1440 730 1920 660 L 1920 1080 L 0 1080 Z" fill="#4e3626" />

      <g transform="translate(1700 620)">
        <circle r={190} fill="url(#lanternGlow)" opacity={lanternFlicker} />
        <rect x={-6} y={-190} width={12} height={40} fill="#4e3626" />
        <path d="M -34 -150 L 34 -150 L 44 -60 L -44 -60 Z" fill="#f39c12" stroke="#7d6608" strokeWidth={5} />
        <rect x={-30} y={-156} width={60} height={12} rx={4} fill="#7d6608" />
        <ellipse cx={0} cy={-100} rx={16} ry={26} fill="#fff3b0" opacity={lanternFlicker} />
      </g>

      <g>
        <ellipse cx={960} cy={920} rx={640} ry={150} fill="#e8d8b0" />
        <ellipse cx={960} cy={920} rx={640} ry={150} fill="none" stroke="#b59a6a" strokeWidth={10} />
        <ellipse cx={960} cy={920} rx={560} ry={120} fill="none" stroke="#b59a6a" strokeWidth={4} strokeDasharray="18 14" />
      </g>

      <SeatedPerson x={420} y={880} scale={1.15} body="#2c3e50" cap />
      <SeatedPerson x={1500} y={880} scale={1.15} flip body="#8e44ad" hijab />
      <SeatedPerson x={960} y={1010} scale={1.0} body="#27ae60" eatingArm={kidArm} />

      <Plate x={700} y={860} />
      <Plate x={1220} y={860} />
      <Plate x={960} y={950} rx={95} />
      <g>
        <ellipse cx={520} cy={940} rx={70} ry={24} fill="#ecf0f1" />
        <path d="M 450 940 Q 520 880 590 940 Z" fill="#ecf0f1" />
        <ellipse cx={520} cy={906} rx={52} ry={14} fill="#a04000" />
        <Steam x={520} y={880} frame={frame} />
      </g>
      <g>
        <ellipse cx={1400} cy={940} rx={70} ry={24} fill="#ecf0f1" />
        <path d="M 1330 940 Q 1400 880 1470 940 Z" fill="#ecf0f1" />
        <ellipse cx={1400} cy={906} rx={52} ry={14} fill="#a04000" />
        <Steam x={1400} y={880} frame={frame} offset={0.5} />
      </g>
      <Steam x={700} y={810} frame={frame} offset={0.25} />
      <Steam x={1220} y={810} frame={frame} offset={0.75} />
      <Steam x={960} y={890} frame={frame} offset={0.1} />

      <g transform="translate(960 1010)">
        <ellipse cx={86} cy={-52} rx={26} ry={12} fill="#f5e1a4" opacity={eatCycle > 0.8 ? 1 : 0} />
      </g>
    </svg>
  );
};
