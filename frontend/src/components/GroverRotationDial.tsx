import React from "react";
import { motion, useReducedMotion } from "framer-motion";

export const GroverRotationDial: React.FC<{
  angleDeg: number;
  iterations: number;
  optimalIterations: number;
  probability: number;
}> = ({ angleDeg, iterations, optimalIterations, probability }) => {
  const reduced = useReducedMotion();
  const rad = (angleDeg * Math.PI) / 180;
  const cx = 76;
  const cy = 190;
  const r = 136;
  const tipX = cx + r * Math.cos(rad);
  const tipY = cy - r * Math.sin(rad);

  const isOvershooting = iterations > optimalIterations;
  const isOptimal = iterations === optimalIterations;
  const statusLabel = isOvershooting
    ? "OVERSHOOTING"
    : isOptimal
    ? "OPTIMAL"
    : iterations === 0
    ? "INITIAL"
    : "AMPLIFYING";

  return (
    <div className="lab-card flex flex-col justify-between p-5">
      <div className="mb-2 flex items-center justify-between gap-2">
        <span className="font-display text-base font-bold text-[#10231F]">
          State rotation (schematic)
        </span>
        <span
          className={`rounded-[4px] border-2 border-[#10231F] px-2 py-0.5 font-mono text-[11px] font-bold ${
            isOvershooting
              ? "bg-[#B83A12] text-[#FBFDFC]"
              : isOptimal
              ? "bg-[#C8F04A] text-[#10231F]"
              : "bg-[#E6F1EB] text-[#10231F]"
          }`}
        >
          {statusLabel}
        </span>
      </div>

      <svg
        viewBox="0 0 280 230"
        className="mx-auto w-full max-w-[290px]"
        role="img"
        aria-label={`State vector rotated to ${angleDeg.toFixed(1)} degrees at iteration ${iterations}`}
      >
        {/* Quarter-circle dashed arc */}
        <path
          d={`M ${cx + r} ${cy} A ${r} ${r} 0 0 0 ${cx} ${cy - r}`}
          fill="none"
          stroke="#10231F"
          strokeOpacity="0.35"
          strokeWidth="1.5"
          strokeDasharray="4 4"
        />
        {/* Extended dashed arc to 150 deg for overshooting clarity */}
        <path
          d={`M ${cx} ${cy - r} A ${r} ${r} 0 0 0 ${cx - r * 0.65} ${cy - r * 0.76}`}
          fill="none"
          stroke="#10231F"
          strokeOpacity="0.2"
          strokeWidth="1.2"
          strokeDasharray="3 4"
        />

        {/* Orthogonal Axes */}
        <line x1={cx - 48} y1={cy} x2={cx + r + 24} y2={cy} stroke="#10231F" strokeWidth="2" />
        <line x1={cx} y1={cy + 20} x2={cx} y2={cy - r - 24} stroke="#10231F" strokeWidth="2" />

        {/* Axis labels */}
        <text x={cx + 8} y={cy - r - 10} fill="#10231F" fontSize="12" fontFamily="Space Mono" fontWeight="700">
          target |w⟩
        </text>
        <text x={cx + r - 14} y={cy + 18} fill="#10231F" fontSize="12" fontFamily="Space Mono" fontWeight="700">
          |s⊥⟩
        </text>

        {/* Animated State Vector */}
        <motion.line
          x1={cx}
          y1={cy}
          animate={{ x2: tipX, y2: tipY }}
          transition={reduced ? { duration: 0 } : { type: "spring", stiffness: 130, damping: 16 }}
          stroke="#B83A12"
          strokeWidth="4"
          strokeLinecap="round"
        />
        <motion.circle
          animate={{ cx: tipX, cy: tipY }}
          transition={reduced ? { duration: 0 } : { type: "spring", stiffness: 130, damping: 16 }}
          r="6.5"
          fill="#B83A12"
          stroke="#10231F"
          strokeWidth="1.5"
        />
        <circle cx={cx} cy={cy} r="3.5" fill="#10231F" />
      </svg>

      <div className="mt-2 grid grid-cols-3 gap-2 border-t-2 border-[#10231F]/15 pt-3 text-center font-mono text-xs">
        <div className="rounded-[4px] border border-[#10231F] bg-[#E6F1EB] p-2">
          <div className="text-[10px] text-[#10231F]/70">STEP</div>
          <div className="font-bold text-[#10231F]">r = {iterations}</div>
        </div>
        <div className="rounded-[4px] border border-[#10231F] bg-[#E6F1EB] p-2">
          <div className="text-[10px] text-[#10231F]/70">ANGLE</div>
          <div className="font-bold text-[#2533C9]">{angleDeg.toFixed(1)}°</div>
        </div>
        <div className="rounded-[4px] border border-[#10231F] bg-[#E6F1EB] p-2">
          <div className="text-[10px] text-[#10231F]/70">MEASURED</div>
          <div className="font-bold text-[#B83A12]">{(probability * 100).toFixed(1)}%</div>
        </div>
      </div>
    </div>
  );
};
