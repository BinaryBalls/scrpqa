import { useEffect, useRef } from 'react';
import p5 from 'p5';

export default function P5Loader() {
  const canvasRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!canvasRef.current) return;

    const sketch = (s: p5) => {
      let time = 0;
      const PETALS = 8;
      const RINGS = 3;
      const particles: any[] = [];

      s.setup = () => {
        const canvas = s.createCanvas(300, 300);
        canvas.parent(canvasRef.current!);
        s.colorMode(s.HSB, 360, 100, 100, 100);

        for (let ring = 0; ring < RINGS; ring++) {
          const count = (ring + 1) * 12;
          for (let i = 0; i < count; i++) {
            particles.push({
              ring,
              angle: (i / count) * s.TWO_PI,
              speed: (0.015 - ring * 0.003) * (ring % 2 === 0 ? 1 : -1),
              radius: 40 + ring * 35,
              size: 3 - ring * 0.5,
              hue: 42 + ring * 10,
              alpha: 80 - ring * 15,
              pulse: Math.random() * s.TWO_PI,
            });
          }
        }
      };

      s.draw = () => {
        s.clear();
        time += 0.02;
        const cx = s.width / 2;
        const cy = s.height / 2;

        // Lotus petals
        s.push();
        s.translate(cx, cy);
        s.noFill();
        for (let p = 0; p < PETALS; p++) {
          const angle = (p / PETALS) * s.TWO_PI + time * 0.1;
          s.push();
          s.rotate(angle);
          s.stroke(42, 60, 80, 20 + Math.sin(time + p) * 10);
          s.strokeWeight(1);
          s.ellipse(0, -20, 20, 40);
          s.pop();
        }

        // Rings
        for (let ring = 0; ring < RINGS; ring++) {
          s.stroke(42, 40, 70, 15 - ring * 3);
          s.strokeWeight(0.5);
          s.circle(0, 0, (40 + ring * 35) * 2);
        }

        // Radial lines
        for (let i = 0; i < 12; i++) {
          const angle = (i / 12) * s.TWO_PI + time * 0.05;
          s.stroke(42, 50, 70, 10);
          s.strokeWeight(0.5);
          s.line(Math.cos(angle) * 20, Math.sin(angle) * 20, Math.cos(angle) * 110, Math.sin(angle) * 110);
        }
        s.pop();

        // Orbital particles
        particles.forEach(p => {
          p.angle += p.speed;
          const x = cx + Math.cos(p.angle) * p.radius;
          const y = cy + Math.sin(p.angle) * p.radius;
          const pulse = Math.sin(time * 3 + p.pulse) * 0.4 + 1;
          const sz = p.size * pulse;
          s.noStroke();
          s.fill(p.hue, 60, 100, p.alpha * 0.3);
          s.circle(x, y, sz * 3);
          s.fill(p.hue, 80, 100, p.alpha);
          s.circle(x, y, sz);
        });

        // Center glow
        const centerPulse = Math.sin(time * 2) * 0.3 + 1;
        s.noStroke();
        s.fill(42, 60, 100, 15);
        s.circle(cx, cy, 50 * centerPulse);
        s.fill(42, 80, 100, 40);
        s.circle(cx, cy, 20 * centerPulse);
        s.fill(42, 40, 100, 80);
        s.circle(cx, cy, 8);

        // Loading text
        s.fill(42, 60, 90, 70);
        s.noStroke();
        s.textAlign(s.CENTER);
        s.textSize(11);
        const dots = '.'.repeat((Math.floor(time * 2) % 3) + 1);
        s.text(`Consulting the Gita${dots}`, cx, cy + 145);
      };
    };

    const p5Instance = new p5(sketch);
    return () => p5Instance.remove();
  }, []);

  return (
    <div style={{ display: 'flex', justifyContent: 'center', padding: '20px' }}>
      <div ref={canvasRef} style={{ width: '300px', height: '300px' }} />
    </div>
  );
}