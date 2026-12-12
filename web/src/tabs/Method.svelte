<script lang="ts">
  import { data } from '../lib/data/store.svelte';
  import Head from '../lib/ui/Head.svelte';
  import Disclosure from '../lib/ui/Disclosure.svelte';
  import { PAPER_URL, COMMIT, REPO_URL } from '../lib/meta';
  import { num } from '../lib/fmt';
  const m = $derived(data.manifest);
  const nFiles = $derived(m ? m.scenarios.length + Object.keys(m.files).length + 1 : 0);
  const toc = [['loss', 'Loss model'], ['premium', 'Premium'], ['days', 'Harmful days'], ['reserve', 'Reserve at Discovery'], ['appetite', 'Risk appetite'], ['register', 'Assumption register'], ['sources', 'Sources'], ['limits', 'Limitations'], ['repro', 'Reproducibility']];
  let active = $state('loss');
  function pick(id: string) { active = id; }
</script>

<Head kicker="Method, assumptions and sources · read with Sections 2 to 7 of the paper" headline="How every number on this site is computed, and where each input comes from." />

<div class="wrap">
  <nav class="toc" aria-label="On this page">
    {#each toc as [id, t]}<a href={'#m-' + id} class:on={active === id} aria-current={active === id ? 'location' : undefined} onclick={() => pick(id)}>{t}</a>{/each}
  </nav>

  <div class="content">
    <section id="m-loss" class="blk"><div class="bh"><h2>Loss model</h2><span class="no">Sec. 2</span></div>
      <p class="eq"><i class="sym">λ</i> = (<i class="sym">c</i> − 1) · <i class="sym">λ</i><sub>0</sub>, <i class="sym">λ</i><sub>0</sub> = 0.0147196</p>
      <p>Eligible attacks per year <i class="sym">K</i>, each on one vendor drawn by market share. <i class="sym">H</i><sub>j</sub> hospitals are compromised before discovery. One harmful hospital-day is one hospital using hacked AI for one day. Claim size <i class="sym">X</i> is lognormal, capped at USD 25M, E[<i class="sym">X</i>] = USD 279,524. Overlapping harm at one hospital counts once.</p></section>

    <section id="m-premium" class="blk"><div class="bh"><h2>Premium</h2><span class="no">(22)</span></div>
      <p class="eq"><i class="sym">P</i> = ( E[<i class="sym">A</i><sub>ret</sub>] + Σ<sub>ℓ</sub> ( E[<i class="sym">R</i><sub>ℓ</sub>] + <i class="sym">k</i> · SD[<i class="sym">R</i><sub>ℓ</sub>] ) ) / ( <i class="sym">n</i><sub>AI</sub> (1 − <i class="sym">θ</i>) )</p>
      <p>Both covers are costed at the pricing <i class="sym">c</i>. <i class="sym">n</i><sub>AI</sub> = 499.</p></section>

    <section id="m-days" class="blk"><div class="bh"><h2>Harmful days by first attack</h2><span class="no">(23)</span></div>
      <p class="eq"><i class="sym">D</i><sub>j</sub> = Σ<sub>i∈H<sub>j</sub></sub> ∫ <i class="sym">I</i><sub>ji</sub>(t) · Π<sub>j′≺<sub>i</sub>j</sub> (1 − <i class="sym">I</i><sub>j′i</sub>(t)) dt</p>
      <p>Overlapping harm at one hospital counts once, so Σ<sub>j</sub> <i class="sym">D</i><sub>j</sub> = Σ<sub>i</sub> <i class="sym">B</i><sub>i</sub>.</p></section>

    <section id="m-reserve" class="blk"><div class="bh"><h2>Reserve at Discovery</h2><span class="no">(24)</span></div>
      <p class="eq"><i class="sym">Reserve</i> = RBNS + Σ<sub>j</sub> <i class="sym">D</i><sub>j</sub> · <i class="sym">λ</i> · E[<i class="sym">X</i>] · [ <i class="sym">κ</i><sub>j</sub> − <i class="sym">G</i>(<i class="sym">t</i><sub>j</sub>*) ]</p>
      <p><i class="sym">κ</i><sub>j</sub> = <i class="sym">G</i>(<i class="sym">w</i><sub>j</sub>), <i class="sym">t</i><sub>j</sub>* = min(<i class="sym">t</i><sub>j</sub>, <i class="sym">w</i><sub>j</sub>). <i class="sym">G</i>(<i class="sym">t</i>) is the share of claims made <i class="sym">t</i> months after discovery, linear between months. The bracket is zero when the window closes, so IBNR is never negative. Bornhuetter–Ferguson, one attack at a time.</p></section>

    <section id="m-appetite" class="blk"><div class="bh"><h2>Risk appetite</h2><span class="no">Sec. 4.3</span></div>
      <p>Net VaR<sub>99</sub> of the AI loss may not exceed 2.5% of the 499 AI hospitals' expected ordinary malpractice loss (USD 749.39M), that is USD 18.73M, tested at <i class="sym">c</i> = 1.36. VaR<sub>99</sub> = sorted[⌈0.99 n⌉ − 1]. TVaR<sub>99</sub> = mean of the largest ⌊n/100⌋ values. SD uses n − 1.</p></section>

    <section id="m-register" class="blk">
      <div class="kicker">Register</div><h2>Assumptions and tested ranges</h2>
      <div class="table-scroll"><table class="tl reg">
        <thead><tr><th scope="col">Item</th><th scope="col">Value</th><th scope="col">Tested</th><th scope="col">Basis</th></tr></thead>
        <tbody>
          <tr><th scope="row">Clinical eligibility <i class="sym">e</i></th><td>2%</td><td>0.4% to 25%</td><td class="bs">HHS breach text screen: 1 clinical match in 252 vendor-linked groups; one-sided 95% limit 1.9%</td></tr>
          <tr><th scope="row">Claim multiplier <i class="sym">c</i></th><td>1.18</td><td>1.11 to 1.25; 1.36 stress</td><td class="bs">0.42 error rise × 0.43 diagnostic share of indemnity</td></tr>
          <tr><th scope="row">Reinsurer margin <i class="sym">k</i></th><td>30% of SD</td><td>20% to 50%</td><td class="bs">Judgement, not a market quote</td></tr>
          <tr><th scope="row">Expense ratio <i class="sym">θ</i></th><td>25%</td><td>22.4% to 27.4%</td><td class="bs">Three malpractice insurers</td></tr>
          <tr><th scope="row">Claims window</th><td>36 months</td><td>12, 24, 36</td>
            <!-- The three window shares are the paper's figures, rounded once from task3_policy_year.csv (0.3737 / 0.0873 / 0.0445). Do not recompute from the rounded file: 0.0445 would show 4.5%. -->
            <td class="bs">Milliman pattern: 37.4% / 8.7% / 4.4% outside</td></tr>
          <tr><th scope="row">Per-claim layer</th><td>USD 20M xs 5M</td><td></td><td class="bs">Product assumption; claim limit USD 25M</td></tr>
          <tr><th scope="row">Risk appetite</th><td>2.5%</td><td>1% to 5%</td><td class="bs">Judgement</td></tr>
          <tr><th scope="row">Cost of capital</th><td>6%</td><td>4% to 6%</td><td class="bs">Solvency II rate</td></tr>
          <tr><th scope="row">Reporting pattern <i class="sym">G</i>(t)</th><td>Milliman</td><td>Florida closed claims</td><td class="bs">Shifted 1.5 months for injury-to-discovery lag</td></tr>
          <tr><th scope="row">Simulation</th><td>100,000 years</td><td></td><td class="bs">Seeds 20261209 (portfolio), 20261212 (M0, Independent)</td></tr>
        </tbody></table></div>
    </section>

    <section id="m-sources" class="blk"><div class="bh"><h2>Sources</h2><span class="no">Secs. 4 to 7</span></div>
      <ul>
        <li>Aon/ASHRM malpractice claims benchmark (mean claim target, USD 279,524)</li>
        <li>Milliman hospital claim reporting pattern; Florida closed claims (check)</li>
        <li>UPMC claims experience (base claim rate), AHA hospital statistics, ASTP/ONC AI adoption, KLAS EHR vendor shares</li>
        <li>HHS OCR breach portal (eligibility proxy); NetDiligence incident costs (severity shape)</li>
        <li>Covery closed claims (diagnostic errors, 43% of indemnity); randomized trial of 457 clinicians on biased AI</li>
        <li>Lloyd's batch endorsement LMA5619 (adapted into the AI Batch Clause)</li>
      </ul>
      <p class="note">Full reference list with numbers: see the paper.</p></section>

    <section id="m-limits" class="blk"><div class="bh"><h2>Limitations</h2></div>
      <p>No confirmed case of a hacked clinical AI injuring a patient has been identified. Every figure is a scenario estimate.</p>
      <p>The reinsurer margin <i class="sym">k</i> and the risk appetite are judgements, not market quotes.</p>
      <p>The spread model rests on five incidents; only one involves hospitals.</p>
      <p>Per-attack covers need attack-level data and are not recomputed here.</p>
      <p>Illustration for a competition paper. Not professional advice.</p></section>

    <section id="m-repro" class="blk">
      <Disclosure summary={`Reproducibility: data files and checksums (${nFiles} files)`}>
        <p>Data: {m?.paper ?? '…'}, built {m?.generated ?? '…'}. Tool build {COMMIT}. Code and pipeline: <a href={REPO_URL}>{REPO_URL.replace('https://', '')}</a>. Paper and online materials: <a href={PAPER_URL}>Google Drive</a>.</p>
        <p>Rebuild: <code>pip install -r pipeline/requirements.txt</code>, <code>python pipeline/export_task9.py</code> (needs the two local input files), <code>python pipeline/build_data.py</code>, <code>pytest pipeline/tests</code>, then <code>cd web &amp;&amp; npm ci &amp;&amp; npm test &amp;&amp; npm run build</code>. The browser checks each data file against the sha-256 below before use.</p>
        {#if m}
          <div class="table-scroll"><table class="tl hashes">
            <thead><tr><th scope="col">File</th><th scope="col">Values</th><th scope="col">sha-256</th></tr></thead>
            <tbody>
              {#each m.scenarios as s}<tr><th scope="row">{s.file}</th><td>{num(s.n)}</td><td class="hash">{s.sha256}</td></tr>{/each}
              {#each Object.values(m.files) as f}<tr><th scope="row">{f.file}</th><td>{num(f.n)}</td><td class="hash">{f.sha256}</td></tr>{/each}
              <tr><th scope="row">{m.curves.file}</th><td></td><td class="hash">{m.curves.sha256}</td></tr>
            </tbody>
          </table></div>
        {/if}
      </Disclosure>
    </section>
  </div>
</div>

<style>
  .wrap { display: flex; gap: 40px; align-items: flex-start; }
  .toc { flex: 0 0 200px; position: sticky; top: 24px; display: flex; flex-direction: column; border-left: 1px solid var(--rule); }
  .toc a { padding: 6px 14px; margin-left: -1px; border-left: 2px solid transparent; font-size: var(--fs-13); color: var(--ink-2); text-decoration: none; }
  .toc a:hover { color: var(--ink); } .toc a.on { border-left-color: var(--ink); color: var(--ink); font-weight: 500; }
  .content { flex: 1; min-width: 0; display: flex; flex-direction: column; }
  .blk { padding: 24px 0; border-top: 1px solid var(--rule); display: flex; flex-direction: column; gap: 12px; scroll-margin-top: 16px; }
  .bh { display: flex; justify-content: space-between; align-items: baseline; }
  h2 { font-size: var(--fs-15); } .blk:has(.kicker) h2 { font-size: var(--fs-18); }
  .no { font-family: var(--font-mono); font-size: var(--fs-12); color: var(--muted); }
  .eq { font-family: var(--font-serif); font-style: italic; font-size: 17px; overflow-x: auto; padding: 2px 0; }
  p { font-size: var(--fs-13); color: var(--ink-2); line-height: 1.6; max-width: 680px; }
  ul { margin: 0; padding-left: 1.2em; font-size: var(--fs-13); color: var(--ink-2); line-height: 1.6; }
  .reg td.bs, .reg th { font-family: var(--font-sans); }
  .reg td.bs { text-align: left; color: var(--ink-2); max-width: 280px; } .reg thead th:nth-child(4) { text-align: left; }
  .reg td { font-size: var(--fs-12); }
  .hashes .hash { font-size: 11px; word-break: break-all; text-align: left; } .hashes th { font-family: var(--font-mono); font-size: 11px; font-weight: 400; }
  code { font-family: var(--font-mono); font-size: 0.85em; }
  @media (max-width: 899px) {
    .wrap { flex-direction: column; gap: 16px; } .toc { position: static; flex-direction: row; overflow-x: auto; border-left: 0; border-bottom: 1px solid var(--rule); flex: none; width: 100%; }
    .toc a { white-space: nowrap; border-left: 0; border-bottom: 2px solid transparent; margin: 0; min-height: 44px; display: inline-flex; align-items: center; } .toc a.on { border-bottom-color: var(--ink); }
  }
</style>
