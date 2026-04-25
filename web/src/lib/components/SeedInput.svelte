<script lang="ts">
  import { Input } from '$lib/components/ui/input';
  import { Button } from '$lib/components/ui/button';
  import { Dices } from 'lucide-svelte';

  interface Props {
    seed: number;
    onApply: (seed: number) => void;
    onRandomize: () => void;
  }

  let { seed, onApply, onRandomize }: Props = $props();
  let draft = $state('');

  $effect(() => {
    draft = String(seed);
  });

  function apply() {
    const n = Number(draft);
    if (!Number.isFinite(n)) return;
    onApply(Math.floor(n));
  }
</script>

<div class="flex items-center gap-2">
  <label class="text-xs text-muted-foreground" for="seed-input">Seed</label>
  <Input
    id="seed-input"
    type="number"
    class="w-32"
    bind:value={draft}
    onkeydown={(e) => { if (e.key === 'Enter') apply(); }}
    onblur={apply}
  />
  <Button variant="outline" size="sm" onclick={onRandomize}>
    <Dices class="h-4 w-4 mr-1" /> New
  </Button>
</div>
