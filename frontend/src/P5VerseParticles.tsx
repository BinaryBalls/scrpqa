import { useEffect, useRef } from 'react';
import p5 from 'p5';

interface Props {
  trigger: boolean; // true when verse is cited
}

export default function P5VerseParticles({ trigger }: Props) {
  const canvasRef = useRef<HTMLDivElement>(null);
  const p5Ref = useRef<p5 | null>(null);

  useEffect(() => {
    if (!canvasRef.current) return;

    const sketch = (s: p5) => {
      const particles: any[] = [];
      let active = false;

      const burst = () => {
        active = true;
        particles.length = 0;
        const cx = s.width / 2;
        const cy = s.height / 2;
        for (let i = 0; i < 30; i++) {
          const angle = (i / 30) * s.TWO_PI + Math.random() * 0.3;
          const speed = Math.random() * 4 + 1;
          particles.push({
            x: cx, y: cy,
            vx: Math.cos(angle) * speed,
            vy: Math.sin(angle) * speed,
            size: Math.random() * 5 + 2,
            alpha: 100,
            hue: 35 + Math.random() * 20,
            life: 1.0,
          });
        }
      };

      // Expose burst to parent
      (s as any).triggerBurst = burst;

      s.setup = () => {
        const canvas = s.createCanvas(200, 60);
        canvas.parent(canvasRef.current!);
        canvas.style('position', 'absolute');
        canvas.style('top', '0');
        canvas.style('right', '0');
        canvas.style('pointer-events', 'none');
        s.colorMode(s.HSB, 360, 100, 100, 100);
      };

      s.draw = () => {
        s.clear();
        if (!active) return;

        let allDead = true;
        particles.forEach(p => {
          if (p.life <= 0) return;
          allDead = false;

          p.x += p.vx;
          p.y += p.vy;
          p.vy += 0.1; // gravity
          p.vx *= 0.97;
          p.life -= 0.03;
          p.alpha = p.life * 100;

          s.noStroke();
          s.fill(p.hue, 80, 100, p.alpha * 0.4);
          s.circle(p.x, p.y, p.size * 2);
          s.fill(p.hue, 90, 100, p.alpha);
          s.circle(p.x, p.y, p.size);
        });

        if (allDead) active = false;
      };
    };

    p5Ref.current = new p5(sketch);
    return () => { if (p5Ref.current) p5Ref.current.remove(); };
  }, []);

  useEffect(() => {
    if (trigger && p5Ref.current) {
      (p5Ref.current as any).triggerBurst?.();
    }
  }, [trigger]);

  return (
    <div ref={canvasRef} style={{
      position: 'absolute', top: 0, right: 0,
      width: '200px', height: '60px',
      pointerEvents: 'none', zIndex: 10,
    }} />
  );
}