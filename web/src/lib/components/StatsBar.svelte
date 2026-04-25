<script lang="ts">
  import { Badge } from '$lib/components/ui/badge';

  interface Props {
    score: number;
    movesPlayed: number;
    candidateCount: number;
    hasValidMove: boolean;
  }

  let { score, movesPlayed, candidateCount, hasValidMove }: Props = $props();
</script>

<div class="flex items-center gap-3 flex-wrap">
  <Badge variant="default" class="text-base">Score {score}</Badge>
  <Badge variant="secondary">Moves {movesPlayed}</Badge>
  <Badge variant="outline">Candidates {candidateCount}</Badge>
  {#if !hasValidMove}
    <Badge variant="destructive">No valid move</Badge>
  {/if}
</div>
