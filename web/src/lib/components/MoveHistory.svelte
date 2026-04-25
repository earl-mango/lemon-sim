<script lang="ts">
  import type { Move } from '$lib/core/types';
  import { ScrollArea } from '$lib/components/ui/scroll-area';

  interface Props {
    moves: Move[];
  }

  let { moves }: Props = $props();

  const reversed = $derived([...moves].reverse());
</script>

<div class="p-3 rounded-lg border bg-card">
  <h3 class="text-sm font-medium mb-2">Move History</h3>
  <ScrollArea class="h-64">
    <ol class="space-y-1">
      {#each reversed as m, i}
        {@const idx = moves.length - i}
        <li class="text-xs font-mono text-muted-foreground">
          <span class="text-primary">#{idx}</span>
          ({m.r1},{m.c1})–({m.r2},{m.c2})
        </li>
      {/each}
      {#if reversed.length === 0}
        <li class="text-xs text-muted-foreground">No moves yet</li>
      {/if}
    </ol>
  </ScrollArea>
</div>
