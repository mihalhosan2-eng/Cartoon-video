import React from 'react';

export const SKIN = '#f1c27d';
export const SKIN_DARK = '#d9a05b';

type ArmProps = {
  /** degrees, 0 = arm hanging down, negative = raised forward, ~140-165 = hand to head/mouth */
  angle: number;
};

export const Kid: React.FC<{
  x: number;
  y: number;
  scale?: number;
  kurta?: string;
  lookUp?: boolean;
  happy?: boolean;
  rightArm?: ArmProps;
  leftArm?: ArmProps;
}> = ({x, y, scale = 1, kurta = '#2980b9', lookUp = false, happy = false, rightArm = {angle: 0}, leftArm = {angle: 0}}) => {
  return (
    <g transform={`translate(${x} ${y}) scale(${scale})`}>
      <rect x={-32} y={-80} width={26} height={80} rx={12} fill="#34495e" />
      <rect x={6} y={-80} width={26} height={80} rx={12} fill="#34495e" />
      <ellipse cx={-19} cy={-4} rx={24} ry={10} fill="#222" />
      <ellipse cx={19} cy={-4} rx={24} ry={10} fill="#222" />
      <path d="M -48 -80 L -40 -200 Q 0 -220 40 -200 L 48 -80 Q 0 -64 -48 -80 Z" fill={kurta} />
      <g transform={`rotate(${leftArm.angle} -44 -190)`}>
        <rect x={-58} y={-190} width={20} height={112} rx={10} fill={kurta} />
        <circle cx={-48} cy={-76} r={13} fill={SKIN} />
      </g>
      <g transform={`rotate(${rightArm.angle} 44 -190)`}>
        <rect x={38} y={-190} width={20} height={112} rx={10} fill={kurta} />
        <circle cx={48} cy={-76} r={13} fill={SKIN} />
      </g>
      <g transform={lookUp ? 'rotate(-14 0 -252)' : undefined}>
        <circle cx={-56} cy={-250} r={10} fill={SKIN} />
        <circle cx={56} cy={-250} r={10} fill={SKIN} />
        <circle cx={0} cy={-252} r={56} fill={SKIN} />
        <path d="M -56 -258 Q -50 -318 0 -318 Q 50 -318 56 -258 Q 30 -294 0 -292 Q -30 -294 -56 -258 Z" fill="#222" />
        <circle cx={-20} cy={lookUp ? -268 : -258} r={6.5} fill="#222" />
        <circle cx={20} cy={lookUp ? -268 : -258} r={6.5} fill="#222" />
        <path d="M -30 -278 Q -20 -284 -10 -279" stroke="#222" strokeWidth={4} fill="none" strokeLinecap="round" />
        <path d="M 10 -279 Q 20 -284 30 -278" stroke="#222" strokeWidth={4} fill="none" strokeLinecap="round" />
        {happy ? (
          <path d="M -18 -230 Q 0 -210 18 -230" stroke="#a05a2c" strokeWidth={5} fill="none" strokeLinecap="round" />
        ) : (
          <path d="M -13 -236 Q 0 -226 13 -236" stroke="#a05a2c" strokeWidth={5} fill="none" strokeLinecap="round" />
        )}
      </g>
    </g>
  );
};

export const Uncle: React.FC<{
  x: number;
  y: number;
  scale?: number;
  happy?: boolean;
  wave?: number;
}> = ({x, y, scale = 1, happy = false, wave = 0}) => {
  return (
    <g transform={`translate(${x} ${y}) scale(${scale})`}>
      <path d="M -95 0 L -85 -150 Q 0 -190 85 -150 L 95 0 Z" fill="#f8f9f9" />
      <path d="M -12 -168 L 0 -140 L 12 -168" fill="#e74c3c" />
      <g transform={`rotate(${wave} 85 -140)`}>
        <rect x={75} y={-140} width={22} height={105} rx={11} fill="#f8f9f9" />
        <circle cx={86} cy={-30} r={14} fill={SKIN_DARK} />
      </g>
      <circle cx={0} cy={-238} r={62} fill={SKIN_DARK} />
      <path d="M -62 -244 Q -56 -308 0 -308 Q 56 -308 62 -244 Q 40 -276 0 -274 Q -40 -276 -62 -244 Z" fill="#bdc3c7" />
      <circle cx={-22} cy={happy ? -238 : -244} r={happy ? 7 : 6.5} fill={happy ? '#222' : '#222'} />
      {happy ? (
        <>
          <path d="M -32 -244 Q -22 -254 -12 -244" stroke="#222" strokeWidth={5} fill="none" strokeLinecap="round" />
          <path d="M 12 -244 Q 22 -254 32 -244" stroke="#222" strokeWidth={5} fill="none" strokeLinecap="round" />
        </>
      ) : (
        <>
          <circle cx={-22} cy={-244} r={6.5} fill="#222" />
          <circle cx={22} cy={-244} r={6.5} fill="#222" />
        </>
      )}
      <path d="M -34 -268 Q -22 -276 -10 -270" stroke="#7f8c8d" strokeWidth={5} fill="none" strokeLinecap="round" />
      <path d="M 10 -270 Q 22 -276 34 -268" stroke="#7f8c8d" strokeWidth={5} fill="none" strokeLinecap="round" />
      <path d="M -26 -214 Q -13 -200 0 -212 Q 13 -200 26 -214 Q 13 -222 0 -216 Q -13 -222 -26 -214 Z" fill="#5d4037" />
      {happy ? (
        <path d="M -20 -196 Q 0 -176 20 -196" stroke="#7a4a21" strokeWidth={5} fill="none" strokeLinecap="round" />
      ) : (
        <path d="M -14 -200 Q 0 -192 14 -200" stroke="#7a4a21" strokeWidth={5} fill="none" strokeLinecap="round" />
      )}
    </g>
  );
};

export const SeatedPerson: React.FC<{
  x: number;
  y: number;
  scale?: number;
  flip?: boolean;
  body?: string;
  hijab?: boolean;
  cap?: boolean;
  eatingArm?: number;
}> = ({x, y, scale = 1, flip = false, body = '#8e44ad', hijab = false, cap = false, eatingArm = 0}) => {
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -scale : scale} ${scale})`}>
      <ellipse cx={0} cy={-18} rx={95} ry={30} fill={body} />
      <path d="M -55 -20 Q -70 -120 -40 -160 Q 0 -185 40 -160 Q 70 -120 55 -20 Z" fill={body} />
      <g transform={`rotate(${eatingArm} 42 -140)`}>
        <rect x={34} y={-140} width={18} height={95} rx={9} fill={body} />
        <circle cx={43} cy={-40} r={12} fill={SKIN} />
      </g>
      <circle cx={0} cy={-205} r={48} fill={SKIN} />
      {hijab ? (
        <path d="M -52 -200 Q -58 -268 0 -268 Q 58 -268 52 -200 L 62 -130 Q 30 -150 24 -190 L -24 -190 Q -30 -150 -62 -130 Z" fill="#16a085" />
      ) : cap ? (
        <>
          <path d="M -48 -214 Q -44 -262 0 -262 Q 44 -262 48 -214 Q 20 -232 0 -230 Q -20 -232 -48 -214 Z" fill="#222" />
          <path d="M -30 -252 Q 0 -276 30 -252 L 24 -238 Q 0 -254 -24 -238 Z" fill="#27ae60" />
        </>
      ) : (
        <path d="M -48 -216 Q -42 -262 0 -262 Q 42 -262 48 -216 Q 20 -236 0 -234 Q -20 -236 -48 -216 Z" fill="#222" />
      )}
      <circle cx={-16} cy={-208} r={5.5} fill="#222" />
      <circle cx={16} cy={-208} r={5.5} fill="#222" />
      <path d="M -12 -184 Q 0 -174 12 -184" stroke="#a05a2c" strokeWidth={4.5} fill="none" strokeLinecap="round" />
    </g>
  );
};

export const Heart: React.FC<{x: number; y: number; scale?: number; opacity?: number}> = ({x, y, scale = 1, opacity = 1}) => (
  <path
    d="M 0 6 C -14 -6 -22 -16 -14 -26 C -8 -33 0 -28 0 -20 C 0 -28 8 -33 14 -26 C 22 -16 14 -6 0 6 Z"
    fill="#e74c3c"
    opacity={opacity}
    transform={`translate(${x} ${y}) scale(${scale})`}
  />
);
