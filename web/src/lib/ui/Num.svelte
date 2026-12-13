<!-- A number that counts up the first time it is seen and glides to every new value. -->
<script lang="ts">
  import { untrack } from 'svelte';
  import { Tween, prefersReducedMotion } from 'svelte/motion';
  import { onSeen, emphasized } from '../motion';
  let { value, format, duration = 900, testid }: { value: number; format: (v: number) => string; duration?: number; testid?: string } = $props();
  let el: HTMLElement | undefined = $state();
  let seen = $state(false);
  const t = new Tween(0, { easing: emphasized });
  $effect(() => { if (el) return onSeen(el, () => (seen = true), 0.3); });
  $effect(() => {
    const v = value;
    if (!seen) return;
    untrack(() => void t.set(v, { duration: prefersReducedMotion.current ? 0 : duration }));
  });
</script>
<!-- The visible text animates; screen readers and tests read the final value. -->
<span bind:this={el} class="num" data-testid={testid} data-value={format(value)} aria-label={format(value)}><span aria-hidden="true">{format(t.current)}</span></span>
