<script lang="ts">
  import type { Candidate } from '$lib/core/types';
  import { ScrollArea } from '$lib/components/ui/scroll-area';

  interface Props {
    candidates: Candidate[];
    limit?: number;
  }

  let { candidates, limit = 10 }: Props = $props();

  const top = $derived(candidates.slice(0, limit));
</script>

<div class="p-3 rounded-lg border bg-card">
  <h3 class="text-sm font-medium mb-2">Top-{limit} Candidates</h3>
  <ScrollArea class="h-48">
    <ol class="space-y-1">
      {#each top as cand, i}
        {@const m = cand.move}
        <li class="flex items-center justify-between text-xs font-mono">
          <span class="text-muted-foreground">#{i + 1}</span>
          <span>({m.r1},{m.c1})–({m.r2},{m.c2})</span>
          <span class="text-primary font-semibold">+{cand.score}</span>
          <span class="text-muted-foreground">{m.r2 - m.r1 + 1}×{m.c2 - m.c1 + 1}</span>
        </li>
      {/each}
      {#if top.length === 0}
        <li class="text-xs text-muted-foreground">No candidates</li>
      {/if}
    </ol>
  </ScrollArea>
</div>
