# SPEC — বিসমিল্লাহ কার্টুন (Bismillah cartoon short)

GOAL:    The viewer (Bengali-speaking kids/parents) feels that saying Bismillah before eating is
         easy, warm and blessed — and starts doing it today.
OUTPUT:  HyperFrames, 1080×1920 (9:16, Facebook Reel), 30 fps
TIME:    42.0 s × 30 fps = 1260 frames; voice 41.09 s, captions 0.12–40.76 s (12 groups from TTS SRT)

LOOK:
- Medium: flat 2D vector cartoon, thick 6 px ink outlines (#4A3728), soft flat drop shadows
  (offset 8 px, blur 0, opacity 0.12), light from upper left.
- Ground: warm classroom. Wall #FBE7C6, wainscot #E0A961, floor #EAC89A with plank lines,
  blackboard #2F5D50 with chalk #F7F1E3, window sky #BEE3F0, sun #FFD766.
- Ink: #4A3728. Accent: green #3E9B6C (clothes, board frame, du'a card) — one focus per beat.
  Secondary warm: #F4A261 (tiffin, food), #E9803F (friend's shirt).
- Faces: Nafis skin #F0C29A, hair #3B2B20, green shirt #4CAF7D, white kufi cap.
  Ustad: skin #E5B08A, white panjabi #FBF7EF, white beard #E8E4DC, white cap, round glasses.
- Type: Noto Sans Bengali (asset, variable). Display weight 800; captions 700.
  Caption card: white 0.95, radius 26, text #3A2E2A, bottom edge y ≤ 1248.
- No glow, no gradients, no dark voids. Flat colour fills only.

OBJECTS:
- Classroom: blackboard with chalk "বিসমিল্লাহ", wall clock, window with sun, two long desks,
  tiffin boxes (steel carrier: stacked ellipses + handle), water bottle, books.
- Nafis: round head, blinkable eyes, eyebrow mood, 4 mouth states (flat/smile/open/O),
  arms from shoulders (rotate), tiffin + roti in hand.
- Ustad: taller, beard, cap, glasses, open-palm stop hand, teaching gestures, speech bubbles.
- Du'a card: flat white card, green border, Arabic بسم الله (Noto Naskh Arabic) + Bengali gloss.

MOTION:
- Enter: back.out(1.6), 0.35 s. Exit: power2.in, 0.2 s. Camera: linear 1.00→1.06 push per scene.
- Bubbles: pop 0.4 s back.out(1.7) with 6° overshoot wobble; hard kill on hide.
- Blink: 0.1 s scaleY 0.15, seeded every 2.5–4 s. Talk: mouth scaleY 0.35–1.0 cycle 0.16 s
  while that character's line is narrated.
- Cut every 3–7 s; one hero move per shot; secondary moves 50–70% distance, 150 ms later.

SHOTS (root time):
1. 0.00–3.66   Classroom wide. Kids' tiffins pop up staggered; clock at 1:00 (lunch). Push-in.
2. 3.66–8.26   Nafis at desk, roti rising to mouth, mouth opens. Anticipation hold at 7.4.
3. 8.26–14.90  Ustad steps in behind, palm out; bubble "নাফিস, একটু থামো তো!"; Nafis freezes.
4. 14.90–21.58 Nafis turns, eyebrows up; bubble "শুরুতে কিছু না বললে কি সমস্যা?"; Ustad smiles.
5. 21.58–35.08 Ustad teaches; du'a card بسم الله slides up; sun-ray burst on "বিসমিল্লাহ".
6. 35.08–42.00 Nafis right hand forward, sparkle "বিসমিল্লাহ!", bites; friend thumbs-up;
               40.8–42.0 end card: بسم الله أَوَّلَهُ وَآخِرَهُ + Bengali line.
Sound: voice (TTS) full length; soft warm chord pad (C–Am–F–G) −24 dB under voice,
       1 s fade-in, 2 s fade-out.

BANNED: dark voids, glow/bloom/neon, gradients, purple/blue meshes, glass cards, cream+serif
        default, everything fading in at once, logo corner dock, caption over faces.

QA: frames 0.5, 5, 10, 17, 25, 33, 38, 41.5 — faces inside safe band (y 288–1248, x 120–888),
    captions legible on card, no bubble over a face, end card centred.
