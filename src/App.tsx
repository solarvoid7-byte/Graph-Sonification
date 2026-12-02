import { useEffect, useRef, useState } from "react";
import { LineScanner, describeEdit, parseParam, yValue, type EquationKind } from "./audio/scan";
import { Plot } from "./components/Plot";
import {
  AGAIN_PROMPT,
  C_VALUE,
  CHOOSE_PROMPT,
  M_LINEAR,
  M_QUADRATIC,
  PRESETS,
  WELCOME,
  speakText,
  speakTutorial,
  stopVoice,
} from "./lib/welcome";

const KINDS: { id: EquationKind; label: string }[] = [
  { id: "linear", label: "y = mx + c" },
  { id: "quadratic", label: "y = ax² + c" },
  { id: "horizontal", label: "y = c" },
  { id: "slope", label: "y = mx" },
];

const PLAYS = 5;

type Step = "intro" | "choose" | "m" | "c" | "play" | "again";

function kindSpeech(kind: EquationKind): string {
  if (kind === "horizontal") return "Horizontal line. The height is the constant. Slope is not used.";
  if (kind === "slope") return "Line through the center. Constant is not used. Slope is how steep it is.";
  if (kind === "quadratic") return "Quadratic. y equals a x squared plus c.";
  return "Straight line. y equals m x plus c.";
}

export function App() {
  const [kind, setKind] = useState<EquationKind>("linear");
  const [slopeText, setSlopeText] = useState("2");
  const [constantText, setConstantText] = useState("3");
  const [status, setStatus] = useState("Audio scan paused.");
  const [scanX, setScanX] = useState<number | null>(null);
  const [playing, setPlaying] = useState(false);
  const [backup, setBackup] = useState(false);
  const scanner = useRef<LineScanner | null>(null);
  if (!scanner.current) scanner.current = new LineScanner();
  const slopeRef = useRef<HTMLInputElement>(null);
  const constantRef = useRef<HTMLInputElement>(null);
  const kindRef = useRef(kind);
  const slopeValueRef = useRef(2);
  const constantValueRef = useRef(3);
  const stepRef = useRef<Step>("intro");
  const seriesRef = useRef({ remaining: 0, total: 0 });
  kindRef.current = kind;
  slopeValueRef.current = parseParam(slopeText);
  constantValueRef.current = parseParam(constantText);

  useEffect(() => {
    let live = true;
    const prompt = () => {
      if (!live || stepRef.current !== "intro") return;
      stepRef.current = "choose";
      setStatus(CHOOSE_PROMPT);
      speakText(CHOOSE_PROMPT, true);
    };
    speakTutorial(false, prompt);
    const timer = window.setTimeout(() => {
      const synth = window.speechSynthesis;
      const silent = !synth || !synth.speaking;
      if (silent) setBackup(true);
      if (silent && stepRef.current === "intro") prompt();
    }, 800);
    return () => {
      live = false;
      window.clearTimeout(timer);
    };
  }, []);

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      const target = event.target instanceof HTMLElement ? event.target : null;
      const typing = Boolean(target?.closest("input, textarea, select"));
      if (event.key === "Escape") {
        event.preventDefault();
        seriesRef.current = { remaining: 0, total: 0 };
        stopVoice();
        scanner.current?.stop();
        setPlaying(false);
        setScanX(null);
        setStatus("Audio scan paused.");
        if (typing) target?.blur();
        speakText("Stopped. Press H to hear the tutorial again. Press Space to play the line.", true);
        return;
      }
      if (!event.repeat && !event.altKey && !event.ctrlKey && !event.metaKey && event.key.toLowerCase() === "h") {
        event.preventDefault();
        replayTutorial();
        return;
      }
      if (event.key === "Enter" && (stepRef.current === "m" || stepRef.current === "c")) {
        event.preventDefault();
        advance(stepRef.current);
        return;
      }
      if (typing || event.repeat || event.altKey || event.ctrlKey || event.metaKey) return;
      const guided = stepRef.current === "choose" || stepRef.current === "again";
      if (guided && event.key.toLowerCase() === "f") {
        event.preventDefault();
        beginKind("linear");
        return;
      }
      if (guided && event.key.toLowerCase() === "j") {
        event.preventDefault();
        beginKind("quadratic");
        return;
      }
      const key = event.key.toLowerCase();
      if (event.key === " ") {
        if (target?.closest("button, a")) return;
        event.preventDefault();
        void toggleScan();
        return;
      }
      if (key === "r") {
        event.preventDefault();
        resetGrid();
        return;
      }
      if (key === "x") {
        event.preventDefault();
        slopeRef.current?.focus();
        slopeRef.current?.select();
        speakText("Slope box. Type a number from minus 10 to 10. Press H if you want the tutorial again. Escape leaves this box.", true);
        return;
      }
      if (key === "y") {
        event.preventDefault();
        constantRef.current?.focus();
        constantRef.current?.select();
        speakText("Constant box. Type a number from minus 10 to 10. Press H if you want the tutorial again. Escape leaves this box.", true);
        return;
      }
      if (key >= "1" && key <= "6") {
        event.preventDefault();
        loadPreset(Number(key));
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
    // The key handler calls the function declarations below. Refs hold the live equation.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function offerChoice() {
    seriesRef.current.remaining = 0;
    stepRef.current = "again";
    setPlaying(false);
    setScanX(null);
    setStatus("Press J for quadratic. Press F for linear.");
    speakText(AGAIN_PROMPT, true);
  }

  function beginKind(next: "linear" | "quadratic") {
    seriesRef.current.remaining = 0;
    scanner.current?.stop();
    setPlaying(false);
    setScanX(null);
    setKind(next);
    kindRef.current = next;
    stepRef.current = "m";
    setStatus(next === "quadratic" ? "Type a, from -10 to 10, then Enter." : "Type m, from -10 to 10, then Enter.");
    slopeRef.current?.focus();
    slopeRef.current?.select();
    speakText(next === "quadratic" ? M_QUADRATIC : M_LINEAR, true);
  }

  function advance(which: "m" | "c") {
    if (which === "m") {
      const applied = parseParam(slopeRef.current?.value ?? "");
      setSlopeText(String(applied));
      slopeValueRef.current = applied;
      stepRef.current = "c";
      setStatus("Type c, from -10 to 10, then Enter.");
      constantRef.current?.focus();
      constantRef.current?.select();
      speakText(C_VALUE, true);
      return;
    }
    const applied = parseParam(constantRef.current?.value ?? "");
    setConstantText(String(applied));
    constantValueRef.current = applied;
    stepRef.current = "play";
    constantRef.current?.blur();
    void playSeries(PLAYS);
  }

  function replayTutorial() {
    seriesRef.current.remaining = 0;
    stopVoice();
    scanner.current?.stop();
    setPlaying(false);
    setScanX(null);
    stepRef.current = "intro";
    setStatus("Audio scan paused.");
    speakText(WELCOME, true, () => {
      stepRef.current = "choose";
      setStatus(CHOOSE_PROMPT);
      speakText(CHOOSE_PROMPT, true);
    });
  }

  function resetGrid() {
    seriesRef.current.remaining = 0;
    scanner.current?.stop();
    setPlaying(false);
    setScanX(null);
    setKind("linear");
    setSlopeText("0");
    setConstantText("0");
    setStatus("Audio scan paused.");
    speakText("Reset. Linear equation, slope 0, constant 0. The line lies on the horizontal axis. Audio scan paused.", true);
  }

  function loadPreset(key: number) {
    const preset = PRESETS.find((item) => item.key === key);
    if (!preset) return;
    seriesRef.current.remaining = 0;
    scanner.current?.stop();
    setPlaying(false);
    setScanX(null);
    setKind("linear");
    setSlopeText(String(preset.slope));
    setConstantText(String(preset.constant));
    setStatus("Audio scan paused.");
    speakText(preset.speech, true);
  }

  async function startScan(quiet: boolean): Promise<boolean> {
    const started = await scanner.current?.start({
      yAt: (x) => yValue(kindRef.current, slopeValueRef.current, constantValueRef.current, x),
      onPosition: (x) => setScanX(x),
      onVerticalAxis: () => {
        if (quiet) return;
        setStatus("Playing. Y-intercept.");
        speakText("Vertical axis. This is the y-intercept.", true);
      },
      onHorizontalAxis: () => {
        if (quiet) return;
        setStatus("Playing. X-intercept.");
        speakText("Horizontal axis. This is the x-intercept.", true);
      },
      onOffGrid: (side) => {
        if (quiet) return;
        const message = side === "above"
          ? "The line went above the grid. The note stays at the highest pitch and does not get louder."
          : "The line went below the grid. The note stays at the lowest pitch and does not get louder.";
        setStatus(side === "above" ? "Playing. Above the grid." : "Playing. Below the grid.");
        speakText(message, true);
      },
      onEnd: () => {
        setPlaying(false);
        setScanX(null);
        if (seriesRef.current.remaining > 1) {
          seriesRef.current.remaining -= 1;
          void playNext();
          return;
        }
        if (seriesRef.current.total > 0) {
          seriesRef.current = { remaining: 0, total: 0 };
          offerChoice();
          return;
        }
        setStatus("Audio scan paused.");
        speakText("Audio scan finished. The line was read from the left edge to the right edge.", true);
      },
    });
    if (!started) {
      seriesRef.current = { remaining: 0, total: 0 };
      setPlaying(false);
      setStatus("Audio scan paused.");
      speakText("I could not start the sound. Press the Play button, or press Space, to try again. The numbers still work.", true);
      return false;
    }
    setPlaying(true);
    return true;
  }

  async function playNext() {
    const { remaining, total } = seriesRef.current;
    const index = total - remaining + 1;
    setStatus(`Playing ${index} of ${total}.`);
    await startScan(true);
  }

  async function playSeries(total: number) {
    stopVoice();
    seriesRef.current = { remaining: total, total };
    await playNext();
  }

  async function toggleScan() {
    if (scanner.current?.playing) {
      seriesRef.current = { remaining: 0, total: 0 };
      scanner.current.stop();
      setPlaying(false);
      setScanX(null);
      setStatus("Audio scan paused.");
      speakText("Audio scan paused.", true);
      return;
    }
    stopVoice();
    seriesRef.current = { remaining: 0, total: 0 };
    const started = await startScan(false);
    if (!started) return;
    setStatus("Audio scan playing.");
    speakText("Audio scan playing. Higher on the grid is a higher note. Left edge is the left ear.", true);
  }

  function commitSlope(raw: string) {
    const applied = parseParam(raw);
    const next = String(applied);
    if (next === slopeText) return;
    setSlopeText(next);
    if (stepRef.current === "m" || stepRef.current === "c" || stepRef.current === "play") return;
    speakText(describeEdit(kindRef.current === "quadratic" ? "a" : "Slope", raw, applied), true);
  }

  function commitConstant(raw: string) {
    const applied = parseParam(raw);
    const next = String(applied);
    if (next !== constantText) setConstantText(next);
    if (stepRef.current === "m" || stepRef.current === "c" || stepRef.current === "play") return;
    if (next === constantText) return;
    speakText(describeEdit("Constant", raw, applied), true);
  }

  const slope = parseParam(slopeText);
  const constant = parseParam(constantText);

  return (
    <>
      <div id="assertive-announcer" className="sr-only" role="alert" aria-atomic="true">
        {backup ? WELCOME : ""}
      </div>
      <a className="skip" href="#play-scan">
        Skip to play pause
      </a>
      <h1 className="sr-only">Audiograph</h1>
      <div className="layout">
        <section className="panel" aria-labelledby="controls-title">
          <h2 id="controls-title">Controls</h2>
          <ul className="keys">
            <li><kbd>H</kbd> Tutorial</li>
            <li><kbd>Space</kbd> Play</li>
            <li><kbd>R</kbd> Reset</li>
            <li><kbd>X</kbd> Slope</li>
            <li><kbd>Y</kbd> Constant</li>
            <li><kbd>1–6</kbd> Lines</li>
            <li><kbd>F</kbd> Linear</li>
            <li><kbd>J</kbd> Quadratic</li>
          </ul>

          <label className="field" htmlFor="equation-type">
            Equation
            <select
              id="equation-type"
              value={kind}
              onChange={(event) => {
                const next = event.target.value as EquationKind;
                setKind(next);
                speakText(kindSpeech(next), true);
              }}
            >
              {KINDS.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.label}
                </option>
              ))}
            </select>
          </label>

          <fieldset>
            <legend className="sr-only">
              {kind === "quadratic" ? "Quadratic numbers" : "Line numbers"}
            </legend>
            <label className="field" htmlFor="slope">
              {kind === "quadratic" ? "a value" : "Slope m"}
              <input
                id="slope"
                ref={slopeRef}
                type="number"
                inputMode="decimal"
                min={-10}
                max={10}
                step={1}
                value={slopeText}
                onChange={(event) => setSlopeText(event.target.value)}
                onBlur={(event) => commitSlope(event.target.value)}
              />
            </label>
            <label className="field" htmlFor="constant">
              Constant c
              <input
                id="constant"
                ref={constantRef}
                type="number"
                inputMode="decimal"
                min={-10}
                max={10}
                step={1}
                value={constantText}
                onChange={(event) => setConstantText(event.target.value)}
                onBlur={(event) => commitConstant(event.target.value)}
              />
            </label>
          </fieldset>

          <div className="actions">
            <button type="button" onClick={replayTutorial}>
              Tutorial
              <span>H</span>
            </button>
            <button id="play-scan" type="button" aria-pressed={playing} onClick={() => void toggleScan()}>
              {playing ? "Pause" : "Play"}
              <span>Space</span>
            </button>
            <button type="button" onClick={resetGrid}>
              Reset
              <span>R</span>
            </button>
          </div>
        </section>

        <section className="panel" aria-labelledby="engine-title">
          <h2 id="engine-title">Graph</h2>
          <div className="plot-frame">
            <Plot kind={kind} slope={slope} constant={constant} scanX={scanX} />
          </div>
          <p id="scan-status" className="status" role="status" aria-atomic="true">
            {status}
          </p>
          <p className="sr-only">
            Picture of the grid for people who can see. Slope {slope}. Constant {constant}. The audio scan describes the line. You do not need the picture.
          </p>
        </section>
      </div>
      <section className="sr-only" aria-labelledby="transcript-title">
        <h2 id="transcript-title">Spoken tutorial</h2>
        <p>{WELCOME}</p>
      </section>
    </>
  );
}
