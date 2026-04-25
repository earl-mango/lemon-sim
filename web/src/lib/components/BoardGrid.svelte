<script lang="ts">
  import type { Board, Move, Candidate } from '$lib/core/types';
  import { Citrus } from 'lucide-svelte';

  interface Props {
    board: Board;
    selectedMove?: Move | null;
    topCandidates?: Candidate[];
    scanRect?: { r1: number; c1: number; r2: number; c2: number; verdict: 'candidate' | 'skip-break' | 'skip-zero' } | null;
    showTopN?: boolean;
  }

  let {
    board,
    selectedMove = null,
    topCandidates = [],
    scanRect = null,
    showTopN = true,
  }: Props = $props();

  function isInMove(r: number, c: number, m: Move | null): boolean {
    if (!m) return false;
    return r >= m.r1 && r <= m.r2 && c >= m.c1 && c <= m.c2;
  }

  function topNRank(r: number, c: number): number | null {
    if (!showTopN) return null;
    for (let i = 0; i < Math.min(3, topCandidates.length); i++) {
      const m = topCandidates[i].move;
      if (r >= m.r1 && r <= m.r2 && c >= m.c1 && c <= m.c2) return i;
    }
    return null;
  }

  const topNColors = [
    'bg-blue-200/40 dark:bg-blue-400/30',
    'bg-sky-200/30 dark:bg-sky-400/25',
    'bg-indigo-200/20 dark:bg-indigo-400/20',
  ];
</script>

<div class="inline-grid gap-0.5 sm:gap-1 p-2 sm:p-3 rounded-lg bg-background border" style="grid-template-columns: repeat({board.cols}, minmax(0, 1fr));">
  {#each board.cells as row, r}
    {#each row as cell, c}
      {@const inSelected = isInMove(r, c, selectedMove)}
      {@const inScan = scanRect && r >= scanRect.r1 && r <= scanRect.r2 && c >= scanRect.c1 && c <= scanRect.c2}
      {@const rank = topNRank(r, c)}
      <div
        class="relative w-6 h-6 sm:w-8 sm:h-8 md:w-10 md:h-10 flex items-center justify-center text-xs sm:text-sm md:text-lg font-semibold rounded select-none
          {cell.value === 0 ? 'bg-muted text-muted-foreground' : 'bg-card text-card-foreground'}
          {cell.lemon ? 'bg-yellow-100 dark:bg-yellow-900/30' : ''}
          {inSelected ? 'ring-2 ring-primary animate-pulse' : ''}
          {rank !== null ? topNColors[rank] : ''}
        "
      >
        {#if cell.value !== 0}
          <span>{cell.value}</span>
        {/if}
        {#if cell.lemon}
          <Citrus class="absolute top-0.5 right-0.5 h-2 w-2 sm:h-2.5 sm:w-2.5 md:h-3 md:w-3 text-yellow-600 dark:text-yellow-400" />
        {/if}
        {#if inScan && scanRect}
          {@const color = scanRect.verdict === 'candidate' ? 'bg-green-400/40' : scanRect.verdict === 'skip-break' ? 'bg-red-400/40' : 'bg-gray-400/40'}
          <div class="absolute inset-0 {color} rounded pointer-events-none"></div>
        {/if}
      </div>
    {/each}
  {/each}
</div>
