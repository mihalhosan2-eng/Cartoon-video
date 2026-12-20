import React from 'react';
import {useCurrentFrame} from 'remotion';
import {Kid} from '../characters';

const Cloud: React.FC<{x: number; y: number; scale?: number}> = ({x, y, scale = 1}) => (
  <g transform={`translate(${x} ${y}) scale(${scale})`} fill="#ffffff" opacity={0.9}>
    <ellipse cx={0} cy={0} rx={70} ry={26} />
    <ellipse cx={-40} cy={8} rx={45} ry={20} />
    <ellipse cx={45} cy={8} rx={50} ry={22} />
    <ellipse cx={10} cy={-18} rx={40} ry={22} />
  </g>
);

const House: React.FC<{x: number; y: number; w: number; h: number; color: string; roof: string}> = ({x, y, w, h, color, roof}) => (
  <g>
    <rect x={x} y={y - h} width={w} height={h} fill={color} />
    <path d={`M ${x - 12} ${y - h} L ${x + w / 2} ${y - h - 60} L ${x + w + 12} ${y - h} Z`} fill={roof} />
    <rect x={x + w * 0.2} y={y - h * 0.65} width={w * 0.22} height={h * 0.3} fill="#fdf3d7" />
    <rect x={x + w * 0.58} y={y - h * 0.65} width={w * 0.22} height={h * 0.3} fill="#fdf3d7" />
    <rect x={x + w * 0.42} y={y - h * 0.35} width={w * 0.18} height={h * 0.35} fill="#6d4c41" />
  </g>
);

export const SceneTree: React.FC = () => {
  const frame = useCurrentFrame();
  const cloudX = (frame * 0.6) % 2400;
  const ballWiggle = Math.sin(frame / 7) * 5;
  const scratch = 150 + Math.sin(frame / 5) * 18;
  const bob = Math.sin(frame / 12) * 4;
  const birdX = (frame * 1.2) % 2200;

  return (
    <svg viewBox="0 0 1920 1080" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
      <defs>
        <linearGradient id="treeSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#6ec6f2" />
          <stop offset="100%" stopColor="#dff3fc" />
        </linearGradient>
      </defs>
      <rect width={1920} height={1080} fill="url(#treeSky)" />
      <circle cx={260} cy={170} r={85} fill="#ffdf6b" />
      <circle cx={260} cy={170} r={110} fill="#ffdf6b" opacity={0.25} />
      <Cloud x={cloudX - 200} y={170} />
      <Cloud x={cloudX * 0.7 + 500} y={260} scale={0.7} />
      <Cloud x={1400 - cloudX * 0.4} y={140} scale={1.2} />
      <g stroke="#5d6d7e" strokeWidth={6} fill="none" strokeLinecap="round">
        <path d={`M ${birdX} 300 q 15 -14 30 0 q 15 -14 30 0`} />
        <path d={`M ${birdX + 120} 340 q 12 -12 24 0 q 12 -12 24 0`} />
      </g>

      <House x={80} y={790} w={260} h={220} color="#f5b7b1" roof="#a93226" />
      <House x={380} y={790} w={230} h={180} color="#f9e79f" roof="#7d6608" />
      <House x={640} y={790} w={280} h={240} color="#a9dfbf" roof="#1e8449" />
      <House x={1560} y={790} w={250} h={200} color="#d7bde2" roof="#6c3483" />

      <rect y={780} width={1920} height={300} fill="#7bc86c" />
      <rect y={780} width={1920} height={18} fill="#5da354" />
      <ellipse cx={350} cy={950} rx={90} ry={18} fill="#6ab55e" />
      <ellipse cx={1100} cy={1010} rx={120} ry={22} fill="#6ab55e" />

      <g>
        <path d="M 1420 800 L 1400 480 L 1460 470 L 1470 800 Z" fill="#6d4c41" />
        <path d="M 1430 560 L 1330 430" stroke="#6d4c41" strokeWidth={26} strokeLinecap="round" />
        <path d="M 1440 520 L 1560 400" stroke="#6d4c41" strokeWidth={24} strokeLinecap="round" />
        <circle cx={1430} cy={330} r={150} fill="#2e8b57" />
        <circle cx={1290} cy={400} r={110} fill="#3aa76d" />
        <circle cx={1580} cy={390} r={120} fill="#27ae60" />
        <circle cx={1440} cy={220} r={110} fill="#34a853" />
        <circle cx={1350} cy={280} r={80} fill="#3aa76d" />
      </g>

      <g transform={`translate(${1318 + ballWiggle} ${352 + Math.abs(Math.sin(frame / 7)) * 4})`}>
        <circle r={46} fill="#ff7f30" />
        <path d="M -46 0 Q 0 -22 46 0 M -46 0 Q 0 22 46 0" stroke="#e67e22" strokeWidth={7} fill="none" />
        <circle r={46} fill="none" stroke="#d35400" strokeWidth={4} />
        <path d="M -70 -60 q -14 -10 -26 -2 M -76 -34 q -16 -4 -24 6" stroke="#555" strokeWidth={5} fill="none" strokeLinecap="round" />
      </g>

      <Kid x={620} y={940 + bob} scale={1.35} lookUp kurta="#2980b9" rightArm={{angle: scratch}} happy={false} />

      <g transform={`translate(620 ${450 + bob})`}>
        <circle r={54} fill="#ffffff" stroke="#2c3e50" strokeWidth={5} />
        <text x={0} y={22} textAnchor="middle" fontSize={72} fontWeight="bold" fill="#2c3e50" fontFamily="sans-serif">?</text>
        <path d="M -20 48 L -34 84 L 6 56 Z" fill="#ffffff" stroke="#2c3e50" strokeWidth={5} strokeLinejoin="round" />
      </g>
    </svg>
  );
};
