# Quantum Computing Concepts Guide

This guide explains the 12 foundational concepts used across **Project 17: Grover's Search Algorithm & Mini-Sudoku**.

---

## 1. Qubits
A classical bit holds `0` or `1`. A quantum bit (qubit) exists in a normalized linear superposition:

$$|\psi\rangle = \alpha|0\rangle + \beta|1\rangle, \quad |\alpha|^2 + |\beta|^2 = 1$$

When measured in the computational basis, the qubit collapses to `0` with probability $|\alpha|^2$ and `1` with probability $|\beta|^2$.

## 2. Superposition
Across $n$ qubits, the state space spans $N = 2^n$ basis states simultaneously (`|00...0⟩` through `|11...1⟩`). A quantum gate applied to a superposition acts across all $2^n$ basis components in parallel.

## 3. Hadamard Gates ($H$)
The single-qubit Hadamard gate transforms basis states into equal superpositions:

$$H|0\rangle = \frac{|0\rangle + |1\rangle}{\sqrt{2}}, \quad H|1\rangle = \frac{|0\rangle - |1\rangle}{\sqrt{2}}$$

Applying $H^{\otimes n}$ to $|0\rangle^{\otimes n}$ prepares the uniform search state:

$$|s\rangle = \frac{1}{\sqrt{N}} \sum_{x=0}^{N-1} |x\rangle$$

For $n = 4$ ($N = 16$), every basis state has amplitude $+1/4 = +0.25$ and initial probability $(0.25)^2 = 6.25\%$.

## 4. Phase Oracle ($O$)
A phase oracle encodes a Boolean predicate $f(x) \in \{0, 1\}$ into quantum phase without measuring or revealing $x$:

$$O|x\rangle = (-1)^{f(x)}|x\rangle$$

- **Target Oracle (`create_target_oracle`)**: Applies `X` gates to qubits whose target bit is `'0'`, applies multi-controlled $Z$, and uncomputes `X` gates. For `"1011"`, only `q_2` receives `X` gates (in Qiskit little-endian order).
- **Why measuring immediately after $O$ fails**: Because $|-1/\sqrt{N}|^2 = |+1/\sqrt{N}|^2 = 1/N$, phase alone is invisible to direct measurement until interference occurs.

## 5. Phase Kickback
When a controlled gate (`CNOT` or `MCX`) targets an ancilla qubit prepared in the eigenstate $|-\rangle = \frac{|0\rangle - |1\rangle}{\sqrt{2}} = HX|0\rangle$:

$$X|-\rangle = -|-\rangle$$

Whenever all control qubits equal `1`, the `MCX` flips $|-\rangle$ to $-|-\rangle$, kicking a $-1$ phase factor onto the control state without altering the computational values of either register.

## 6. Grover Diffusion Operator ($D$)
The diffuser implements **inversion about the mean**:

$$D = 2|s\rangle\langle s| - I = H^{\otimes n}\big(2|0\rangle\langle 0| - I\big)H^{\otimes n}$$

Every state's amplitude $\alpha_x$ reflects across the average amplitude $\mu = \frac{1}{N}\sum_x \alpha_x$:

$$\alpha_x \longmapsto 2\mu - \alpha_x$$

For $n=4$ after marking `|1011⟩` (`-0.2500`), the average amplitude drops to $\mu = +0.21875$. Reflecting across $\mu$ boosts `|1011⟩` to $2(0.21875) - (-0.2500) = +0.6875$ ($P = 47.27\%$) while shrinking unmarked amplitudes to $+0.1875$.

## 7. Amplitude Amplification
Repeating `(Oracle + Diffuser)` rotates the statevector inside the 2D subspace spanned by the unmarked superposition $|s_\perp\rangle$ and marked superposition $|w\rangle$. After $r$ iterations, the marked-subspace probability is:

$$P(r) = \sin^2\big((2r + 1)\theta\big), \quad \sin(\theta) = \sqrt{\frac{M}{N}}$$

## 8. Optimal Iterations ($r^*$)
Peak probability occurs when $(2r + 1)\theta \approx \pi/2$:

$$r^* \approx \text{round}\!\left(\frac{\pi}{4\theta} - \frac{1}{2}\right) \approx \left\lfloor \frac{\pi}{4}\sqrt{\frac{N}{M}} \right\rfloor$$

Optimal iteration count depends on **both** $N$ and the number of marked solutions $M$:
- $N=16, M=1$ (`target="1011"`): $\theta \approx 0.2527\text{ rad} \implies r^* = 3$ ($P_{\text{theory}} = 96.13\%$).
- $N=16, M=2$ (Mini-Sudoku): $\theta \approx 0.3614\text{ rad} \implies r^* = 2$ ($P_{\text{theory}} = 94.53\%$).

## 9. Amplitude Overshooting
Because each Grover step rotates the statevector by $2\theta$, continuing past $r^*$ rotates the vector **past** $90^\circ$ back toward $|s_\perp\rangle$. For $N=16, M=1$:
- $r=3$: $96.13\%$ (peak)
- $r=4$: $58.17\%$ (overshooting)
- $r=5$: $12.55\%$ (severe overshooting)

## 10. Boolean Satisfiability (SAT)
Constraint satisfaction problems encode rules as Boolean clauses without knowing the solution beforehand. In the 2×2 binary Mini-Sudoku:

$$f(v_0, v_1, v_2, v_3) = (v_0 \oplus v_1) \wedge (v_0 \oplus v_2) \wedge (v_1 \oplus v_3) \wedge (v_2 \oplus v_3)$$

Only `0110` and `1001` satisfy all four inequality constraints.

## 11. Ancilla Qubits
Ancilla (scratch) qubits store intermediate clause results so complex Boolean expressions can be computed reversibly without overwriting variable qubits. Our Mini-Sudoku oracle uses 4 variable qubits (`v[0..3]`), 4 clause ancillas (`c[0..3]`), and 1 kickback output ancilla (`out[0]`) = **9 qubits total**.

## 12. Uncomputation
If clause ancillas remain entangled with the variable register after the `MCX` kickback, the diffuser (which acts only on variable qubits) loses interference across distinct basis states. Reversing all `CNOT` clause gates and returning `out[0]` to $|0\rangle$ disentangles all 5 scratch qubits (`P(anc=00000) = 1.000000`), preserving pure phase kickback across multiple Grover iterations.
