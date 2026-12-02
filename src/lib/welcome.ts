/** Spoken once, the moment the page is parsed. Keys only. */
export const WELCOME = [
  "Welcome to Audiograph.",
  "Press Escape to stop this voice. Press H to hear these keys again.",
  "H speaks this guide.",
  "Space plays or pauses the line.",
  "R resets the grid to slope 0 and constant 0.",
  "X moves to the m box. Y moves to the c box.",
  "Keys 1 through 6 load practice lines.",
].join(" ");

export const CHOOSE_PROMPT = "Press F for linear. Press J for quadratic.";
export const AGAIN_PROMPT = "Do you want to test the quadratic graph, or continue with linear? Press J for quadratic. Press F for linear.";
export const M_LINEAR = "Type the m value, from minus 10 to 10. Then press Enter.";
export const M_QUADRATIC = "Type the a value, from minus 10 to 10. Then press Enter.";
export const C_VALUE = "Type the c value, from minus 10 to 10. Then press Enter.";

export interface Preset {
  key: number;
  slope: number;
  constant: number;
  speech: string;
}

export const PRESETS: Preset[] = [
  { key: 1, slope: 2, constant: 3, speech: "Practice 1. Slope 2, constant 3. The line rises to the right and crosses the vertical axis at 3." },
  { key: 2, slope: 1, constant: 0, speech: "Practice 2. Slope 1, constant 0. The line rises through the center of the grid." },
  { key: 3, slope: -2, constant: 4, speech: "Practice 3. Slope minus 2, constant 4. The line falls to the right and crosses the vertical axis at 4." },
  { key: 4, slope: 0, constant: 5, speech: "Practice 4. Slope 0, constant 5. A flat line above the horizontal axis." },
  { key: 5, slope: 4, constant: -2, speech: "Practice 5. Slope 4, constant minus 2. A steep line that rises to the right." },
  { key: 6, slope: -1, constant: -3, speech: "Practice 6. Slope minus 1, constant minus 3. The line falls to the right and crosses below the center." },
];

let speechLock = false;
let generation = 0;
let waiters: Array<() => void> = [];

export function resetSpeechGuard(): void {
  speechLock = false;
  generation += 1;
  waiters = [];
}

/** Runs once, when the speech that is already in progress finishes. */
export function afterSpeech(callback: () => void): void {
  waiters.push(callback);
}

function drain(gen: number): void {
  if (gen !== generation) return;
  const pending = waiters.splice(0);
  for (const callback of pending) callback();
}

export function speakText(text: string, force = false, onDone?: () => void): boolean {
  if (!force && speechLock) {
    if (onDone) afterSpeech(onDone);
    return false;
  }
  speechLock = true;
  const gen = ++generation;
  const synth = window.speechSynthesis;
  const finish = () => {
    if (gen !== generation) return;
    drain(gen);
    onDone?.();
  };
  if (!synth || typeof SpeechSynthesisUtterance === "undefined") {
    finish();
    return false;
  }
  try {
    synth.cancel();
    const parts = text.split(/(?<=\.)\s+/).filter((part) => part.trim().length > 0);
    if (parts.length === 0) {
      finish();
      return false;
    }
    parts.forEach((part, index) => {
      const utter = new SpeechSynthesisUtterance(part);
      utter.lang = "en-US";
      utter.rate = 0.92;
      if (index === parts.length - 1) {
        utter.onend = finish;
        utter.onerror = finish;
      }
      synth.speak(utter);
    });
    const keepAlive = window.setInterval(() => {
      if (gen !== generation || !synth.speaking) {
        window.clearInterval(keepAlive);
        return;
      }
      try {
        synth.resume();
      } catch {
        window.clearInterval(keepAlive);
      }
    }, 400);
    return true;
  } catch {
    finish();
    return false;
  }
}

export function speakTutorial(force = false, onDone?: () => void): boolean {
  return speakText(WELCOME, force, onDone);
}

export function stopVoice(): void {
  generation += 1;
  waiters = [];
  try {
    window.speechSynthesis?.cancel();
  } catch {
    // Ignore browsers that throw when no utterance is queued.
  }
}
