"use client";
import { useEffect, useRef } from "react";
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

gsap.registerPlugin(ScrollTrigger);

export default function CinematicHero() {
  const containerRef = useRef(null);
  const titleRef = useRef(null);

  useEffect(() => {
    const ctx = gsap.context(() => {
      gsap.to(titleRef.current, {
        y: -100,
        opacity: 0,
        scrollTrigger: {
          trigger: containerRef.current,
          start: "top top",
          end: "bottom top",
          scrub: true,
        },
      });
    }, containerRef);
    return () => ctx.revert();
  }, []);

  return (
    <section ref={containerRef} className="relative h-screen w-full overflow-hidden flex items-center justify-center">
      {/* Fullscreen Video Overlay */}
      <div className="absolute inset-0 z-0 scale-105">
        <video 
          autoPlay loop muted playsInline 
          className="w-full h-full object-cover grayscale-[0.4] brightness-[0.6]"
        >
          <source src="/assets/river-documentary.mp4" type="video/mp4" />
        </video>
        <div className="absolute inset-0 bg-gradient-to-b from-transparent via-charcoal/20 to-charcoal" />
      </div>

      {/* Layered Typography */}
      <div ref={titleRef} className="relative z-10 text-center px-4">
        <span className="block font-body text-xs uppercase tracking-[0.5em] mb-6 text-beige/80">Indigenous Territories</span>
        <h1 className="font-editorial text-7xl md:text-9xl font-bold leading-none uppercase mix-blend-difference">
          Rivers Remember <br/> <span className="text-river italic">Everything</span>
        </h1>
        <p className="mt-8 font-body max-w-md mx-auto text-offwhite/60 text-sm leading-relaxed">Every drop holds a memory. Every flow carries a legacy. Every donation defends a living ecosystem.</p>
      </div>
    </section>
  );
}