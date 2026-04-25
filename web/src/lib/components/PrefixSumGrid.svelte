<script lang="ts">
  import type { Board } from '$lib/core/types';

  interface Props {
    board: Board;
  }

  let { board }: Props = $props();
</script>

<div class="p-3 rounded-lg bg-muted/30 border">
  <h3 class="text-xs font-medium text-muted-foreground mb-2">
    Prefix Sum ({board.prefix.length} × {board.prefix[0]?.length ?? 0})
  </h3>
  <div
    class="inline-grid gap-px"
    style="grid-template-columns: repeat({board.prefix[0]?.length ?? 0}, minmax(0, 1fr));"
  >
    {#each board.prefix as row}
      {#each row as v}
        <div class="w-6 h-5 sm:w-7 sm:h-5 md:w-8 md:h-6 text-[9px] md:text-[10px] text-center flex items-center justify-center text-muted-foreground tabular-nums">
          {v}
        </div>
      {/each}
    {/each}
  </div>
</div>
