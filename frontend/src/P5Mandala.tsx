import { useEffect, useRef } from 'react';
import p5 from 'p5';

export default function P5Mandala() {
  const canvasRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!canvasRef.current) return;

    const sketch = (s: p5) => {
      let time = 0;

      s.setup = () => {
        const canvas = s.createCanvas(window.innerWidth, window.innerHeight);
        canvas.parent(canvasRef.current!);
        canvas.style('position', 'fixed');
        canvas.style('top', '0');
        canvas.style('left', '0');
        canvas.style('z-index', '0');
        canvas.style('pointer-events', 'none');
        s.colorMode(s.HSB, 360, 100, 100, 100);
      };

      s.draw = () => {
        s.clear();
        time += 0.003;

        s.push();
        s.translate(s.width / 2, s.height / 2);

        // Draw multiple concentric mandala rings
        const RINGS = 6;
        for (let ring = 1; ring <= RINGS; ring++) {
          const r = ring * 90;
          const segments = ring * 8;
          const rotDir = ring % 2 === 0 ? 1 : -1;
          const rotAngle = time * 0.08 * rotDir;

          s.push();
          s.rotate(rotAngle);

          // Ring circle
          s.noFill();
          s.stroke(42, 40, 60, 6 - ring * 0.5);
          s.strokeWeight(0.5);
          s.circle(0, 0, r * 2);

          // Petal shapes around each ring
          for (let seg = 0; seg < segments; seg++) {
            const angle = (seg / segments) * s.TWO_PI;
            const px = Math.cos(angle) * r;
            const py = Math.sin(angle) * r;

            // Small diamond at each point
            s.push();
            s.translate(px, py);
            s.rotate(angle + s.HALF_PI);
            s.stroke(42, 50, 70, 5);
            s.strokeWeight(0.5);
            s.noFill();
            s.beginShape();
            s.vertex(0, -6);
            s.vertex(3, 0);
            s.vertex(0, 6);
            s.vertex(-3, 0);
            s.endShape(s.CLOSE);
            s.pop();

            // Connecting lines to next ring
            if (ring < RINGS) {
              const nextR = (ring + 1) * 90;
              const nextAngle = angle + (s.TWO_PI / (segments * 2));
              s.stroke(42, 30, 60, 3);
              s.strokeWeight(0.3);
              s.line(px, py, Math.cos(nextAngle) * nextR, Math.sin(nextAngle) * nextR);
            }
          }

          s.pop();
        }

        // Center yantra — Star of David pattern
        s.push();
        s.rotate(time * 0.05);
        s.noFill();
        s.stroke(42, 50, 70, 8);
        s.strokeWeight(0.8);
        // Triangle 1
        s.beginShape();
        for (let i = 0; i < 3; i++) {
          const a = (i / 3) * s.TWO_PI - s.HALF_PI;
          s.vertex(Math.cos(a) * 50, Math.sin(a) * 50);
        }
        s.endShape(s.CLOSE);
        s.pop();

        s.push();
        s.rotate(time * 0.05 + s.PI);
        s.noFill();
        s.stroke(42, 50, 70, 8);
        s.strokeWeight(0.8);
        s.beginShape();
        for (let i = 0; i < 3; i++) {
          const a = (i / 3) * s.TWO_PI - s.HALF_PI;
          s.vertex(Math.cos(a) * 50, Math.sin(a) * 50);
        }
        s.endShape(s.CLOSE);
        s.pop();

        // Center dot
        s.noStroke();
        s.fill(42, 50, 70, 10);
        s.circle(0, 0, 20);

        s.pop();

        // Corner decorations
        const corners = [
          [-s.width/2, -s.height/2],
          [s.width/2, -s.height/2],
          [-s.width/2, s.height/2],
          [s.width/2, s.height/2],
        ];

        corners.forEach(([cx, cy]) => {
          s.push();
          s.translate(cx, cy);
          s.rotate(time * 0.03);
          s.noFill();
          for (let r = 1; r <= 3; r++) {
            s.stroke(42, 40, 60, 4);
            s.strokeWeight(0.5);
            s.circle(0, 0, r * 60);
          }
          s.pop();
        });
      };

      s.windowResized = () => {
        s.resizeCanvas(window.innerWidth, window.innerHeight);
      };
    };

    const p5Instance = new p5(sketch);
    return () => p5Instance.remove();
  }, []);

  return <div ref={canvasRef} style={{ position: 'fixed', inset: 0, zIndex: 0, pointerEvents: 'none' }} />;
}