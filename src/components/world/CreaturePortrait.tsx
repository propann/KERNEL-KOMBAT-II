// Portrait d'une créature sauvage : sa pose de repos, prise dans la planche rpg_creatures.
import { useEffect, useRef } from 'react';
import { drawSpriteFrame, loadSpriteSheet } from '../../engine/spriteManifestLoader';

export function CreaturePortrait({ skin, size }: { skin: string; size: number }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    let alive = true;
    void loadSpriteSheet('rpg_creatures').then((sheet) => {
      const ctx = canvas.current?.getContext('2d');
      const pose = sheet.manifest.tags[skin];
      if (!alive || !ctx || !pose) return;
      ctx.clearRect(0, 0, size, size);
      drawSpriteFrame(ctx, sheet, pose.from, 0, 0, size, size);
    }).catch(() => { /* le nom reste affiché */ });
    return () => { alive = false; };
  }, [skin, size]);
  return <canvas ref={canvas} width={size} height={size} aria-hidden="true" className="bg-[#0b1325]" />;
}
