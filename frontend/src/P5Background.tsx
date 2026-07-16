import { useEffect, useRef } from 'react';
import p5 from 'p5';

interface FloatingOm {
  x: number;
  y: number;
  size: number;
  speed: number;
  alpha: number;
  rotation: number;
  rotSpeed: number;
  drift: number;
  driftSpeed: number;
  side: 'left' | 'right';
}

export default function P5Background() {
  const canvasRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!canvasRef.current) return;

    const sketch = (s: p5) => {
      const oms: FloatingOm[] = [];
      const NUM_OMS = 12;
      let time = 0;

      s.setup = () => {
        const canvas = s.createCanvas(window.innerWidth, window.innerHeight);
        canvas.parent(canvasRef.current!);
        canvas.style('position', 'absolute');
        canvas.style('top', '0');
        canvas.style('left', '0');
        canvas.style('z-index', '0');
        s.textFont('serif');

        // Create floating Om symbols on left and right sides only
        for (let i = 0; i < NUM_OMS; i++) {
          const side = i < NUM_OMS / 2 ? 'left' : 'right';
          oms.push({
            x: side === 'left'
              ? s.random(20, s.width * 0.25)
              : s.random(s.width * 0.75, s.width - 20),
            y: s.random(50, s.height - 50),
            size: s.random(24, 80),
            speed: s.random(0.2, 0.6),
            alpha: s.random(15, 45),
            rotation: s.random(s.TWO_PI),
            rotSpeed: s.random(-0.003, 0.003),
            drift: s.random(s.TWO_PI),
            driftSpeed: s.random(0.005, 0.015),
            side,
          });
        }
      };

      s.draw = () => {
        s.clear();
        time += 0.01;

        oms.forEach(om => {
          // Gentle floating motion
          om.y -= om.speed * 0.3;
          om.rotation += om.rotSpeed;
          om.drift += om.driftSpeed;
          const driftX = Math.sin(om.drift) * 15;

          // Reset when floated off screen
          if (om.y < -100) {
            om.y = s.height + 50;
            om.x = om.side === 'left'
              ? s.random(20, s.width * 0.25)
              : s.random(s.width * 0.75, s.width - 20);
          }

          // Pulse alpha
          const pulseAlpha = om.alpha + Math.sin(time * 1.5 + om.drift) * 8;

          s.push();
          s.translate(om.x + driftX, om.y);
          s.rotate(om.rotation);

          // Outer glow
          s.noStroke();
          s.fill(212, 168, 67, pulseAlpha * 0.15);
          s.textSize(om.size * 1.4);
          s.textAlign(s.CENTER, s.CENTER);
          s.text('ॐ', 2, 2);

          // Main Om
          s.fill(212, 168, 67, pulseAlpha);
          s.textSize(om.size);
          s.text('ॐ', 0, 0);

          s.pop();
        });

        // Subtle particles floating around
        for (let i = 0; i < 3; i++) {
          if (Math.random() < 0.3) {
            const side = Math.random() < 0.5 ? 'left' : 'right';
            const x = side === 'left'
              ? Math.random() * s.width * 0.25
              : s.width * 0.75 + Math.random() * s.width * 0.25;
            s.noStroke();
            s.fill(212, 168, 67, Math.random() * 20 + 5);
            s.circle(x, Math.random() * s.height, Math.random() * 3 + 1);
          }
        }
      };

      s.windowResized = () => {
        s.resizeCanvas(window.innerWidth, window.innerHeight);
      };
    };

    const p5Instance = new p5(sketch);
    return () => p5Instance.remove();
  }, []);

  return <div ref={canvasRef} style={{ position: 'absolute', inset: 0, zIndex: 0 }} />;
}