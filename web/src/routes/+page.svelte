<script lang="ts">
  import { onMount } from 'svelte';
  import { SimulatorState } from '$lib/stores/simulator.svelte';
  import { greedyTrace } from '$lib/core/solver';
  import type { TraceEvent } from '$lib/core/types';
  import BoardGrid from '$lib/components/BoardGrid.svelte';
  import PrefixSumGrid from '$lib/components/PrefixSumGrid.svelte';
  import ControlsPanel from '$lib/components/ControlsPanel.svelte';
  import StatsBar from '$lib/components/StatsBar.svelte';
  import CandidateList from '$lib/components/CandidateList.svelte';
  import MoveHistory from '$lib/components/MoveHistory.svelte';
  import SeedInput from '$lib/components/SeedInput.svelte';

  const sim = new SimulatorState(42);

  let scanRect = $state<null | {
    r1: number; c1: number; r2: number; c2: number;
    verdict: 'candidate' | 'skip-break' | 'skip-zero';
  }>(null);

  let scanQueue: TraceEvent[] = [];
  let scanTimer: number | null = null;

  function clearScan() {
    scanRect = null;
    scanQueue = [];
    if (scanTimer !== null) {
      clearTimeout(scanTimer);
      scanTimer = null;
    }
    // Cancelling the scan chain also drops the only path that resets `stepping`,
    // so reset it explicitly. Otherwise pause-during-scan leaves stepping=true
    // and the next play loop never advances.
    stepping = false;
  }

  function drainScan(onDone: () => void) {
    if (scanQueue.length === 0) {
      scanRect = null;
      onDone();
      return;
    }
    const ev = scanQueue.shift()!;
    if (ev.type === 'candidate') {
      scanRect = { ...ev.move, verdict: 'candidate' };
    } else if (ev.type === 'skip-break') {
      scanRect = { r1: ev.r1, c1: ev.c1, r2: ev.r2, c2: ev.c2, verdict: 'skip-break' };
    } else {
      scanRect = { ...ev.move, verdict: 'skip-zero' };
    }
    const gap = Math.max(5, Math.floor(sim.speedMs / 20));
    scanTimer = setTimeout(() => drainScan(onDone), gap) as unknown as number;
  }

  function stepWithScan(onComplete: () => void) {
    if (!sim.scanMode) {
      sim.step();
      onComplete();
      return;
    }
    const events = greedyTrace(sim.board);
    scanQueue = events;
    drainScan(() => {
      sim.step();
      onComplete();
    });
  }

  let rafHandle: number | null = null;
  let lastStepAt = 0;
  let stepping = false;

  function tick(now: number) {
    if (sim.mode !== 'playing') {
      rafHandle = null;
      return;
    }
    if (!sim.hasValidMove) {
      sim.pause();
      rafHandle = null;
      return;
    }
    if (!stepping && now - lastStepAt >= sim.speedMs) {
      stepping = true;
      stepWithScan(() => {
        stepping = false;
        lastStepAt = performance.now();
      });
    }
    rafHandle = requestAnimationFrame(tick);
  }

  function togglePlay() {
    if (sim.mode === 'playing') {
      sim.pause();
      clearScan();
    } else {
      if (!sim.hasValidMove) return;
      sim.play();
      lastStepAt = performance.now();
      rafHandle = requestAnimationFrame(tick);
    }
  }

  function stepOnce() {
    if (sim.mode === 'playing') sim.pause();
    if (stepping) return;
    stepping = true;
    stepWithScan(() => { stepping = false; });
  }

  onMount(() => {
    function onKey(e: KeyboardEvent) {
      const tag = (e.target as HTMLElement | null)?.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA') return;

      if (e.code === 'Space') { e.preventDefault(); togglePlay(); }
      else if (e.code === 'ArrowRight') { e.preventDefault(); stepOnce(); }
      else if (e.key === 'r' || e.key === 'R') { sim.reset(); clearScan(); }
      else if (e.key === 'n' || e.key === 'N') { sim.newSeed(); clearScan(); }
      else if (e.key === 's' || e.key === 'S') { sim.scanMode = !sim.scanMode; }
    }
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  });
</script>

<div class="min-h-screen bg-background text-foreground p-3 sm:p-4 md:p-6">
  <header class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 sm:gap-4 mb-4 sm:mb-6">
    <h1 class="text-xl sm:text-2xl font-bold">🍋 Lemon Solver Simulator</h1>
    <SeedInput
      seed={sim.seed}
      onApply={(s) => sim.newSeed(s)}
      onRandomize={() => sim.newSeed()}
    />
    <StatsBar
      score={sim.score}
      movesPlayed={sim.history.length}
      candidateCount={sim.candidates.length}
      hasValidMove={sim.hasValidMove}
    />
  </header>

  <main class="grid gap-4 md:gap-6 lg:grid-cols-[minmax(0,1fr)_320px]">
    <section class="space-y-6">
      <BoardGrid
        board={sim.board}
        selectedMove={sim.nextMove}
        topCandidates={sim.candidates}
        showTopN={sim.showTopN}
        {scanRect}
      />
      {#if !sim.hasValidMove}
        <div class="p-3 sm:p-4 rounded-lg border border-destructive/50 bg-destructive/10 text-xs sm:text-sm">
          더 이상 합-10 사각형이 없습니다. 🎲 New 또는 Reset.
        </div>
      {/if}
      {#if sim.showPrefix}
        <PrefixSumGrid board={sim.board} />
      {/if}
    </section>

    <aside class="space-y-4">
      <div class="sticky top-0 z-10 lg:static bg-background/80 backdrop-blur lg:bg-transparent lg:backdrop-blur-none py-2 lg:py-0 -mx-3 sm:-mx-4 md:-mx-0 px-3 sm:px-4 md:px-0">
        <ControlsPanel
          isPlaying={sim.mode === 'playing'}
          canStep={sim.hasValidMove}
          speedMs={sim.speedMs}
          scanMode={sim.scanMode}
          showPrefix={sim.showPrefix}
          showTopN={sim.showTopN}
          onTogglePlay={togglePlay}
          onStep={stepOnce}
          onReset={() => { sim.reset(); clearScan(); }}
          onSpeedChange={(ms) => (sim.speedMs = ms)}
          onScanToggle={(v) => (sim.scanMode = v)}
          onPrefixToggle={(v) => (sim.showPrefix = v)}
          onTopNToggle={(v) => (sim.showTopN = v)}
        />
      </div>
      <CandidateList candidates={sim.candidates} />
      <MoveHistory moves={sim.history} />
    </aside>
  </main>
</div>
