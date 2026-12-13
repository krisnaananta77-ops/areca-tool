import { untrack } from 'svelte';
import { Tween, prefersReducedMotion } from 'svelte/motion';
import { emphasized } from '../motion';
/** Array tween that jumps on the first value and glides on later ones. */
export class Glide {
  #t: Tween<number[]>;
  #first = true;
  #ms: number;
  constructor(n: number, ms = 750) { this.#ms = ms; this.#t = new Tween(Array(n).fill(0), { easing: emphasized }); }
  set(v: number[]) {
    untrack(() => {
      const d = this.#first || prefersReducedMotion.current || v.length !== this.#t.current.length ? 0 : this.#ms;
      this.#first = false;
      void this.#t.set(v, { duration: d });
    });
  }
  get v() { return this.#t.current; }
}
