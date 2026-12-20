import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {Heart, Kid, Uncle} from '../characters';

const Jar: React.FC<{x: number; y: number; color: string; h?: number}> = ({x, y, color, h = 90}) => (
  <g>
    <rect x={x} y={y - h} width={54} height={h} rx={12} fill={color} />
    <rect x={x + 6} y={y - h - 14} width={42} height={18} rx={6} fill="#7f8c8d" />
    <rect x={x + 8} y={y - h * 0.55} width={38} height={h * 0.4} rx={6} fill="#ffffff" opacity={0.35} />
  </g>
);

export const SceneShop: React.FC = () => {
  const frame = useCurrentFrame();
  const handover = interpolate(frame, [30, 150], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const happy = frame > 150;
  const walletX = interpolate(handover, [0, 1], [762, 1150]);
  const walletY = interpolate(handover, [0, 1], [780, 700]) - Math.sin(handover * Math.PI) * 60;
  const kidArm = interpolate(frame, [0, 30], [0, -70], {extrapolateRight: 'clamp'});
  const walletOpacity = interpolate(frame, [20, 40, 150, 200], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const wave = happy ? Math.sin(frame / 6) * 25 - 140 : 0;
  const sparkle = (Math.sin(frame / 4) + 1) / 2;

  return (
    <svg viewBox="0 0 1920 1080" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
      <rect width={1920} height={1080} fill="#f9ecd9" />
      <rect y={820} width={1920} height={260} fill="#d9b98a" />
      <rect y={820} width={1920} height={14} fill="#c49a6c" />

      <g>
        <rect x={120} y={180} width={700} height={330} rx={10} fill="#a04000" />
        <rect x={140} y={200} width={660} height={290} rx={6} fill="#dc9a54" />
        <rect x={140} y={330} width={660} height={18} fill="#a04000" />
        <Jar x={180} y={330} color="#e74c3c" h={80} />
        <Jar x={280} y={330} color="#27ae60" h={100} />
        <Jar x={380} y={330} color="#8e44ad" h={70} />
        <Jar x={480} y={330} color="#2980b9" h={95} />
        <Jar x={580} y={330} color="#f39c12" h={75} />
        <Jar x={680} y={330} color="#16a085" h={90} />
        <Jar x={220} y={510} color="#d35400" h={85} />
        <Jar x={340} y={510} color="#2c3e50" h={70} />
        <Jar x={460} y={510} color="#c0392b" h={95} />
        <Jar x={600} y={510} color="#7d6608" h={80} />
      </g>

      <g>
        <rect x={1080} y={180} width={700} height={330} rx={10} fill="#a04000" />
        <rect x={1100} y={200} width={660} height={290} rx={6} fill="#dc9a54" />
        <rect x={1100} y={330} width={660} height={18} fill="#a04000" />
        <Jar x={1140} y={330} color="#16a085" h={85} />
        <Jar x={1250} y={330} color="#e67e22" h={70} />
        <Jar x={1360} y={330} color="#2980b9" h={95} />
        <Jar x={1480} y={330} color="#8e44ad" h={75} />
        <Jar x={1600} y={330} color="#27ae60" h={90} />
        <Jar x={1200} y={510} color="#c0392b" h={80} />
        <Jar x={1330} y={510} color="#f1c40f" h={95} />
        <Jar x={1470} y={510} color="#2c3e50" h={70} />
        <Jar x={1610} y={510} color="#d35400" h={88} />
      </g>

      <g>
        <rect x={360} y={40} width={1200} height={110} rx={18} fill="#2c3e50" />
        <text x={960} y={118} textAnchor="middle" fontSize={72} fontWeight="bold" fill="#ffdf6b" fontFamily="sans-serif">দোকান ঘর</text>
        {Array.from({length: 16}).map((_, i) => (
          <path
            key={i}
            d={`M ${360 + i * 75} 150 a 37 37 0 0 0 75 0 Z`}
            fill={i % 2 === 0 ? '#e74c3c' : '#ffffff'}
          />
        ))}
        <rect x={360} y={140} width={1200} height={14} fill="#c0392b" />
      </g>

      <Uncle x={1240} y={700} scale={1.25} happy={happy} wave={wave} />

      <g>
        <rect x={830} y={700} width={640} height={230} rx={14} fill="#8d5a2b" />
        <rect x={810} y={676} width={680} height={40} rx={12} fill="#a06a35" />
      </g>

      <Kid x={560} y={980} scale={1.3} kurta="#27ae60" happy={happy} rightArm={{angle: kidArm}} />

      <g transform={`translate(${walletX} ${walletY}) rotate(${interpolate(handover, [0, 1], [-20, 0])})`} opacity={walletOpacity}>
        <rect x={-46} y={-30} width={92} height={60} rx={10} fill="#6d4c41" />
        <rect x={-46} y={-30} width={92} height={18} rx={8} fill="#8d6e63" />
        <circle cx={30} cy={4} r={8} fill="#ffd54f" />
      </g>

      {happy && (
        <g transform="translate(1240 330)">
          <circle r={46} fill="#fff" stroke="#e74c3c" strokeWidth={5} opacity={0.95} />
          <Heart x={0} y={16} scale={2.1} />
        </g>
      )}
      {happy &&
        [0, 1, 2].map((i) => {
          const t = ((frame / 90 + i * 0.33) % 1);
          return (
            <Heart
              key={i}
              x={1120 + i * 130 + Math.sin(frame / 20 + i) * 20}
              y={620 - t * 320}
              scale={1.1}
              opacity={1 - t}
            />
          );
        })}
      {happy && (
        <g transform={`translate(1150 640) scale(${0.6 + sparkle * 0.4})`} opacity={sparkle}>
          <path d="M 0 -30 L 8 -8 L 30 0 L 8 8 L 0 30 L -8 8 L -30 0 L -8 -8 Z" fill="#ffd54f" />
        </g>
      )}
    </svg>
  );
};
