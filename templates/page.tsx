"use client";
import CinematicHero from "@/components/CinematicHero";
import { motion } from "framer-motion";

export default function StorytellingPage() {
  return (
    <main className="film-grain">
      {/* Global Navigation - Minimal Chrome */}
      <nav className="fixed top-0 left-0 w-full p-8 z-[100] flex justify-between items-center mix-blend-difference">
        <span className="font-editorial text-xl font-bold tracking-tighter">BLUE FLOW</span>
        <div className="flex gap-8 text-xs uppercase font-semibold tracking-widest">
          <a href="#" className="hover:text-river transition-colors">The Crisis</a>
          <a href="#" className="hover:text-river transition-colors">Impact</a>
          <button className="bg-river px-6 py-2 rounded-full text-white hover:bg-moss transition-all">Defend</button>
        </div>
      </nav>

      <CinematicHero />

      {/* Brutalist Story Section */}
      <section className="py-32 px-10 bg-forest">
        <div className="grid grid-cols-1 md:grid-cols-12 gap-10 items-end">
          <div className="md:col-span-7">
            <motion.div 
              initial={{ clipPath: "inset(100% 0 0 0)" }}
              whileInView={{ clipPath: "inset(0% 0 0 0)" }}
              transition={{ duration: 1.5, ease: [0.19, 1, 0.22, 1] }}
              className="relative aspect-[4/5] md:aspect-video grayscale hover:grayscale-0 transition-all duration-1000 overflow-hidden"
            >
              <img src="/assets/activism-photo.jpg" alt="Activism" className="object-cover w-full h-full scale-110 hover:scale-100 transition-transform duration-1000" />
              <div className="absolute top-4 left-4 border border-offwhite/20 p-2 text-[10px] uppercase">Ref: Documentary #042</div>
            </motion.div>
          </div>
          <div className="md:col-span-5 pb-10">
            <h2 className="font-editorial text-5xl mb-6">Protect What Still Flows.</h2>
            <p className="font-body text-offwhite/70 leading-relaxed mb-8">
              In the heart of the Balkan valleys, 300 proposed dams threaten the last wild rivers of Europe. This is not just environmental protection; it is a battle for cultural survival.
            </p>
            <button className="group flex items-center gap-4 text-xs font-bold uppercase tracking-widest">
              <span className="w-12 h-[1px] bg-river group-hover:w-20 transition-all" />
              Enter the Blue Heart
            </button>
          </div>
        </div>
      </section>
    </main>
  );
}