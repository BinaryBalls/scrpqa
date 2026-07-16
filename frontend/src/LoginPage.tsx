import { useEffect, useRef, useState } from "react";
import P5Background from "./P5Background";

const GOOGLE_CLIENT_ID = "381930915787-a2fohnikq61f5tmdb33mgkgnugv1qs7f.apps.googleusercontent.com";

interface GoogleUser {
  name: string;
  email: string;
  picture: string;
  given_name: string;
}

interface LoginPageProps {
  onLogin: (user: GoogleUser) => void;
}

export default function LoginPage({ onLogin }: LoginPageProps) {
  const googleBtn = useRef<HTMLDivElement>(null);
  const [scriptLoaded, setScriptLoaded] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const script = document.createElement("script");
    script.src = "https://accounts.google.com/gsi/client";
    script.async = true;
    script.defer = true;
    script.onload = () => setScriptLoaded(true);
    document.head.appendChild(script);
    return () => { document.head.removeChild(script); };
  }, []);

  useEffect(() => {
    if (!scriptLoaded || !googleBtn.current) return;
    const w = window as any;
    w.google.accounts.id.initialize({
      client_id: GOOGLE_CLIENT_ID,
      callback: (response: any) => {
        try {
          const payload = JSON.parse(atob(response.credential.split(".")[1]));
          onLogin({
            name: payload.name,
            email: payload.email,
            picture: payload.picture,
            given_name: payload.given_name,
          });
        } catch {
          setError("Login failed. Please try again.");
        }
      },
    });
    w.google.accounts.id.renderButton(googleBtn.current, {
      theme: "filled_black",
      size: "large",
      shape: "pill",
      text: "signin_with",
      width: 280,
    });
  }, [scriptLoaded]);

  return (
    <div style={{
      minHeight: "100vh",
      background: "#0a0a0f",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      fontFamily: "'Georgia', serif",
      overflow: "hidden",
      position: "relative",
    }}>
      {/* Animated p5.js background */}
      <P5Background />

      {/* Animated background */}
      <div style={{
        position: "absolute", inset: 0,
        background: "radial-gradient(ellipse 80% 60% at 50% 0%, rgba(180,130,40,0.15) 0%, transparent 70%)",
        pointerEvents: "none",
      }} />
      <div style={{
        position: "absolute", inset: 0,
        backgroundImage: `radial-gradient(circle, rgba(212,168,67,0.04) 1px, transparent 1px)`,
        backgroundSize: "40px 40px",
        pointerEvents: "none",
      }} />

      {/* Floating Sanskrit characters */}
      {["ॐ","धर्म","कर्म","ज्ञान","योग","श्री"].map((char, i) => (
        <div key={i} style={{
          position: "absolute",
          fontSize: `${18 + i * 6}px`,
          color: `rgba(212,168,67,${0.03 + i * 0.015})`,
          fontFamily: "serif",
          animation: `float${i} ${8 + i * 2}s ease-in-out infinite`,
          top: `${10 + i * 15}%`,
          left: `${5 + i * 16}%`,
          pointerEvents: "none",
          userSelect: "none",
        }}>
          {char}
        </div>
      ))}

      <style>{`
        @keyframes float0 { 0%,100%{transform:translateY(0) rotate(0deg)} 50%{transform:translateY(-20px) rotate(5deg)} }
        @keyframes float1 { 0%,100%{transform:translateY(0) rotate(0deg)} 50%{transform:translateY(-15px) rotate(-3deg)} }
        @keyframes float2 { 0%,100%{transform:translateY(0) rotate(0deg)} 50%{transform:translateY(-25px) rotate(4deg)} }
        @keyframes float3 { 0%,100%{transform:translateY(0) rotate(0deg)} 50%{transform:translateY(-18px) rotate(-5deg)} }
        @keyframes float4 { 0%,100%{transform:translateY(0) rotate(0deg)} 50%{transform:translateY(-22px) rotate(3deg)} }
        @keyframes float5 { 0%,100%{transform:translateY(0) rotate(0deg)} 50%{transform:translateY(-12px) rotate(-4deg)} }
        @keyframes fadeUp { from{opacity:0;transform:translateY(30px)} to{opacity:1;transform:translateY(0)} }
        @keyframes pulse { 0%,100%{opacity:0.6} 50%{opacity:1} }
        @keyframes spin { from{transform:rotate(0deg)} to{transform:rotate(360deg)} }
      `}</style>

      {/* Main card */}
      <div style={{
        position: "relative",
        width: "420px",
        background: "rgba(255,255,255,0.03)",
        border: "1px solid rgba(212,168,67,0.2)",
        borderRadius: "24px",
        padding: "52px 44px",
        backdropFilter: "blur(20px)",
        boxShadow: "0 0 80px rgba(212,168,67,0.08), 0 40px 80px rgba(0,0,0,0.6)",
        animation: "fadeUp 0.8s ease both",
      }}>

        {/* Decorative top line */}
        <div style={{
          position: "absolute", top: 0, left: "20%", right: "20%",
          height: "1px",
          background: "linear-gradient(90deg, transparent, #d4a843, transparent)",
        }} />

        {/* Om symbol */}
        <div style={{
          textAlign: "center",
          fontSize: "52px",
          marginBottom: "8px",
          animation: "pulse 3s ease-in-out infinite",
          filter: "drop-shadow(0 0 20px rgba(212,168,67,0.4))",
        }}>
          🕉
        </div>

        {/* Title */}
        <h1 style={{
          textAlign: "center",
          fontSize: "32px",
          fontWeight: "900",
          margin: "0 0 6px 0",
          background: "linear-gradient(135deg, #d4a843, #f0cc70, #d4a843)",
          WebkitBackgroundClip: "text",
          WebkitTextFillColor: "transparent",
          letterSpacing: "3px",
          textTransform: "uppercase",
        }}>
          SCRPQA
        </h1>

        <p style={{
          textAlign: "center",
          fontSize: "12px",
          color: "rgba(212,168,67,0.6)",
          margin: "0 0 6px 0",
          letterSpacing: "2px",
          textTransform: "uppercase",
        }}>
          Sanskrit · Knowledge · Wisdom
        </p>

        {/* Divider with Sanskrit */}
        <div style={{
          display: "flex", alignItems: "center", gap: "12px",
          margin: "24px 0",
        }}>
          <div style={{ flex: 1, height: "1px", background: "rgba(212,168,67,0.15)" }} />
          <span style={{ color: "rgba(212,168,67,0.4)", fontSize: "18px", fontFamily: "serif" }}>॥</span>
          <div style={{ flex: 1, height: "1px", background: "rgba(212,168,67,0.15)" }} />
        </div>

        {/* Description */}
        <p style={{
          textAlign: "center",
          color: "rgba(200,180,140,0.7)",
          fontSize: "14px",
          lineHeight: "1.7",
          margin: "0 0 32px 0",
          fontStyle: "italic",
        }}>
          "Yogaḥ karmasu kauśalam" — Excellence in action is yoga.
          <br />
          <span style={{ fontSize: "12px", color: "rgba(200,180,140,0.4)", fontStyle: "normal" }}>
            Explore the Bhagavad Gita through AI
          </span>
        </p>

        {/* Features */}
        <div style={{
          display: "flex", gap: "8px", marginBottom: "32px", flexWrap: "wrap",
          justifyContent: "center",
        }}>
          {["700 Shlokas", "LaBSE Embeddings", "LLaMA 3.3 70B", "RAGAS Eval"].map(f => (
            <span key={f} style={{
              background: "rgba(212,168,67,0.08)",
              border: "1px solid rgba(212,168,67,0.2)",
              color: "rgba(212,168,67,0.7)",
              padding: "4px 10px",
              borderRadius: "20px",
              fontSize: "10px",
              letterSpacing: "0.5px",
            }}>
              {f}
            </span>
          ))}
        </div>

        {/* Google Sign In Button */}
        <div style={{ display: "flex", justifyContent: "center", marginBottom: "16px" }}>
          {scriptLoaded ? (
            <div ref={googleBtn} />
          ) : (
            <div style={{
              width: "280px", height: "44px",
              background: "rgba(255,255,255,0.05)",
              borderRadius: "22px",
              display: "flex", alignItems: "center", justifyContent: "center",
              color: "rgba(200,180,140,0.4)",
              fontSize: "13px",
              gap: "8px",
            }}>
              <div style={{
                width: "16px", height: "16px",
                border: "2px solid rgba(212,168,67,0.3)",
                borderTopColor: "#d4a843",
                borderRadius: "50%",
                animation: "spin 0.8s linear infinite",
              }} />
              Loading...
            </div>
          )}
        </div>

        {error && (
          <p style={{ textAlign: "center", color: "#e05a5a", fontSize: "12px", margin: "8px 0 0" }}>
            {error}
          </p>
        )}

        {/* Footer */}
        <p style={{
          textAlign: "center",
          fontSize: "11px",
          color: "rgba(200,180,140,0.25)",
          margin: "24px 0 0",
          letterSpacing: "0.5px",
        }}>
          Medicaps University · B.Tech CSE · Major Project 2025–26
        </p>

        {/* Decorative bottom line */}
        <div style={{
          position: "absolute", bottom: 0, left: "20%", right: "20%",
          height: "1px",
          background: "linear-gradient(90deg, transparent, rgba(212,168,67,0.3), transparent)",
        }} />
      </div>
    </div>
  );
}