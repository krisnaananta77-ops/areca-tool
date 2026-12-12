<script lang="ts">
  import { data } from '../lib/data/store.svelte';
  import { PAPER_URL, COMMIT, REPO_URL } from '../lib/meta';
  import { pct, num } from '../lib/fmt';
  const m = $derived(data.manifest);
  const win = $derived(data.curves?.window_outside['Milliman hospitals']);
</script>

<section aria-labelledby="h-method">
  <h2 id="h-method">Method and sources</h2>
  <div class="section card">
    <h3>1. Loss model (paper Section 2)</h3>
    <p>Eligible attacks per year K, each on one vendor drawn by market share. H<sub>j</sub> hospitals are compromised before discovery. One harmful hospital-day is one hospital using hacked AI for one day. Extra claims per harmful day: λ = (c − 1)·λ<sub>0</sub>, with λ<sub>0</sub> = 0.0147196. Claim size X is lognormal, capped at USD 25M, E[X] = USD 279,524. Overlapping harm at one hospital counts once.</p>
    <h3>2. Premium (Eq. 22)</h3>
    <p class="eq">P = ( E[A<sub>ret</sub>] + Σ<sub>ℓ</sub> ( E[R<sub>ℓ</sub>] + k·SD[R<sub>ℓ</sub>] ) ) / ( n<sub>AI</sub>·(1 − θ) )</p>
    <h3>3. Harmful days by first attack (Eq. 23)</h3>
    <p class="eq">D<sub>j</sub> = Σ<sub>i∈H<sub>j</sub></sub> ∫ I<sub>ji</sub>(t) · Π<sub>j′≺<sub>i</sub>j</sub> (1 − I<sub>j′i</sub>(t)) dt</p>
    <h3>4. Reserve at Discovery (Eq. 24)</h3>
    <p class="eq">Reserve = RBNS + Σ<sub>j</sub> D<sub>j</sub> · λ · E[X] · [ κ<sub>j</sub> − G(t<sub>j</sub>*) ],  κ<sub>j</sub> = G(w<sub>j</sub>),  t<sub>j</sub>* = min(t<sub>j</sub>, w<sub>j</sub>)</p>
    <p>G(t) is the share of claims made t months after discovery (linear between months). w<sub>j</sub> is the time from discovery to the end of the window, so the bracket is zero when the window closes and IBNR is never negative. Bornhuetter–Ferguson, one attack at a time.</p>
    <h3>5. Risk appetite and cover</h3>
    <p>Net VaR<sub>99</sub> of the AI loss ≤ {pct(0.025)} of the 499 AI hospitals' expected ordinary malpractice loss (USD 749.39M), that is USD 18.73M, tested at c = 1.36. VaR<sub>99</sub> = sorted[⌈0.99 n⌉ − 1]. TVaR<sub>99</sub> = mean of the largest ⌊n/100⌋ values. SD uses n − 1.</p>
  </div>

  <div class="section card" style="overflow-x:auto">
    <h3>Assumption register</h3>
    <table>
      <thead><tr><th scope="col">Item</th><th scope="col">Value</th><th scope="col">Tested range</th><th scope="col">Basis</th></tr></thead>
      <tbody>
        <tr><td>Clinical eligibility e</td><td>2%</td><td>0.4% to 25%</td><td>Keyword screen of HHS breach text: 1 clinical match in 252 vendor-linked groups; one-sided 95% limit 1.9%</td></tr>
        <tr><td>Claim multiplier c</td><td>1.18</td><td>1.11 to 1.25 (1.36 stress)</td><td>c − 1 = 0.42 × 0.43: error rise in a trial of 457 clinicians times diagnostic share of indemnity</td></tr>
        <tr><td>Reinsurer margin k</td><td>30% of SD</td><td>20% to 50%</td><td>Judgement, not a market quote</td></tr>
        <tr><td>Expense ratio θ</td><td>25%</td><td>22.4% to 27.4%</td><td>Three malpractice insurers</td></tr>
        <tr><td>Claims window</td><td>36 months after policy end</td><td>12, 24, 36</td><td>Milliman hospital reporting pattern{#if win} — outside the window: {pct(win.m12)} / {pct(win.m24)} / {pct(win.m36)}{/if}</td></tr>
        <tr><td>Per-claim layer</td><td>USD 20M xs 5M</td><td></td><td>Product assumption; claim limit USD 25M</td></tr>
        <tr><td>Risk appetite</td><td>2.5% of ordinary loss</td><td>1% to 5%</td><td>Judgement</td></tr>
        <tr><td>Cost of capital</td><td>6%</td><td>4% to 6%</td><td>Solvency II rate</td></tr>
        <tr><td>Reporting pattern G(t)</td><td>Milliman, shifted 1.5 months</td><td>Florida closed claims</td><td>Injury-to-discovery lag already included</td></tr>
        <tr><td>Simulation</td><td>100,000 years per scenario</td><td></td><td>Seed 20261209 (portfolio), 20261212 (M0 and Independent)</td></tr>
      </tbody>
    </table>
  </div>

  <div class="section card">
    <h3>Sources used by Sections 4 to 7</h3>
    <ul>
      <li>Aon/ASHRM malpractice claims benchmark (mean claim target, USD 279,524)</li>
      <li>Milliman hospital claim reporting pattern; Florida closed claims (check)</li>
      <li>UPMC claims experience (base claim rate), AHA hospital statistics, ASTP/ONC AI adoption, KLAS EHR vendor shares</li>
      <li>HHS OCR breach portal (eligibility proxy); NetDiligence incident costs (severity shape)</li>
      <li>Covery closed claims (diagnostic errors, 43% of indemnity); randomized trial of 457 clinicians on biased AI</li>
      <li>Lloyd's batch endorsement LMA5619 (adapted into the AI Batch Clause)</li>
    </ul>
    <p class="note">Full reference list with numbers: see the paper.</p>
  </div>

  <div class="section card">
    <h3>Limitations</h3>
    <ul>
      <li>No confirmed case of a hacked clinical AI injuring a patient has been identified. Every figure is a scenario estimate.</li>
      <li>The reinsurer margin k and the risk appetite are judgements, not market quotes.</li>
      <li>The spread model rests on five incidents; only one involves hospitals.</li>
      <li>Per-attack covers need attack-level data and are not recomputed here.</li>
      <li>Illustration for a competition paper. Not professional advice.</li>
    </ul>
  </div>

  <div class="section card" style="overflow-x:auto">
    <h3>Reproducibility</h3>
    <p>Data version: {m?.paper ?? '…'}, built {m?.generated ?? '…'}. Tool build: {COMMIT}. Code and pipeline: <a href={REPO_URL}>{REPO_URL.replace('https://', '')}</a>. Paper and online materials: <a href={PAPER_URL}>Google Drive folder</a>.</p>
    <p>Rebuild: <code>pip install -r pipeline/requirements.txt</code>, <code>python pipeline/export_task9.py</code> (needs the two local input files), <code>python pipeline/build_data.py</code>, <code>pytest pipeline/tests</code>, then <code>cd web && npm ci && npm test && npm run build</code>. The browser checks each data file against the sha-256 below before use.</p>
    {#if m}
      <table>
        <thead><tr><th scope="col">File</th><th scope="col">Years</th><th scope="col">sha-256</th></tr></thead>
        <tbody>
          {#each m.scenarios as s}<tr><td>{s.file}</td><td>{num(s.n)}</td><td class="hash">{s.sha256}</td></tr>{/each}
          {#each Object.values(m.files) as f}<tr><td>{f.file}</td><td>{num(f.n)}</td><td class="hash">{f.sha256}</td></tr>{/each}
          <tr><td>{m.curves.file}</td><td></td><td class="hash">{m.curves.sha256}</td></tr>
        </tbody>
      </table>
    {/if}
  </div>
</section>

<style>
  .card h3 { margin: 12px 0 4px; } .card h3:first-child { margin-top: 0; }
  .eq { font-family: "Liberation Serif", Georgia, serif; font-size: 1rem; padding: 6px 10px; background: #fff; border: 1px solid var(--line); border-radius: 6px; overflow-x: auto; }
  td { text-align: left; } th { text-align: left; }
  .hash { font-family: "Liberation Mono", monospace; font-size: 0.68rem; word-break: break-all; }
  ul { margin: 0 0 8px; padding-left: 1.2em; } code { font-size: 0.85em; background: #fff; padding: 1px 4px; border-radius: 4px; border: 1px solid var(--line); }
</style>
