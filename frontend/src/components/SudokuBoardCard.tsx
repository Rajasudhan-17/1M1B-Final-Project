import React from "react";
import { motion, useReducedMotion } from "framer-motion";
import { Check, X } from "lucide-react";

export const SudokuBoardCard: React.FC<{
  bitstring: string;
  isValid: boolean;
  probability?: number;
  counts?: number;
  delay?: number;
  compact?: boolean;
}> = ({ bitstring, isValid, probability, counts, delay = 0, compact = false }) => {
  const reduced = useReducedMotion();
  const cells = [
    { label: "v0", val: bitstring[0] ?? "0" },
    { label: "v1", val: bitstring[1] ?? "0" },
    { label: "v2", val: bitstring[2] ?? "0" },
    { label: "v3", val: bitstring[3] ?? "0" },
  ];

  if (compact) {
    return (
      <div className="inline-flex flex-col items-center">
        <div className="grid grid-cols-2 gap-1.5">
          {cells.map((c, idx) => (
            <motion.div
              key={c.label}
              initial={reduced ? false : { rotateX: 80, opacity: 0 }}
              animate={{ rotateX: 0, opacity: 1 }}
              transition={reduced ? { duration: 0 } : { delay: delay + idx * 0.06, duration: 0.28 }}
              className={`flex h-11 w-11 items-center justify-center rounded-[2px] border-2 border-[#10231F] font-mono text-base font-bold text-[#10231F] ${
                c.val === "1" ? "bg-[#C8F04A]" : "bg-[#FBFDFC]"
              }`}
              aria-label={`${c.label} equals ${c.val}`}
            >
              {c.val}
            </motion.div>
          ))}
        </div>
        {probability !== undefined && (
          <span className="mt-2 font-mono text-xs font-bold text-[#10231F]">
            |{bitstring}⟩ · {(probability * 100).toFixed(1)}%
          </span>
        )}
      </div>
    );
  }

  return (
    <motion.div
      initial={reduced ? false : { opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={reduced ? { duration: 0 } : { duration: 0.3, delay }}
      className="lab-card p-4"
    >
      <div className="mb-3 flex items-center justify-between gap-2">
        <span className="font-mono text-base font-bold text-[#10231F]">|{bitstring}⟩</span>
        <span
          className={`inline-flex items-center gap-1 rounded-[4px] border-2 border-[#10231F] px-2 py-0.5 font-mono text-[11px] font-bold ${
            isValid ? "bg-[#C8F04A] text-[#10231F]" : "bg-[#B83A12] text-[#FBFDFC]"
          }`}
        >
          {isValid ? <Check className="h-3 w-3" /> : <X className="h-3 w-3" />}
          {isValid ? "VALID" : "INVALID"}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-2">
        {cells.map((c, idx) => (
          <motion.div
            key={c.label}
            initial={reduced ? false : { rotateX: 80, opacity: 0 }}
            animate={{ rotateX: 0, opacity: 1 }}
            transition={reduced ? { duration: 0 } : { delay: delay + idx * 0.06, duration: 0.28 }}
            className={`rounded-[4px] border-2 border-[#10231F] p-2.5 text-center ${
              c.val === "1" ? "bg-[#C8F04A]" : "bg-[#FBFDFC]"
            }`}
          >
            <div className="font-mono text-[10px] font-bold text-[#10231F]/70">{c.label}</div>
            <div className="font-mono text-2xl font-bold text-[#10231F]">{c.val}</div>
          </motion.div>
        ))}
      </div>

      {(probability !== undefined || counts !== undefined) && (
        <div className="mt-3 flex items-center justify-between border-t-2 border-[#10231F]/15 pt-2 font-mono text-xs text-[#10231F]">
          {probability !== undefined && (
            <span>
              Prob: <strong className="text-[#2533C9]">{(probability * 100).toFixed(2)}%</strong>
            </span>
          )}
          {counts !== undefined && <span className="text-[#10231F]/75">{counts} shots</span>}
        </div>
      )}
    </motion.div>
  );
};
